"""Descriptive figures using observed values, with explicit aggregation units."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from .io import OUT, REPORTS, read_table, report

CATEGORIES = {
    "Education": "Eğitim", "Office": "Ofis", "Entertainment/public assembly": "Etkinlik",
    "Lodging/residential": "Konaklama", "Public services": "Kamu", "Other": "Diğer",
    "Healthcare": "Sağlık", "Parking": "Otopark", "Warehouse/storage": "Depo",
    "Manufacturing/industrial": "Sanayi", "Retail": "Perakende", "Services": "Hizmet",
    "Technology/science": "Teknoloji", "Food sales and service": "Gıda",
    "Utility": "Altyapı", "Religious worship": "İbadet",
}
TEAL, BLUE, ORANGE = "#00796d", "#214574", "#c35a21"


def save(fig, name):
    folder = REPORTS / "figures"
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / f"{name}.png", dpi=135, bbox_inches="tight")
    plt.close(fig)


def main():
    sns.set_theme(style="whitegrid", font_scale=.94)
    raw = read_table("electricity").drop(columns="timestamp")
    before = [raw.isna().sum().sum(), raw.eq(0).sum().sum()]
    del raw
    power = pd.read_parquet(OUT / "electricity.parquet")
    meta = pd.read_parquet(OUT / "metadata.parquet").set_index("building_id").loc[power.columns]
    weather = pd.read_parquet(OUT / "weather.parquet")
    ts = power.index
    values = power.to_numpy()
    valid = values[np.isfinite(values)]
    stats = pd.Series(valid).describe(percentiles=[.25, .5, .75, .95, .99])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    axes[0].hist(np.log1p(valid), bins=65, color=TEAL)
    axes[0].set(title="Tüketim dağılımı", xlabel="ln(1 + kWh)", ylabel="Bina-saat sayısı")
    after = [power.isna().sum().sum(), power.eq(0).sum().sum()]
    ref = read_table("electricity_cleaned").drop(columns="timestamp")
    comparison = [before, after, [ref.isna().sum().sum(), ref.eq(0).sum().sum()]]
    del ref, valid
    pd.DataFrame(comparison, columns=["Eksik", "Sıfır"], index=["Ham", "Temiz", "Referans"]
                 ).div(1e6).plot.bar(ax=axes[1], color=[BLUE, ORANGE], rot=0)
    axes[1].set(title="Temizleme kararının etkisi", ylabel="Milyon bina-saat")
    save(fig, "dagilim")

    missing = power.isna().groupby(ts.strftime("%Y-%m")).mean().T.groupby(meta.site_id).mean()
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.heatmap(missing * 100, cmap="YlGnBu", ax=ax, cbar_kws={"label": "Eksik (%)"})
    ax.set(title="Aylık elektrik verisi kaybı", xlabel="Yıl ve ay", ylabel="Site")
    save(fig, "eksik")

    hourly = power.mean(axis=1)
    fig, axes = plt.subplots(3, 1, figsize=(11, 9), layout="constrained")
    for mask, label, color in [(ts.day_of_week < 5, "Hafta içi", BLUE),
                               (ts.day_of_week >= 5, "Hafta sonu", ORANGE)]:
        curve = hourly[mask].groupby(ts[mask].hour).mean()
        axes[0].plot(curve.index, curve, marker=".", color=color, label=label)
    axes[0].set(title="Gün içi tüketim", xlabel="Yerel saat", xticks=range(0, 24, 2))
    axes[0].legend()
    for ax, freq, title, color in [(axes[1], "D", "Günlük seyir", TEAL),
                                   (axes[2], "MS", "Aylık seyir", BLUE)]:
        trend = hourly.resample(freq).mean()
        ax.plot(trend.index, trend, color=color)
        ax.set(title=title, xlabel="Tarih")
    for ax in axes:
        ax.set_ylabel("Ortalama saatlik kWh")
    save(fig, "zaman")

    uses = meta.primaryspaceusage.map(CATEGORIES).fillna("Belirtilmemiş")
    categories = power.mean().groupby(uses).median().sort_values()
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(categories.index, categories, color=TEAL)
    ax.set(title="Kullanım türüne göre tipik bina", xlabel="Bina ortalamalarının medyanı (kWh/saat)",
           ylabel="Kullanım türü")
    save(fig, "kullanim")

    site_hour = power.T.groupby(meta.site_id).mean().T
    panel = site_hour.reset_index().melt(id_vars="timestamp", var_name="site_id",
                                         value_name="Elektrik")
    joined = panel.merge(weather, on=["site_id", "timestamp"], validate="one_to_one")
    labels = {"airTemperature": "Hava", "dewTemperature": "Çiy", "windSpeed": "Rüzgâr",
              "seaLvlPressure": "Basınç", "precipDepth1HR": "Yağış"}
    corr = joined[["Elektrik", *labels]].rename(columns=labels).corr()
    bins = joined.airTemperature.floordiv(2) * 2 + 1
    profile = joined.groupby(bins).Elektrik.agg(["mean", "count"])
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    axes[0].scatter(profile.index, profile["mean"], s=6 + 120 * profile["count"] /
                    profile["count"].max(), color=TEAL)
    axes[0].set(title="Sıcaklık ve tüketim", xlabel="2 °C aralığının merkezi (°C)",
                ylabel="Site-saat ortalaması (kWh/bina)")
    sns.heatmap(corr, cmap="vlag", annot=True, fmt=".2f", vmin=-1, vmax=1,
                ax=axes[1], square=True, cbar=False)
    axes[1].set_title("Pearson korelasyonu")
    axes[1].tick_params(axis="x", labelrotation=35)
    save(fig, "hava")
    lines = ["# Keşifsel veri analizi", "", "## Gözlenen saatlik elektrik (kWh)", "",
             "| İstatistik | Değer |", "|---|---:|"]
    for label, value in zip(["Sayı", "Ortalama", "Standart sapma", "En küçük", "%25",
                             "Medyan", "%75", "%95", "%99", "En büyük"], stats):
        lines.append(f"| {label} | {value:.3f} |")
    lines.extend([
        "", "![Dağılım ve temizlik](figures/dagilim.png)", "",
        "Sağ kuyruk nedeniyle yatay eksen logaritmik dönüştürüldü. "
        "Ham ve temiz sayımların eşitliği sıfırların korunmasından kaynaklanır.",
        "", "![Eksik oranı](figures/eksik.png)", "",
        f"En yüksek site-ay kaybı %{100 * missing.max().max():.2f}. "
        f"Tam kayıp ay sayıları {missing.eq(1).sum(axis=1).loc[lambda s: s > 0].to_dict()}. "
        "Her bina aynı ağırlıktadır. Eksiklik siteye göre değiştiği için toplamlar yanıltıcı olabilir.",
        "", "![Zaman](figures/zaman.png)", "",
        f"Her saatte gözlenen binaların ortalaması alındı. Saatlere eşit ağırlık verildi. "
        f"Hafta içi {hourly[ts.day_of_week < 5].mean():.2f}, hafta sonu "
        f"{hourly[ts.day_of_week >= 5].mean():.2f} kWh. "
        f"En yüksek aylık ortalama {trend.idxmax():%Y-%m} döneminde {trend.max():.2f} kWh.",
        "", "![Kullanım](figures/kullanim.png)", "",
        f"Başta {categories.idxmax()} ({categories.max():.2f} kWh/saat) geliyor. "
        "Tamamen boş binalar medyana girmez. Alan ve grup büyüklükleri eşit değildir.",
        "", "![Hava](figures/hava.png)", "",
        f"Her eşleşmiş site-saatte mevcut binaların ortalaması kullanıldı. Nokta büyüklüğü "
        f"gözlem sayısıyla artar. İkili tam gözlemlerde sıcaklık ve tüketim için "
        f"r = {corr.loc['Elektrik', 'Hava']:.3f}. Site bileşimi ve mevsim etkileri "
        "karışabilir. Doğrusal ilişki nedensellik göstermez. Tam dönem özeti model girdisi değildir."])
    report("05-kesif", lines)


if __name__ == "__main__":
    main()
