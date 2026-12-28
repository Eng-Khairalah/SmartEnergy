# SmartEnergy | Üye 1 veri hazırlama rehberi

## Tekrar üretim

Kök dizinde Python 3.13.5 ile doğrulanan kurulum aşağıdadır. Sanal ortam ve veri yerel kalır. Windows PowerShell için

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-preprocessing.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m src.preprocessing
```

Linux ve macOS üzerinde yorumlayıcı yolu `.venv/bin/python`. Bağımlılıkların tam sürümleri test ortamından kaydedildi. PyArrow sütun seçimi, sıkıştırma ve satır grupları için, tzdata IANA saat dilimi takvimi için gereklidir. Ana komut aynı adlarla yerel çıktıları ve raporları yeniden üretir. İşlem hatayla biterse eski ve yeni çıktıları birlikte kullanmayın. Tek aşamayı yeniden çalıştırmak için örneğin `python -m src.preprocessing.validate` kullanılabilir.

### Girdi sözleşmesi

[Miller ve arkadaşları, Scientific Data (2020)](https://doi.org/10.1038/s41597-020-00712-x) tarafından yayımlanan [Building Data Genome Project 2](https://github.com/buds-lab/building-data-genome-project-2) kullanıldı. Kaynak deponun [lisansı](https://github.com/buds-lab/building-data-genome-project-2/blob/master/LICENSE) CC BY-SA 4.0. Şekiller ve özetler bu çalışmadan türetilmiştir ve aynı [lisansla](https://creativecommons.org/licenses/by-sa/4.0/) paylaşılır. Ham ve işlenmiş tablolar Git'e dahil değildir.

`data/raw/` altında UTF-8, virgül ayrımlı, başlıklı dört CSV gerekir. Boş hücre eksiktir. Saat biçimi yerel `YYYY-MM-DD HH:MM:SS`. Elektrik ve hava için zaman yorumu ile ölçü birimleri [veri makalesine](https://doi.org/10.1038/s41597-020-00712-x), sayımlar yerel dosyalara dayanır.

| Dosya | Satır × sütun | Görev |
|---|---:|---|
| electricity.csv | 17544 × 1579 | timestamp ve her bina için bir saatlik kWh sütunu |
| electricity_cleaned.csv | 17544 × 1579 | Aynı anahtarlarla yalnızca referans |
| weather.csv | 331166 × 10 | site_id ve timestamp başına bir hava kaydı |
| metadata.csv | 1636 × 32 | building_id başına bir bina, site, saat dilimi, alan ve kullanım |

[Envanter](../reports/preprocessing/01-envanter.md) her sütunun adını, türünü, eksik ve farklı değer sayısını içerir. Kaggle kimlikleri kullanılmaz. Dört dosyadan biri eksikse ana işlem yolunu bildirip durur.

## Bulgular ve kararlar

1. [Kalite](../reports/preprocessing/02-kalite.md) her binanın çeyrekler arası aralığına göre 932966 adayı gösterir. En yüksek okuma 221228 kWh. Sayaç doğrulaması olmadan silmek dağılımı bozar. İki binada hiç okuma yoktur. Tüm dönemdeki tanımlayıcı ölçüler özelliklere taşınmaz.
2. [Temizlik](../reports/preprocessing/03-temizlik.md) sonucunda ham ve temiz tablonun her birinde 26372337 dolu ve 1312095 boş hücre var. Geçersiz elektrik değeri, negatif elektrik ve tekrar yok. Referansla doluluk farkının tamamı 1159758 sıfırdan kaynaklanır. Sıfırların hatalı olma olasılığı sürer. Uzun boşluklarda ve hedefte değer uydurulmaz. Negatif yağış derinliği eksik tutulur. Aynı kaydın tam kopyası tekilleştirilir, çelişkide seçim yapmak yerine işlem durur.
3. [Birleştirme ve şema](../reports/preprocessing/04-birlestirme.md) 1578 binayı ve 19 siteyi kapsar. Bina kaydı bulunan 58 ek kimlik elektrik sütunu değildir. 94521 bina-saat için hava satırı yoktur. Yerel saatler doğrudan bağlanır. 6312 riskli saat saklanır ancak tahmin çiftlerinden çıkarılır.
4. [Beş şekil ve yorum](../reports/preprocessing/05-kesif.md) dağılımın sağa çarpık olduğunu gösterir. Medyan 54,377 kWh iken ortalama 138,542 kWh. Hafta içi saatlik ortalama hafta sonundan yüksek. Swan sitesinde 2016 boyunca elektrik verisi yok. Farklı dönemlerin bina bileşimi aynı olmayabilir. Tahmin değerlendirmesinde eğitimde görülmeyen binaları ayrıca raporlayın.

## Çıktı sözleşmesi

Tüm tablolar `data/processed/` altındadır. Saatlik enerji kWh, alan m², hava ve çiy sıcaklığı °C, rüzgâr hızı m/s, basınç hPa, saatlik yağış mm.

| Parquet | Satır anlamı | Kullanım |
|---|---|---|
| electricity | Yerel saat indeksli geniş tablo | Temiz elektrik, boş hücreler korunur |
| weather | site_id, timestamp | Sekiz hava alanı |
| metadata | building_id | site_id, timezone, primaryspaceusage, sqm, electricity |
| integrated | building_id, timestamp | Uzun tablo, eksik saatlik ölçümler dahil |
| forecast | building_id, timestamp | Uygun t ve t+1 çifti, [alanlar ve bölüm sayıları](../reports/preprocessing/06-ozellikler.md) |
| buildings | building_id indeksi | Eğitim dönemine ait bina özeti |

Dönüşümde bina geçmişi bölünmez. En çok 32 bina tek satır grubuna yazılır. Parquet dosyalarını yeniden bölmeden kullanın. Tarih sırası bina içindedir. Satır numarasına göre eğitim ve test seçmeyin.

## Zaman ve özellik sözleşmesi

Tahmin zamanı t ölçümünün ve eşzamanlı havanın alındığı andır. Kaynak, ölçümlerin ne kadar gecikmeyle yayımlandığını belirtmez. Gerçek zamanlı kullanımda geç gelen alanları bina içinde geciktirin veya çıkarın. Gelecekteki hava ve enerjiyi girdi yapmayın. Aynı binanın bir sonraki ölçümü hem yerel saatte hem UTC'de tam 1 saat sonra olmalıdır. İki uçta da elektrik gereklidir. Yaz saati geçişlerinde tekrarlı veya olmayan saati tahmin etmiyoruz.

Ortak UTC takviminde 2017 başından önce eğitim, 2017 ilk yarısı doğrulama, 1 Temmuz 2017 ve sonrası testtir. İlk yıl mevsimlerin tamamını kapsar. Sınırı aşan çiftler dışlanır. Saat dilimi dönüşümü nedeniyle yerel yıl ile UTC yılı farklı olabilir. Saat, haftanın günü (Pazartesi 0), ay (1–12) ve hafta sonu (0/1) yerel t üzerinden hesaplanır. Bunlar günlük ve mevsimsel kullanım ritmini temsil eder. Sayısal saat doğrusal ölçekte gece yarısı çevresindeki yakınlığı tek başına yansıtmaz.

### Üye 2 ve Üye 3 için ortak saatlik arayüz

Aşağıdaki bellek sınırlı örnek bir bina seçer. Kendi kapsamınızda tüm eğitim satırlarını belirleyin. Dönüştürücüyü her parçada yeniden öğrenmeyin.

```python
import pandas as pd
from src.preprocessing.io import OUT
from src.preprocessing.features import INPUTS, TARGET, fit_preprocessor

