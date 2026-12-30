# Bir saat ileri elektrik tahmini

[02_regresyon.ipynb](../02_regresyon.ipynb) sunum için çalıştırılmıştır. Kaydedilmiş grafikleri ve tabloları görmek için GitHub veya VS Code üzerinden açabilirsiniz. Yeniden eğitim için aşağıdaki adımları uygulayın.

## Windows üzerinde çalıştırma

Python 3.13 ile proje kökünde PowerShell açın. Mevcut bir `.venv` kullanıyorsanız ilk komutu atlayın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-regression.txt
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name python3 --display-name "Python 3 (SmartEnergy)"
```

`data/processed/forecast.parquet` hazırsa doğrudan JupyterLab'i açın. Dosya yoksa [ön işleme rehberindeki](preprocessing.md) dört CSV'yi `data/raw/` altına koyup aşağıdaki komutu çalıştırın. CSV ve Parquet dosyaları yerelde kalır.

```powershell
.\.venv\Scripts\python.exe -m src.preprocessing
```

JupyterLab'i başlatın. Notebook içinde proje ortamını seçip **Kernel → Restart Kernel and Run All Cells** komutuyla tüm hücreleri sırayla çalıştırın.

```powershell
.\.venv\Scripts\python.exe -m jupyterlab 02_regresyon.ipynb
```

## Deney kapsamı

- Fox bölgesindeki 12 konaklama binası, aynı kullanım türünde farklı tüketim düzeylerini karşılaştırmak için seçildi. Bu grupta 105.212 eğitim, 52.104 doğrulama ve 53.014 test çifti bulunuyor. Son ölçüm, basit lineer, çoklu lineer, geriye doğru eleme, ikinci derece polinom ve Random Forest aynı saatlerde karşılaştırılıyor.
- Her örnekte son ölçüm ve o saatteki hava bilgileri biliniyor. Tahmin ufku bir saat. Girdi sütunları 1. üyenin hazırladığı [şemadan](../reports/preprocessing/06-ozellikler.md) seçildi. Aynı bölge ve kullanım türüyle çalıştığımız için bu iki sabit kategori modele girmiyor.
- Eğitim ve değerlendirme zamanları ortak UTC sınırlarıyla ayrıldı. Medyan, ölçek, değişken seçimi ve katsayılar yalnızca eğitimden öğreniliyor. Yöntem seçiminde doğrulama MAE değeri kullanılıyor. Test bölümü son değerlendirme için ayrıldı.
- Ek deneyde tüm bölgelerin 13.094.864 eğitim çiftiyle ayrı bir basit lineer model kuruluyor. Bu model, son ölçümü tekrarlama yöntemiyle 6.688.447 test çifti üzerinde karşılaştırılıyor. Bu toplam eğitimde görülmeyen 33 binayı da içeriyor.

## Sunum sırası

1. İlk tabloda her satırın sonraki saat hedefini gösterin. Son ölçüm 80 kWh iken basit modelin tahminini denklemle açıklayın.
2. Çoklu lineer modelin katsayılarını ve polinom modelin sıcaklık eğrisini karşılaştırın. Polinom modelde 11 girdi 77 terime dönüşüyor.
3. Modelleri doğrulama hatasına göre sıralayın. Test sonuçlarında MAE ve RMSE'nin neden ayrı sıralamalar verebildiğini tartışın.
4. Haftalık grafikte ani düşüşü ve bina bazında kazançları gösterin. Fox'taki sonucu tüm bölgelere genellemenin sınırlarını açıklayın.

## Tekrar doğrulama

Proje kökünden şu komutlarla ön işleme testlerini ve notebook'un gerçek verili çalıştırmasını ayrı ayrı kontrol edebilirsiniz. İkinci komut geçici bir çıktı üretir.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
New-Item -ItemType Directory -Force tmp | Out-Null
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute 02_regresyon.ipynb --output-dir tmp --ExecutePreprocessor.timeout=240
```
