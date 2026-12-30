# SmartEnergy

AI-Based Energy Consumption Forecasting and Analysis System

## Proje amacı
Enerji tüketimi verilerini analiz etmek, tüketimi tahmin etmek ve tüketim örüntülerini makine öğrenmesi yöntemleriyle incelemek.

## Görev dağılımı
| Üye | Sorumluluk |
|---|---|
| 1 | Veri analizi, temizleme, ön işleme ve görselleştirme |
| 2 | Lineer ve non-lineer regresyon |
| 3 | Sınıflandırma ve kümeleme |

Ayrıntılı görevler ekip tarafından paylaşılan çalışma planına göre yürütülür.

## Kurulum
```bash
git clone https://github.com/Eng-Khairalah/SmartEnergy.git
cd SmartEnergy
python -m venv .venv
python -m pip install -r requirements.txt
```
Bağımlılıkları kurmadan önce sanal ortamı etkinleştirin (Windows: `.venv\Scripts\activate`, Linux/macOS: `source .venv/bin/activate`).

## Ekip çalışması
Her üye kendi branch'ini oluşturur. Bireysel testler, kod incelemesi ve entegrasyon testleri tamamlandıktan sonra Pull Request üzerinden main ile birleştirme yapılır. [Katkı rehberi](CONTRIBUTING.md).

## Dizinler
- `data/`: veri kaynakları
- `src/`: kaynak kod
- `tests/`: testler
- `docs/`: proje belgeleri

## Durum
Üye 1 veri hazırlama modülü için [kurulum, çalıştırma ve veri sözleşmesi](docs/preprocessing.md),
[keşif raporu](reports/preprocessing/05-kesif.md) ve [aşama günlüğü](docs/preprocessing-progress.md) yayımlandı.

Üye 2 için [saatlik elektrik tahmini notebook'u](02_regresyon.ipynb) çalıştırılmış tablolar ve grafikler içerir.
[Regresyon rehberi](docs/regression.md) kurulum, deney kapsamı ve yeniden çalıştırma adımlarını açıklar.
