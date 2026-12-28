"""Compute the inventory from the four local CSVs, one file at a time."""
from .io import FILES, RAW, check_inputs, read_table, report, timestamps


def main():
    check_inputs()
    lines = ["# BDG2 dosya envanteri", "",
             "Saatler yerel (YYYY-MM-DD HH:MM:SS). Elektrik sütunları bina kimliği, "
             "değerleri saatlik kWh. Uzun biçimde anahtar building_id ve timestamp. "
             "Metadata building_id ile site_id sağlar. Hava anahtarı site_id ve timestamp.",
             "", "Sıcaklık ve çiy noktası °C, basınç hPa, rüzgâr m/s ve derece, "
             "yağış mm, bulut örtüsü kod, alan m² ve ft². CSV başlıkları tüm birimleri vermez. "
             "[Birim ve zaman kaynağı](https://doi.org/10.1038/s41597-020-00712-x).",
             "", "Türler CSV okumasından sonra verilmiştir. Metin alanları kategorik veya kimlik, "
             "Kaggle kodları sayısal görünse de kimliktir. Boş hücreler eksik sayıldı."]
    for name in FILES:
        df = read_table(name)
        keys = {"metadata": ["building_id"], "weather": ["site_id", "timestamp"]}
        key = keys.get(name, ["timestamp"])
        size = (RAW / f"{name}.csv").stat().st_size
        lines.extend(["", f"## {name}.csv", "",
                      f"{size} bayt · {len(df)} satır · {len(df.columns)} sütun · "
                      f"{df.isna().sum().sum()} eksik hücre · {df.duplicated().sum()} tam tekrar · "
                      f"{df.duplicated(key).sum()} yinelenen anahtar ({', '.join(key)}).", ""])
        if "timestamp" in df:
            ts = timestamps(df.timestamp)
            lines.append(f"{ts.min()} – {ts.max()} · {ts.nunique()} farklı saat · "
                         f"{ts.isna().sum()} geçersiz veya boş zaman.")
        else:
            lines.append("Statik bina tablosu, saatlik zaman damgası yok.")
        if name.startswith("electricity"):
            ids = set(df.columns) - {"timestamp"}
            lines.append(f" Geniş biçim, {len(ids)} bina. Her sütun aşağıda listelenmiştir.")
            if name == "electricity":
                buildings, hours = ids, set(df.timestamp)
            else:
                lines.append(f" Ham dosya ile simetrik fark {len(buildings ^ ids)} bina ve "
                             f"{len(hours ^ set(df.timestamp))} saat. Yalnızca karşılaştırma için.")
        else:
            lines.append(" Siteler " + ", ".join(sorted(df.site_id.dropna().unique())) + ".")
        lines.extend(["", "| Sütun | Tür | Eksik | Farklı dolu değer |", "|---|---|---:|---:|"])
        for col, series in df.items():
            lines.append(f"| {col} | {series.dtype} | {series.isna().sum()} | {series.nunique()} |")
        del df
    report("01-envanter", lines)


if __name__ == "__main__":
    main()
