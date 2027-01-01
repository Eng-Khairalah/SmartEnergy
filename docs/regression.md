# Bir saat ileri elektrik tahmini

[SmartEnergy.ipynb](../SmartEnergy.ipynb) sunum için çalıştırılmıştır. Kaydedilmiş grafikleri ve tabloları görmek için GitHub veya VS Code üzerinden açabilirsiniz. Yeniden eğitim için aşağıdaki adımları uygulayın.

[Ortak kurulum ve çalıştırma rehberi](../README.md) tüm bölümlerin bağımlılıklarını ve ham veri hazırlığını kapsar. Regresyon deneyleri 2–10. bölümlerdedir.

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
