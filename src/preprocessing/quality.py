"""Descriptive diagnostics only. No fitted statistics enter model inputs."""
import numpy as np
import pandas as pd

from .io import WEATHER, read_table, report, timestamps


def numbers(frame):
    return frame.apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan)


def invalid_count(raw, converted):
    return int((raw.notna() & converted.isna()).sum().sum())


def main():
    raw = read_table("electricity")
    ts = timestamps(raw.pop("timestamp"))
    hours = pd.date_range(ts.min(), ts.max(), freq="h")
    power = numbers(raw)
    invalid = invalid_count(raw, power)
    del raw
    meta = read_table("metadata")
    weather = read_table("weather")
    weather["timestamp"] = timestamps(weather.timestamp)
    w = numbers(weather[WEATHER])
    area = numbers(meta[["sqm"]])
    ids = set(power)
    registered = set(meta.loc[meta.electricity == "Yes", "building_id"])
    low, high = power.quantile([.25, .75]).to_numpy()
    iqr = high - low
    extreme = ((power > high + 1.5 * iqr) | (power < low - 1.5 * iqr)).sum()
    lines = [
        "# Veri kalitesi", "",
        "Sütun bazında eksikler, türler ve tekrarlar [envanterde](01-envanter.md). "
        "Geçersiz sayı, dolu olduğu halde sonlu sayıya çevrilemeyen hücredir.", "",
        "## Elektrik", "",
        f"- {power.size} bina-saat, {power.isna().sum().sum()} eksik veya bozuk, "
        f"{invalid} geçersiz sayı, {ts.isna().sum()} geçersiz saat, "
        f"{len(hours.difference(ts))} eksik saat etiketi, {ts.duplicated().sum()} tekrar.",
        f"- {(power < 0).sum().sum()} negatif, {(power == 0).sum().sum()} sıfır. "
        f"Aralık {power.min().min():g} – {power.max().max():g} kWh. "
        f"Tamamen boş bina {power.isna().all().sum()}.",
        f"- Bina bazında Q1 − 1,5 × IQR ve Q3 + 1,5 × IQR dışındaki "
        f"{extreme.sum()} okuma {extreme.gt(0).sum()} binaya ait. "
        f"{(iqr == 0).sum()} binada IQR sıfır. Mevsim ve kullanım farkları nedeniyle "
        "bu tarama yalnızca inceleme amaçlıdır. Eşikler özellik veya silme kuralı değildir.",
        "", "En yüksek beş bina tepe değeri", "",
        "| Bina | Tepe kWh | Medyan kWh | Aday sayısı |", "|---|---:|---:|---:|"]
    for key, peak in power.max().nlargest(5).items():
        lines.append(f"| {key} | {peak:.3f} | {power[key].median():.3f} | {extreme[key]} |")
    lines.extend([
        "", "## Kimlik ve kapsam", "",
        f"- Metadata karşılığı olmayan bina {len(ids - set(meta.building_id))}, "
        f"elektrik dosyasında olmayan metadata binası {len(set(meta.building_id) - ids)}, "
        f"elektrik işaretiyle simetrik fark {len(ids ^ registered)}.",
        f"- Hava kaydı olmayan site {len(set(meta.site_id) - set(weather.site_id))}, "
        f"metadata dışı hava sitesi {len(set(weather.site_id) - set(meta.site_id))}, "
        f"site başına birden fazla saat dilimi {(meta.groupby('site_id').timezone.nunique() > 1).sum()}.",
        f"- Geçersiz alan {invalid_count(meta[['sqm']], area)}, pozitif olmayan alan "
        f"{area.sqm.le(0).sum()}, eksik kullanım türü {meta.primaryspaceusage.isna().sum()}.",
        f"- Geçersiz hava zamanı {weather.timestamp.isna().sum()}, geçersiz hava sayısı "
        f"{invalid_count(weather[WEATHER], w)}, negatif yağış (1 / 6 saat) "
        f"{w.precipDepth1HR.lt(0).sum()} / {w.precipDepth6HR.lt(0).sum()}. "
        "Negatif derinlik ölçüm olarak yorumlanamaz. Kod anlamını varsaymadan eksik tutuyoruz.",
        "", "| Site | Eksik hava saati | Izgara dışı saat | Eksik sıcaklık (mevcut satır) |",
        "|---|---:|---:|---:|"])
    for site, group in weather.groupby("site_id"):
        seen = pd.DatetimeIndex(group.timestamp.unique())
        lines.append(f"| {site} | {len(hours.difference(seen))} | "
                     f"{len(seen.difference(hours))} | {group.airTemperature.isna().sum()} |")
    report("02-kalite", lines)


if __name__ == "__main__":
    main()
