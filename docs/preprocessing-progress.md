# Üye 1 | Ön işleme günlüğü

Dal `feature/data-preprocessing`. Başlangıç `105dac9`. Birleştirme ve model eğitimi kapsam dışı.
Her satır önceki doğrulanmış sürümü gösterir. Son sürüm için `git log -1 --oneline -- docs/preprocessing-progress.md` ve uzak dalı karşılaştırın.

## Plan ve durum

M0 ortam → M1 envanter → M2 kalite → M3 temizlik → M4 birleştirme → M5 keşif → M6 özellikler → M7 doğrulama → M8 teslim.
Son satır güncel durumu ve sıradaki işlemi gösterir. Raporlar `reports/preprocessing/`, yerel Parquet dosyaları `data/processed/` altındadır.

| Aşama | Önceki sürüm | Çıktı ve kontrol | Sıradaki işlem |
|---|---|---|---|
| M0 tamam | 105dac9 | Python 3.13.5 .venv, dört CSV, git check-ignore, pip check ve içe aktarma doğrulandı. PyArrow sıkıştırılmış Parquet, tzdata Windows saat dilimleri için. | M1 dosya envanterini hesapla |
| M1 tamam | 294de5b | 01-envanter.md doğrulandı. Dört tablo, aynı 1578 bina ve 17544 saat. Hava kapsamı eksik. | M2 boşluk, uç değer ve anahtar taraması |
| M2 tamam | bb57790 | 02-kalite.md ve sayı dönüşümü kontrol edildi. İki bina boş, 932966 IQR adayı, yağışta negatif kodlar var. | M3 ham veriyi temizle ve referansla eşleştir |
| M3 tamam | 877671f | 03-temizlik.md, üç yerel Parquet. Boyut ve tekrar testi geçti. 1159758 sıfır korundu, referansta boş. | M4 bina ve yerel site saatini doğrulayarak birleştir |
| M4 tamam | a5c9739 | 04-birlestirme.md ve integrated.parquet şema ve 27684432 satır doğrulandı. 94521 hava eşleşmesi yok, 6312 saat riskli. | M5 Türkçe keşif grafikleri üret |
| M5 tamam | a825406 | 05-kesif.md ve 5 PNG denetlendi. Gün adı uyarısı düzeltildi. Swan 12 ay, Crow 1 ay tamamen boş. | M6 saatlik hedef, zaman ayrımı ve bina profilleri oluştur |
| M6 tamam | 6f33b23 | 06-ozellikler.md, forecast ve buildings Parquet. 26342275 çift, testte 33 yeni bina. Dönüşüm örneği ve saat optimizasyonu sonrası 555518 satır eşitliği geçti. | M7 sentetik testleri ve gerçek çıktı denetimini çalıştır |
| M7 tamam | c9731c2 | 19 sentetik test geçti. 07-dogrulama.md, 27684432 satır ve 26342275 hedef doğrulandı. Altı çıktı birebir tekrarlandı. Süre 403,4 sn, tepe 1,82 GiB. | M8 ekip örneğini çalıştır ve belgeleri teslim et |
| M8 tamam | c2a3f5b | preprocessing.md ve preprocessing-ar.md teslim edildi. Ekip örneği üç bölümde çalıştı, yerel bağlantılar ve 19 test geçti. Üye 1 için kalan uygulama yok. | PR üzerinden ekip incelemesi ve dallar arası entegrasyon testleri. Birleştirme yapılmayacak. |
