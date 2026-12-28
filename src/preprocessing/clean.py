"""Conservative cleaning, with a separate reference audit."""

from .io import META, OUT, WEATHER, check_inputs, read_table, report, timestamps
from .quality import numbers


def unique_rows(frame, keys):
    frame = frame.drop_duplicates()
    if frame[keys].isna().any().any() or frame.duplicated(keys).any():
        raise ValueError(f"Missing or conflicting key: {keys}")
    return frame


def hourly(frame, keys):
    frame = frame.assign(timestamp=timestamps(frame.timestamp))
    if not frame.timestamp.eq(frame.timestamp.dt.floor("h")).all():
        raise ValueError("Invalid or off-hour timestamp")
    return unique_rows(frame, keys).sort_values(keys)


def clean_power(frame):
    wide = hourly(frame, ["timestamp"]).set_index("timestamp")
    return numbers(wide)


def clean_weather(frame):
    result = hourly(frame, ["site_id", "timestamp"]).reset_index(drop=True)
    result[WEATHER] = numbers(result[WEATHER])
    for col in ["precipDepth1HR", "precipDepth6HR", "windSpeed"]:
        result[col] = result[col].mask(result[col] < 0)
    return result


def clean_meta(frame):
    result = unique_rows(frame, ["building_id"])[META].copy()
    result["sqm"] = numbers(result[["sqm"]]).sqm
    result["sqm"] = result.sqm.where(result.sqm > 0)
    return result


def compare(power, reference):
    if (not power.index.equals(reference.index)
            or set(power.columns) != set(reference.columns)):
        raise ValueError("Reference keys do not match")
    ref = reference[power.columns]
    only_ours = power.notna() & ref.isna()
    changes = (power - ref).abs()
    return [
        f"- Referansta {ref.count().sum()} dolu, {ref.isna().sum().sum()} boş hücre.",
        f"- Yalnız bizde dolu {only_ours.sum().sum()}, bunların "
        f"{(only_ours & power.eq(0)).sum().sum()} tanesi sıfır. "
        f"Yalnız referansta dolu {(power.isna() & ref.notna()).sum().sum()}.",
        f"- Ortak dolu {changes.count().sum()} hücrede mutlak farkı 0,000001 kWh üstünde "
        f"olan {changes.gt(1e-6).sum().sum()}. En büyük mutlak fark "
        f"{changes.max().max():.8g} kWh. Tolerans küçük kayan nokta farklarını ayırır."
    ]


def main():
    check_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    raw = read_table("electricity")
    power = clean_power(raw)
    before = raw.drop(columns="timestamp")
    lines = ["# Temizleme ve referans denetimi", "",
             "Elektrik anahtarı bina ve yerel saat. Tam tekrar tekilleştirilir. Çelişkili "
             "anahtar veya geçersiz saat varsa işlem durur. Bozuk sayı eksik kalır. "
             "Sıfır düşük yükü ya da kesintiyi gösterebilir. Negatif değer net akışı, "
             "tepe değer gerçek bir yükü temsil edebilir. Doğrulama olmadan silmedik. "
             "Hedefleri doldurmamak ve gelecek bilgisi kullanmamak için enterpolasyon yok.",
             "", "| Elektrik | Hücre | Dolu | Eksik | Tekrar (bina-saat) | Sıfır |",
             "|---|---:|---:|---:|---:|---:|"]
    for name, frame, duplicate in [
            ("Ham", before, raw.timestamp.duplicated().sum()),
            ("Temiz", power, power.index.duplicated().sum())]:
        lines.append(f"| {name} | {frame.size} | {frame.count().sum()} | "
                     f"{frame.isna().sum().sum()} | {duplicate * len(frame.columns)} | "
                     f"{frame.eq(0).sum().sum()} |")
    lines.extend(["", f"Çıkarılan hücre {before.size - power.size}. Eksik yapılan geçersiz "
                  f"sayı {raw.drop_duplicates().drop(columns='timestamp').count().sum() - power.count().sum()}.",
                  "", "## Referans", "", "Aynı anahtarlar üzerinde karşılaştırıldı. "
                  "Referans verisi çıktıya girmedi.", ""])
    del raw, before
    lines.extend(compare(power, clean_power(read_table("electricity_cleaned"))))
    power.to_parquet(OUT / "electricity.parquet", compression="zstd")
    weather = read_table("weather")
    clean = clean_weather(weather)
    meta = read_table("metadata")
    buildings = clean_meta(meta)
    lines.extend(["", "## Yardımcı tablolar", "",
                  f"Hava satırı {len(weather)} → {len(clean)}, bina {len(meta)} → {len(buildings)}. "
                  "Fiziksel olarak negatif olamayan yağış derinliği ve rüzgâr hızı ile "
                  "pozitif olmayan alan eksik bırakıldı. Eksik sayıları", "",
                  "| Alan | Önce | Sonra |", "|---|---:|---:|"])
    for col in WEATHER:
        lines.append(f"| {col} | {weather[col].isna().sum()} | {clean[col].isna().sum()} |")
    lines.append(f"| sqm | {meta.sqm.isna().sum()} | {buildings.sqm.isna().sum()} |")
    clean.to_parquet(OUT / "weather.parquet", index=False)
    buildings.to_parquet(OUT / "metadata.parquet", index=False)
    report("03-temizlik", lines)


if __name__ == "__main__":
    main()
