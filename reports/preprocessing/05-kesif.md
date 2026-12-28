# Keşifsel veri analizi

## Gözlenen saatlik elektrik (kWh)

| İstatistik | Değer |
|---|---:|
| Sayı | 26372337.000 |
| Ortalama | 138.542 |
| Standart sapma | 264.545 |
| En küçük | 0.000 |
| %25 | 15.833 |
| Medyan | 54.377 |
| %75 | 149.629 |
| %95 | 557.380 |
| %99 | 1218.330 |
| En büyük | 221228.000 |

![Dağılım ve temizlik](figures/dagilim.png)

Sağ kuyruk nedeniyle yatay eksen logaritmik dönüştürüldü. Ham ve temiz sayımların eşitliği sıfırların korunmasından kaynaklanır.

![Eksik oranı](figures/eksik.png)

En yüksek site-ay kaybı %100.00. Tam kayıp ay sayıları {'Crow': 1, 'Swan': 12}. Her bina aynı ağırlıktadır. Eksiklik siteye göre değiştiği için toplamlar yanıltıcı olabilir.

![Zaman](figures/zaman.png)

Her saatte gözlenen binaların ortalaması alındı. Saatlere eşit ağırlık verildi. Hafta içi 143.72, hafta sonu 125.70 kWh. En yüksek aylık ortalama 2016-08 döneminde 155.76 kWh.

![Kullanım](figures/kullanim.png)

Başta Sağlık (181.61 kWh/saat) geliyor. Tamamen boş binalar medyana girmez. Alan ve grup büyüklükleri eşit değildir.

![Hava](figures/hava.png)

Her eşleşmiş site-saatte mevcut binaların ortalaması kullanıldı. Nokta büyüklüğü gözlem sayısıyla artar. İkili tam gözlemlerde sıcaklık ve tüketim için r = -0.084. Site bileşimi ve mevsim etkileri karışabilir. Doğrusal ilişki nedensellik göstermez. Tam dönem özeti model girdisi değildir.
