# SmartEnergy

[SmartEnergy.ipynb](SmartEnergy.ipynb) tek dosyada veri hazırlama, saatlik elektrik tahmini, sınıflandırma ve kümeleme adımlarını içerir. Kaydedilen çıktılar, veriyi indirmeden de okunabilir. [Proje raporu ve sunum akışı](docs/sonuclar.md) sonuçları ve sınırlamaları özetler.

| Bölüm | Çalışma |
|---|---|
| 1 | Dört CSV, kalite kontrolü, temizlik, görselleştirme ve Parquet üretimi |
| 2–10 | Fox'ta 12 konaklama binasının bir saat ileri tüketimi ve tüm bölgelerde ayrı bir lineer model |
| 11 | Aynı 12 bina için beş sınıflandırıcı, karışıklık matrisleri ve sınıf değişimi analizi |
| 12 | 1.543 eğitim profili, K-Means, dirsek, silüet ve PCA |
| 13 | Seçilen modellerin ve test sonuçlarının Streamlit için kaydedilmesi |

Sunumda [çevrimdışı HTML dosyasını](docs/SmartEnergy.html) indirip tarayıcıda açın. Üst menüden bölümlere geçebilir ve kod hücrelerini gizleyebilirsiniz.

## Windows üzerinde kurulum

Python 3.13 ve PowerShell ile proje kökünde başlayın. Mevcut bir sanal ortam varsa ilk satırı atlayın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name python3 --display-name "Python 3 (SmartEnergy)"
```

[Building Data Genome Project 2](https://github.com/buds-lab/building-data-genome-project-2) kaynaklı dört dosyayı açıp aşağıdaki adlarla yerleştirin. [Girdi şeması ve dosya boyutları](docs/preprocessing.md) kullanılan sürümü tanımlar.

```text
data/raw/
    electricity.csv
    electricity_cleaned.csv
    metadata.csv
    weather.csv
```

## Notebook ve uygulama

```powershell
.\.venv\Scripts\python.exe -m jupyterlab SmartEnergy.ipynb
```

**Python 3 (SmartEnergy)** çekirdeğini seçin. **Kernel → Restart Kernel and Run All Cells** ile çalıştırın. İlk çalıştırmada eksik olan Parquet tabloları üretilir. Tablolar hazırsa bu adım atlanır. Ön işleme kodunu veya veriyi değiştirdikten sonra tam yenileme için önce `python -m src.preprocessing` çalıştırın.

Arayüzü kullanmadan çalıştırmak için alternatif komut aşağıdadır. Çıktılar notebook'a kaydedilir.

```powershell
.\.venv\Scripts\python.exe -m nbconvert --execute --to notebook --inplace SmartEnergy.ipynb --ExecutePreprocessor.timeout=1200
```

Son hücreler tamamlandıktan sonra ikinci bir PowerShell penceresinde uygulamayı başlatın.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

[Yerel uygulamayı açın](http://127.0.0.1:8501). Durdurmak için sunucunun terminalinde Ctrl+C kullanın. Linux ve macOS üzerinde Python yolu `.venv/bin/python`.

- **Saatlik tahmin** ekranında Fox için bina, tarih ve hedef saati seçin. Son tüketim ve sıcaklık değiştirildiğinde seçilen saatin tahmini yeniden hesaplanır. CSV indirmesi gözlenen test gününü içerir.
- **Model sonuçları** ekranında doğrulama ve test ölçütleri ile seçilen sınıflandırıcının karışıklık matrisini inceleyin.
- **Bina kümeleri** ekranında bölgeye göre filtreleyin ve bir binanın ortalamasını küme medyanıyla karşılaştırın.

## Doğrulama ve çıktı dosyaları

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Entegrasyon testleri yerel uygulama çıktıları varsa 53.014 saatin tahminlerini yeniden hesaplar ve 1.543 profili kontrol eder. Çıktılar yoksa bu iki test atlanır. Model dosyasını yalnızca kendi çalıştırdığınız notebook'tan üretin. CSV, Parquet ve `data/processed/app/models.joblib` Git'e eklenmez.

[Ön işleme](docs/preprocessing.md) · [Regresyon](docs/regression.md) · [Veri envanteri](reports/preprocessing/01-envanter.md) · [Katkı rehberi](CONTRIBUTING.md)

Veri kaynağı [Miller ve arkadaşları (2020)](https://doi.org/10.1038/s41597-020-00712-x). Veriden türetilen şekiller ve özetler [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamında paylaşılır.