pairs = pd.read_parquet(OUT / "forecast.parquet",
                        filters=[("building_id", "==", "Bull_education_Dottie")])
parts = {name: group for name, group in pairs.groupby("split")}
prep = fit_preprocessor(parts["train"])
X = {name: prep.transform(group[INPUTS]) for name, group in parts.items()}
y = {name: group[TARGET] for name, group in parts.items()}
```

- Regresyonda hedef `target_kwh_1h`. X yalnızca t anındaki elektrik, alan, beş hava değişkeni, takvim, site ve kullanım türünden oluşur. Kimlik, UTC zamanı, bölüm ve hedef ayrı kalır. Sayısal boşluklar eğitim medyanıyla, tamamen boş sütunlar sıfırla doldurulur. Standartlaştırma eğitim ortalamasını ve ölçeğini kullanır. Kategorilerde eksik değer ayrı tutulur. One-hot kodlama bilinmeyen değeri sıfır vektörü yapar. Matris seyrek olabilir.
- Sınıflandırma için aynı X kullanılabilir. Gelecek tüketim sınıfı istenirse y üzerinde ekipçe kararlaştırılacak etiket kuralını uygulayın. Veriden öğrenilen sınırları yalnızca eğitimde belirleyin ve sabitleyin. Henüz nihai eşik yoktur. Mevcut saat tüketimini sınıflandırmak ayrı bir görevdir ve aynı tüketimin X içinde tutulması sızıntı olur.
- Kümeleme için `pd.read_parquet(OUT / "buildings.parquet")` okuyun. `src.preprocessing.features.CLUSTER` ortalama, örnek standart sapma, hafta sonu ve hafta içi ortalamaları ile alanı seçer. `observations` kapsam kontrolüdür. İlk UTC sınırından önceki geçerli okumalar kullanılır, t+1 gerekmiyor. Veri olmayan binalar dışarıda kalır. Tek gözlemde standart sapma, ilgili gün yoksa ortalama eksik olabilir. Gerekli medyan doldurma ve ölçeklemeyi yalnızca seçilen eğitim binalarında öğrenin. Kimliği mesafe hesabına katmayın.


## Doğrulama ve kaynak kullanımı

- 19 sentetik Pytest testi geçti. Kapsamda bozuk şema, tekrar, eksik saat, yanlış eşleştirme, saat dilimi geçişleri, yeniden üretim, eğitim dışı veriyle dönüşüm öğrenmeyi reddetme ve görülmeyen kategori bulunur.
- [Yerel denetimde](../reports/preprocessing/07-dogrulama.md) 27684432 satır ve 26342275 hedef kontrol edildi. Eğitimde 13094864, doğrulamada 6558964, testte 6688447 çift var. Testteki 33 bina eğitim çiftlerinde görülmedi. Tekrar üretimde altı Parquet dosyasının SHA-256 değerleri aynı kaldı. Dört girdi değişmedi.
- Windows çalışmasında aşamaların toplamı 403,4 sn, başlatma ve ölçüm dahil geçen süre 408,8 sn, Python işleminin tepe çalışma kümesi 1949831168 bayt (1,82 GiB). Özellik üretimi 203,1 sn, çıktı doğrulaması 78,6 sn sürdü. Bu değerler donanıma bağlıdır.
- Kapsam Üye 1 modülüdür. Model performansı ve ekip dalları arası entegrasyon doğrulanmadı. [Aşama günlüğü](preprocessing-progress.md) ve [Arapça çalışma notu](preprocessing-ar.md) ayrıca mevcuttur.
