# Bina ve hava eşleştirmesi

Önce building_id ile metadata, sonra site_id ve timestamp ile hava soldan bağlandı. İki işlem de çoktan bire doğrulandı. Bir parçada en çok 32 binanın tüm geçmişi bulunur. Eksik tüketimler dahil tüm saatler korunur.

- Giriş 27684432, çıkış 27684432 bina-saat. Metadata eşleşmeyen 0, hava eşleşmeyen 94521.
- Saat dilimi geçişinde var olmayan veya iki anlamlı 6312 bina-saat. CSV içinde UTC farkı ve tekrar sırası yok. [BDG2 açıklamasına](https://doi.org/10.1038/s41597-020-00712-x) göre iki kaynak da yereldir. Ek kaydırma yapılmadı. IANA takvimine göre riskli saatler işaretlendi. Bunlar fiziksel zamanın kanıtı değildir.

## integrated.parquet

| Alan | Arrow türü | Eksik |
|---|---|---:|
| building_id | string | 0 |
| timestamp | timestamp[us] | 0 |
| electricity_kwh | double | 1312095 |
| site_id | string | 0 |
| timezone | string | 0 |
| primaryspaceusage | string | 333336 |
| sqm | double | 0 |
| airTemperature | double | 104412 |
| dewTemperature | double | 118591 |
| windSpeed | double | 145777 |
| seaLvlPressure | double | 3101909 |
| precipDepth1HR | double | 7936630 |
| weather_matched | bool | 0 |
| dst_uncertain | bool | 0 |

weather_matched satır eşleşmesini gösterir. Tek tek hava ölçümleri yine de eksik olabilir. dst_uncertain riskli saat işaretidir. Bulut ve 6 saatlik yağışta eksik oranı yüksek. Rüzgâr yönü dairesel. Bu alanlar ayrı hava dosyasında saklandı.
