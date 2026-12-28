# Bir saat ileri tahmin

Doğrulama başlangıcı 2017-01-01 00:00:00+00:00, test başlangıcı 2017-07-01 00:00:00+00:00. İlk yılın mevsimlerini eğitime, ikinci yılın iki yarısını doğrulama ve teste ayırmak için tüm sitelerde ortak UTC sınırı uygulandı. Etiket diğer döneme taşınamaz. Hem yerel hem UTC farkı tam bir saat olmalıdır.

| Bölüm | Çift | Bina | Eğitimde görülmeyen bina |
|---|---:|---:|---:|
| train | 13094864 | 1543 | 0 |
| validation | 6558964 | 1547 | 31 |
| test | 6688447 | 1537 | 33 |

Toplam 26342275 çift. 1342157 satırın ölçümü veya izleyen saati eksik, zaman geçişi riskli ya da dönem sınırı aşılıyor.
Eğitim döneminde gözlemi olan 1543 bina için ayrı profil üretildi.

## forecast.parquet

| Alan | Arrow türü |
|---|---|
| building_id | string |
| timestamp | timestamp[us] |
| electricity_kwh | double |
| site_id | string |
| timezone | string |
| primaryspaceusage | string |
| sqm | double |
| airTemperature | double |
| dewTemperature | double |
| windSpeed | double |
| seaLvlPressure | double |
| precipDepth1HR | double |
| weather_matched | bool |
| dst_uncertain | bool |
| hour | int8 |
| day_of_week | int8 |
| month | int8 |
| weekend | int8 |
| time_utc | timestamp[us, tz=UTC] |
| target_kwh_1h | double |
| split | string |
