"""Join complete building histories in bounded batches."""
from collections import Counter

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from .io import OUT, report

FIELDS = ["airTemperature", "dewTemperature", "windSpeed", "seaLvlPressure", "precipDepth1HR"]
COLUMNS = ["building_id", "timestamp", "electricity_kwh", "site_id", "timezone",
           "primaryspaceusage", "sqm", *FIELDS, "weather_matched", "dst_uncertain"]


def daylight_flags(index, zones):
    return {zone: index.tz_localize(zone, ambiguous="NaT", nonexistent="NaT").isna()
            for zone in zones}


def integrate(power, meta, weather, flags):
    if not power.index.is_unique or not power.columns.is_unique:
        raise ValueError("Repeated building-hour")
    frame = pd.DataFrame({
        "building_id": np.repeat(power.columns.to_numpy(), len(power)),
        "timestamp": np.tile(power.index.to_numpy(), len(power.columns)),
        "electricity_kwh": power.to_numpy().ravel(order="F"),
    })
    frame = frame.merge(meta.drop(columns="electricity"), on="building_id",
                        how="left", validate="many_to_one")
    if frame[["site_id", "timezone"]].isna().any().any():
        raise ValueError("Unmatched building or missing site/timezone")
    by_building = frame.timezone.iloc[::len(power)]
    frame["dst_uncertain"] = np.concatenate([flags[z] for z in by_building])
    frame = frame.merge(weather[["site_id", "timestamp", *FIELDS]],
                        on=["site_id", "timestamp"], how="left",
                        validate="many_to_one", indicator=True)
    frame["weather_matched"] = frame.pop("_merge").eq("both")
    if len(frame) != power.size:
        raise ValueError("Unexpected join size")
    return frame[COLUMNS]


def main():
    power = pd.read_parquet(OUT / "electricity.parquet")
    meta = pd.read_parquet(OUT / "metadata.parquet")
    weather = pd.read_parquet(OUT / "weather.parquet")
    flags = daylight_flags(power.index, meta.timezone.unique())
    counts = Counter()
    target = OUT / "integrated.parquet"
    pending = target.with_suffix(".tmp")
    schema = pa.schema([(key, pa.string() if key in ["building_id", "site_id", "timezone",
                                                      "primaryspaceusage"]
                        else pa.timestamp("us") if key == "timestamp"
                        else pa.bool_() if key in ["weather_matched", "dst_uncertain"]
                        else pa.float64()) for key in COLUMNS])
    with pq.ParquetWriter(pending, schema, compression="zstd") as writer:
        for start in range(0, len(power.columns), 32):
            part = integrate(power.iloc[:, start:start+32], meta, weather, flags)
            counts.update(part.isna().sum().to_dict())
            counts["rows"] += len(part)
            counts["unmatched"] += int((~part.weather_matched).sum())
            counts["dst"] += int(part.dst_uncertain.sum())
            writer.write_table(pa.Table.from_pandas(part, schema=schema, preserve_index=False))
    if pq.ParquetFile(pending).metadata.num_rows != power.size:
        raise ValueError("Incomplete output")
    pending.replace(target)
    lines = ["# Bina ve hava eşleştirmesi", "",
             "Önce building_id ile metadata, sonra site_id ve timestamp ile hava "
             "soldan bağlandı. İki işlem de çoktan bire doğrulandı. Bir parçada en çok "
             "32 binanın tüm geçmişi bulunur. Eksik tüketimler dahil tüm saatler korunur.", "",
             f"- Giriş {power.size}, çıkış {counts['rows']} bina-saat. "
             f"Metadata eşleşmeyen {counts['site_id']}, hava eşleşmeyen {counts['unmatched']}.",
             f"- Saat dilimi geçişinde var olmayan veya iki anlamlı {counts['dst']} bina-saat. "
             "CSV içinde UTC farkı ve tekrar sırası yok. "
             "[BDG2 açıklamasına](https://doi.org/10.1038/s41597-020-00712-x) göre "
             "iki kaynak da yereldir. Ek kaydırma yapılmadı. "
             "IANA takvimine göre riskli saatler işaretlendi. Bunlar fiziksel zamanın kanıtı değildir.",
             "", "## integrated.parquet", "", "| Alan | Arrow türü | Eksik |", "|---|---|---:|"]
    for field in schema:
        lines.append(f"| {field.name} | {field.type} | {counts[field.name]} |")
    lines.extend(["", "weather_matched satır eşleşmesini gösterir. Tek tek hava ölçümleri "
                  "yine de eksik olabilir. dst_uncertain riskli saat işaretidir. "
                  "Bulut ve 6 saatlik yağışta eksik oranı yüksek. Rüzgâr yönü dairesel. "
                  "Bu alanlar ayrı hava dosyasında saklandı."])
    report("04-birlestirme", lines)


if __name__ == "__main__":
    main()
