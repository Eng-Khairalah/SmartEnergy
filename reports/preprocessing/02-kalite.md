# Veri kalitesi

Sütun bazında eksikler, türler ve tekrarlar [envanterde](01-envanter.md). Geçersiz sayı, dolu olduğu halde sonlu sayıya çevrilemeyen hücredir.

## Elektrik

- 27684432 bina-saat, 1312095 eksik veya bozuk, 0 geçersiz sayı, 0 geçersiz saat, 0 eksik saat etiketi, 0 tekrar.
- 0 negatif, 1159758 sıfır. Aralık 0 – 221228 kWh. Tamamen boş bina 2.
- Bina bazında Q1 − 1,5 × IQR ve Q3 + 1,5 × IQR dışındaki 932966 okuma 1354 binaya ait. 14 binada IQR sıfır. Mevsim ve kullanım farkları nedeniyle bu tarama yalnızca inceleme amaçlıdır. Eşikler özellik veya silme kuralı değildir.

En yüksek beş bina tepe değeri

| Bina | Tepe kWh | Medyan kWh | Aday sayısı |
|---|---:|---:|---:|
| Bull_education_Dottie | 221228.000 | 1353.000 | 964 |
| Bull_education_Delia | 55077.000 | 772.000 | 15 |
| Hog_office_Nia | 44336.461 | 1431.129 | 343 |
| Bull_education_Jeffery | 30268.000 | 540.000 | 1453 |
| Swan_unknown_Rocco | 18845.737 | 372.830 | 1003 |

## Kimlik ve kapsam

- Metadata karşılığı olmayan bina 0, elektrik dosyasında olmayan metadata binası 58, elektrik işaretiyle simetrik fark 0.
- Hava kaydı olmayan site 0, metadata dışı hava sitesi 0, site başına birden fazla saat dilimi 0.
- Geçersiz alan 0, pozitif olmayan alan 0, eksik kullanım türü 21.
- Geçersiz hava zamanı 0, geçersiz hava sayısı 0, negatif yağış (1 / 6 saat) 12313 / 3582. Negatif derinlik ölçüm olarak yorumlanamaz. Kod anlamını varsaymadan eksik tutuyoruz.

| Site | Eksik hava saati | Izgara dışı saat | Eksik sıcaklık (mevcut satır) |
|---|---:|---:|---:|
| Bear | 2 | 0 | 0 |
| Bobcat | 19 | 0 | 31 |
| Bull | 15 | 0 | 33 |
| Cockatoo | 569 | 0 | 2 |
| Crow | 684 | 0 | 0 |
| Eagle | 8 | 0 | 3 |
| Fox | 1 | 0 | 1 |
| Gator | 0 | 0 | 3 |
| Hog | 2 | 0 | 2 |
| Lamb | 44 | 0 | 2 |
| Moose | 684 | 0 | 0 |
| Mouse | 28 | 0 | 1 |
| Panther | 0 | 0 | 3 |
| Peacock | 5 | 0 | 11 |
| Rat | 5 | 0 | 6 |
| Robin | 28 | 0 | 1 |
| Shrew | 28 | 0 | 1 |
| Swan | 9 | 0 | 28 |
| Wolf | 39 | 0 | 0 |
