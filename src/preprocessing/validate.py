"""Independent checks against local inputs and persisted Parquet rows."""
from collections import Counter

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from .features import CLUSTER, HOUR, OUTPUT, TARGET, TEST_FROM, VALID_FROM
from .integration import COLUMNS, FIELDS
from .io import OUT, read_table, report, timestamps


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    raw = read_table("electricity").drop_duplicates().set_index("timestamp")
    raw.index = timestamps(raw.index)
    raw = raw.sort_index()
    meta = read_table("metadata").set_index("building_id")
    weather = pd.read_parquet(OUT / "weather.parquet").set_index(["site_id", "timestamp"])
    integrated = pq.ParquetFile(OUT / "integrated.parquet")
    forecast = pq.ParquetFile(OUT / "forecast.parquet")
    profiles = pd.read_parquet(OUT / "buildings.parquet")
    require(integrated.schema_arrow.names == COLUMNS, "Integrated schema")
    require(forecast.schema_arrow.names == OUTPUT, "Forecast schema")
    require(profiles.index.is_unique and profiles[CLUSTER].shape[1] == len(CLUSTER), "Profiles")
    require(integrated.metadata.num_rows == raw.size, "Integrated count")
    seen = set()
    for i in range(integrated.num_row_groups):
        frame = integrated.read_row_group(i).to_pandas()
        ids = frame.building_id.unique()
        require(not seen.intersection(ids), "Repeated building")
        seen.update(ids)
        require(len(frame) == len(ids) * len(raw), "Incomplete history")
        require(np.array_equal(frame.timestamp, np.tile(raw.index, len(ids))), "Clock mismatch")
        require(np.array_equal(frame.electricity_kwh, raw[ids].to_numpy().T.ravel(),
                               equal_nan=True), "Raw readings changed")
        require(np.array_equal(frame.site_id, np.repeat(meta.loc[ids, "site_id"].to_numpy(),
                                                       len(raw))), "Site mismatch")
        keys = pd.MultiIndex.from_frame(frame[["site_id", "timestamp"]])
        matches = weather.index.get_indexer(keys)
        require(np.array_equal(frame.weather_matched, matches >= 0), "Coverage mismatch")
        for field in FIELDS:
            expected = weather[field].to_numpy()[matches]
            expected[matches < 0] = np.nan
            require(np.array_equal(frame[field], expected, equal_nan=True), field)
    require(seen == set(raw.columns), "Missing building")
    counts = Counter()
    seen.clear()
    for i in range(forecast.num_row_groups):
        frame = forecast.read_row_group(i).to_pandas()
        ids = frame.building_id.unique()
        require(not seen.intersection(ids), "Split history")
        seen.update(ids)
        require(not frame.duplicated(["building_id", "timestamp"]).any(), "Repeated pair")
        require(not frame.dst_uncertain.any() and frame[TARGET].notna().all(), "Invalid pair")
        rows = raw.index.get_indexer(frame.timestamp + HOUR)
        cols = raw.columns.get_indexer(frame.building_id)
        require((rows >= 0).all() and (cols >= 0).all(), "Missing next key")
        require(np.array_equal(frame[TARGET], raw.to_numpy()[rows, cols]), "Wrong target")
        t = frame.time_utc
        masks = {"train": t + HOUR < VALID_FROM,
                 "validation": (t >= VALID_FROM) & (t + HOUR < TEST_FROM),
                 "test": t >= TEST_FROM}
        for key, mask in masks.items():
            require(frame.split.eq(key).equals(mask), f"Split mismatch {key}")
            counts[key] += int(mask.sum())
    require(sum(counts.values()) == forecast.metadata.num_rows and min(counts.values()) > 0,
            "Split count")
    report("07-dogrulama", ["# Gerçek veri doğrulaması", "",
           f"Yerel dosyalarda {raw.size} bina-saatin tamamında ham değer, zaman, site, "
           "hava eşleşmesi ve seçili temiz hava alanları doğrulandı.",
           f"{sum(counts.values())} hedef doğrudan ham tablodaki aynı bina ve bir sonraki "
           "saatten tekrar okundu. Uyuşmazlık ve dönem sınırı ihlali bulunmadı.",
           f"Şemalar ve {len(profiles)} profil anahtarı kontrol edildi. "
           "Sentetik Pytest sonuçları bundan ayrıdır."])
    print(counts)


if __name__ == "__main__":
    main()
