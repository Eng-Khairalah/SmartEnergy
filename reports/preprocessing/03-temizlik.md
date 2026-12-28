# Temizleme ve referans denetimi

Elektrik anahtarı bina ve yerel saat. Tam tekrar tekilleştirilir. Çelişkili anahtar veya geçersiz saat varsa işlem durur. Bozuk sayı eksik kalır. Sıfır düşük yükü ya da kesintiyi gösterebilir. Negatif değer net akışı, tepe değer gerçek bir yükü temsil edebilir. Doğrulama olmadan silmedik. Hedefleri doldurmamak ve gelecek bilgisi kullanmamak için enterpolasyon yok.

| Elektrik | Hücre | Dolu | Eksik | Tekrar (bina-saat) | Sıfır |
|---|---:|---:|---:|---:|---:|
| Ham | 27684432 | 26372337 | 1312095 | 0 | 1159758 |
| Temiz | 27684432 | 26372337 | 1312095 | 0 | 1159758 |

Çıkarılan hücre 0. Eksik yapılan geçersiz sayı 0.

## Referans

Aynı anahtarlar üzerinde karşılaştırıldı. Referans verisi çıktıya girmedi.

- Referansta 25212579 dolu, 2471853 boş hücre.
- Yalnız bizde dolu 1159758, bunların 1159758 tanesi sıfır. Yalnız referansta dolu 0.
- Ortak dolu 25212579 hücrede mutlak farkı 0,000001 kWh üstünde olan 0. En büyük mutlak fark 7.2759576e-12 kWh. Tolerans küçük kayan nokta farklarını ayırır.

## Yardımcı tablolar

Hava satırı 331166 → 331166, bina 1636 → 1636. Fiziksel olarak negatif olamayan yağış derinliği ve rüzgâr hızı ile pozitif olmayan alan eksik bırakıldı. Eksik sayıları

| Alan | Önce | Sonra |
|---|---:|---:|
| airTemperature | 128 | 128 |
| cloudCoverage | 170987 | 170987 |
| dewTemperature | 328 | 328 |
| precipDepth1HR | 133186 | 145499 |
| precipDepth6HR | 313004 | 316586 |
| seaLvlPressure | 21624 | 21624 |
| windDirection | 13005 | 13005 |
| windSpeed | 574 | 574 |
| sqm | 0 | 0 |
