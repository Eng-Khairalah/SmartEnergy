"""One-hour pairs, chronological splits and training-only preprocessing."""
from collections import Counter

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .integration import COLUMNS, FIELDS
from .io import OUT, report

VALID_FROM = pd.Timestamp("2017-01-01", tz="UTC")
TEST_FROM = pd.Timestamp("2017-07-01", tz="UTC")
HOUR = pd.Timedelta(hours=1)
TARGET = "target_kwh_1h"
NUMERIC = ["electricity_kwh", "sqm", *FIELDS, "hour", "day_of_week", "month", "weekend"]
CATEGORICAL = ["site_id", "primaryspaceusage"]
INPUTS = NUMERIC + CATEGORICAL
OUTPUT = COLUMNS + ["hour", "day_of_week", "month", "weekend", "time_utc", TARGET, "split"]
CLUSTER = ["mean_kwh", "std_kwh", "weekend_mean_kwh", "weekday_mean_kwh", "sqm"]


def local_to_utc(frame):
    utc = pd.Series(pd.NaT, index=frame.index, dtype="datetime64[us, UTC]")
    for zone, group in frame.groupby("timezone"):
        # Buildings in a zone share the same clock. Localize each hour only once.
        hours = pd.DatetimeIndex(group.timestamp.unique())
        local = hours.tz_localize(zone, ambiguous="NaT", nonexistent="NaT")
        utc.loc[group.index] = local.tz_convert("UTC").take(hours.get_indexer(group.timestamp))
    return utc


def forecast_pairs(frame):
    frame = frame.sort_values(["building_id", "timestamp"]).reset_index(drop=True)
    if frame.duplicated(["building_id", "timestamp"]).any():
        raise ValueError("Repeated forecast key")
    frame["time_utc"] = local_to_utc(frame)
    t = frame.time_utc
    next_row = frame.groupby("building_id", sort=False)[
        ["timestamp", "time_utc", "electricity_kwh", "dst_uncertain"]].shift(-1)
    frame[TARGET] = next_row.electricity_kwh
    valid = ((next_row.timestamp - frame.timestamp == HOUR)
             & (next_row.time_utc - t == HOUR)
             & ~frame.dst_uncertain & next_row.dst_uncertain.eq(False)
             & frame.electricity_kwh.notna() & frame[TARGET].notna())
    frame["split"] = np.select(
        [t + HOUR < VALID_FROM, (t >= VALID_FROM) & (t + HOUR < TEST_FROM), t >= TEST_FROM],
        ["train", "validation", "test"], default="boundary")
    pairs = frame.loc[valid & frame.split.ne("boundary")].copy()
    pairs["hour"] = pairs.timestamp.dt.hour.astype("int8")
    pairs["day_of_week"] = pairs.timestamp.dt.day_of_week.astype("int8")
    pairs["month"] = pairs.timestamp.dt.month.astype("int8")
    pairs["weekend"] = pairs.day_of_week.ge(5).astype("int8")
    return pairs[OUTPUT]


def fit_preprocessor(train):
    """Use on a selected training cohort, then call transform on INPUTS."""
    if (train.empty or not train.split.eq("train").all()
            or not (train.time_utc + HOUR < VALID_FROM).all()):
        raise ValueError("Training pairs only")
    numeric = make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True),
                            StandardScaler())
    category = make_pipeline(SimpleImputer(strategy="constant", fill_value="unknown",
                                           keep_empty_features=True),
                             OneHotEncoder(handle_unknown="ignore"))
    transformer = ColumnTransformer([("numeric", numeric, NUMERIC),
                                     ("category", category, CATEGORICAL)], sparse_threshold=1.0)
    return transformer.fit(train[INPUTS])


def building_features(frame):
    """Summarize observed training hours without requiring a next-hour target."""
    train = frame.loc[local_to_utc(frame).lt(VALID_FROM) & frame.electricity_kwh.notna()
                      & ~frame.dst_uncertain].copy()
    weekend = train.timestamp.dt.day_of_week.ge(5)
    train["weekday"] = train.electricity_kwh.mask(weekend)
    train["weekend"] = train.electricity_kwh.where(weekend)
    return train.groupby("building_id").agg(
        observations=("timestamp", "size"), mean_kwh=("electricity_kwh", "mean"),
        std_kwh=("electricity_kwh", "std"), weekend_mean_kwh=("weekend", "mean"),
        weekday_mean_kwh=("weekday", "mean"), sqm=("sqm", "first"))


def main():
    source = pq.ParquetFile(OUT / "integrated.parquet")
    target = OUT / "forecast.parquet"
    pending = target.with_suffix(".tmp")
    schema = pa.schema([*source.schema_arrow,
                        *(pa.field(key, pa.int8()) for key in OUTPUT[len(COLUMNS):len(COLUMNS)+4]),
                        pa.field("time_utc", pa.timestamp("us", tz="UTC")),
                        pa.field(TARGET, pa.float64()), pa.field("split", pa.string())])
    buildings = []
    sizes = Counter()
    seen = set()
    cohorts = {key: set() for key in ["train", "validation", "test"]}
    with pq.ParquetWriter(pending, schema, compression="zstd") as writer:
        for index in range(source.num_row_groups):
            part = source.read_row_group(index).to_pandas()
            ids = set(part.building_id)
            if seen & ids:
                raise ValueError("Building history split across row groups")
            seen.update(ids)
            buildings.append(building_features(part))
            pairs = forecast_pairs(part)
            for split, group in pairs.groupby("split"):
                sizes[split] += len(group)
                cohorts[split].update(group.building_id.unique())
            writer.write_table(pa.Table.from_pandas(pairs, schema=schema, preserve_index=False))
    profiles = pd.concat(buildings)
    profiles.to_parquet(OUT / "buildings.parquet")
    pending.replace(target)
    lines = ["# Bir saat ileri tahmin", "",
             f"Doğrulama başlangıcı {VALID_FROM}, test başlangıcı {TEST_FROM}. "
             "İlk yılın mevsimlerini eğitime, ikinci yılın iki yarısını doğrulama ve "
             "teste ayırmak için tüm sitelerde ortak UTC sınırı uygulandı. "
             "Etiket diğer döneme taşınamaz. Hem yerel hem UTC farkı tam bir saat olmalıdır.",
             "", "| Bölüm | Çift | Bina | Eğitimde görülmeyen bina |", "|---|---:|---:|---:|"]
    for split, ids in cohorts.items():
        lines.append(f"| {split} | {sizes[split]} | {len(ids)} | {len(ids - cohorts['train'])} |")
    lines.extend(["", f"Toplam {sum(sizes.values())} çift. {source.metadata.num_rows - sum(sizes.values())} "
                  "satırın ölçümü veya izleyen saati eksik, zaman geçişi riskli ya da dönem sınırı aşılıyor.",
                  f"Eğitim döneminde gözlemi olan {len(profiles)} bina için ayrı profil üretildi.",
                  "", "## forecast.parquet", "", "| Alan | Arrow türü |", "|---|---|"])
    lines += [f"| {field.name} | {field.type} |" for field in schema]
    report("06-ozellikler", lines)


if __name__ == "__main__":
    main()
