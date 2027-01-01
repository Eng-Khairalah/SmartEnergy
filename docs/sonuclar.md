# SmartEnergy • Proje raporu ve sunum akışı

**Araştırma sorusu** — Bir binanın son ölçümüne hava durumu, alan ve takvim bilgilerini eklersek bir saat sonraki elektrik tüketimini daha iyi tahmin edebilir miyiz?

## Veri ve değerlendirme

[Building Data Genome Project 2](https://doi.org/10.1038/s41597-020-00712-x) verisinde 19 bölgede 1.578 bina ve 17.544 yerel saat bulunuyor. 27.684.432 bina-saatin 1.312.095'inde ölçüm eksik. Hazır referans dosyası 1.159.758 sıfırı boş bırakıyor. Gerçek sıfırla kesintiyi ayırt edemediğimiz için ham sıfırları koruduk. Dört bina iki yıl boyunca sürekli sıfır gösteriyor. [Temizlik denetimi](../reports/preprocessing/03-temizlik.md) ayrıntıları içeriyor.

Bir sonraki saatin ölçümü eksikse hedefi doldurmadık. Aynı binanın birbirini izleyen iki ölçümü arasında hem UTC hem yerel saatte bir saat olmasını şart koştuk. Toplam 26.342.275 çift kaldı. 2017 öncesi eğitim, 2017'nin ilk yarısı doğrulama, ikinci yarısı test için ayrıldı. Bölüm sınırlarını geçen çiftler dışarıda bırakıldı.

Ana deney Fox bölgesinde konaklama amacıyla kullanılan 12 binayı kapsıyor. 105.212 eğitim, 52.104 doğrulama ve 53.014 test çifti var. Bu grup ortak kullanım türü ve bölgede farklı bina büyüklüklerini karşılaştırmaya olanak veriyor. Tahmin anında mevcut tüketimin ve eşzamanlı hava ölçümlerinin bilindiğini varsaydık. Modelleri doğrulamada seçtik.

## Bir sonraki saatin tüketimi

| Yöntem | Test MAE (kWh) | Test RMSE (kWh) | Test R² |
|---|---:|---:|---:|
| Son ölçümü tekrarlama | 4,838 | 9,563 | 0,99282 |
| Basit lineer | 4,892 | 9,554 | 0,99284 |
| Çoklu lineer | 4,994 | 9,517 | 0,99289 |
| Geriye eleme | 4,991 | 9,516 | 0,99289 |
| İkinci derece polinom | 5,337 | 9,117 | 0,99348 |
| Random Forest | 4,325 | 8,349 | 0,99453 |

**Random Forest ortalama mutlak hatayı %10,61 azalttı.** Kazanç 12 binanın altısında görüldü. Wallace binasında hata ortalama 2,10 kWh azalırken Warren'da 0,39 kWh arttı. En iyi genel sonuç, her bina için en iyi seçim olmayabilir.

Ayrı deneyde tüm bölgeler üzerinde yeniden eğitilen basit lineer regresyonun test MAE değeri 9,31 kWh, son ölçümü tekrarlamanın 6,92 kWh oldu. Buradaki 6.688.447 test çifti, eğitimde görülmeyen 33 binayı da kapsıyor. Fox'ta eğitilen Random Forest bu geniş grupta değerlendirilmedi.

## Düşük, orta ve yüksek tüketim

Eğitim hedeflerinin %33,33 ve %66,67 yüzdeliklerinden yaklaşık 53,493 ve 136,690 kWh sınırlarını öğrendik. Her iki sınır değeri de alt sınıfa ait. Testte aynı sınırlar kullanıldı. Lojistik regresyon, KNN, karar ağacı, Random Forest ve XGBoost'u makro F1 ile karşılaştırdık.

| Ölçüt | XGBoost | Son ölçümün sınıfı |
|---|---:|---:|
| Doğruluk | %98,99 | %98,74 |
| Makro F1 | 0,98993 | 0,98738 |

Sınıfın değiştiği 669 saatin 337'sinde XGBoost yeni sınıfı doğru bildi. Değişim anlarındaki doğruluk **%50,37**. Genel doğruluğun yüksekliği büyük ölçüde sınıfların saatten saate sabit kalmasından kaynaklanıyor. Geçişlerde ek doğrulama gerekeceği için bu çıktıyı tek başına alarm olarak kullanmıyoruz.

## Bina profilleri

Eğitim döneminde 1.543 bina için ortalama tüketim, standart sapma, hafta içi ve hafta sonu ortalamaları ile alanı kullandık. Medyan doldurma, log(1 + x) ve ölçeklemeden sonra 2–8 küme denedik. En yüksek silüet puanı 0,483 ile iki kümede gerçekleşti. İki PCA bileşeni toplam varyansın %96,9'unu açıklıyor.

| Küme | Bina | Saatlik bina ortalamalarının medyanı | Medyan alan |
|---|---:|---:|---:|
| 1 | 633 | 15,61 kWh | 1.665,5 m² |
| 2 | 910 | 125,73 kWh | 8.834,1 m² |

İlk grupta eğitim döneminde yalnız sıfır gösteren 11 bina var. Bu sayaçların kapsamı, bir verimlilik yorumu yapmadan önce incelenmeli. Alan farkı da tüketim düzeyini etkileyebilir.

## Sınıfta gösterim sırası

1. **Veri** — Notebook'un ilk bölümünde sıfır ile eksik ölçüm arasındaki farkı ve ham verinin referansla karşılaştırmasını gösterin.
2. **Regresyon** — 80 kWh son ölçümün basit doğruyla 80,21 kWh tahmin verdiğini gösterin. Modelin katkısını anlamak için son ölçümün neden karşılaştırmaya katıldığını açıklayın.
3. **Sınıflandırma** — Karışıklık matrisinden sonra sınıfın değiştiği 669 saate geçin. Genel doğruluğun sınıf değişikliklerini ne ölçüde gizlediğini anlatın.
4. **Kümeleme** — İki kümeyi silüet grafiğiyle gerekçelendirin. PCA'nın sadece görselleştirme için kullanıldığını belirtin.
5. **Uygulama** — Stephen, 6 Temmuz 2017, 10.00 seçimini açın. Son ölçüm 67,14 kWh, tahmin 68,20 kWh, gerçek 51,34 kWh. Beklenmeyen düşüşü gösterin. Son ölçümü değiştirip tahmini tekrar alın. Son olarak Stephen'ın kümedeki yerini gösterin.

[Notebook](../SmartEnergy.ipynb) · [Kurulum](../README.md) · [Veri lisansı](https://creativecommons.org/licenses/by-sa/4.0/)
