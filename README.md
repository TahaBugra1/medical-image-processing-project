# BUS-BRA: Meme Ultrasonunda Lezyon Segmentasyonu ve Benign/Malign Sınıflandırma

Medikal Görüntü İşleme dersi projesi. Veri seti: [BUS-BRA (Zenodo)](https://zenodo.org/records/8231412), CC BY 4.0.

- Yol haritası ve deney protokolü: [PLAN.md](PLAN.md)
- Proje kuralları: [CLAUDE.md](CLAUDE.md)

## Kurulum

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
pip install -e .
```

## Veri

BUS-BRA'yı Zenodo'dan indirip `data/raw/BUSBRA/` altına açın. Ham veri git'e eklenmez.

## Fold'lar ve deneyler

Resmi dış fold'u test için ayırıp kalan hastalardan hasta düzeyinde validation
oluşturun:

```python
import albumentations as A
from torch.utils.data import DataLoader

from busbra.data.dataset import BUSBRADataset
from busbra.data.meta import load_metadata
from busbra.data.splits import make_fold_split

split = make_fold_split(load_metadata(), fold=1, val_fraction=0.15, seed=42)
transform = A.Compose([A.Resize(256, 256)])
train_data = BUSBRADataset(split.train, transform=transform, channels=3)
train_loader = DataLoader(train_data, batch_size=16, shuffle=True, num_workers=0)
```

`BUSBRADataset` varsayılan olarak `image`, `mask`, `label`, `ID` ve `patient_id`
döndürür. Sınıflandırma için maskeyi `load_mask=False` ile kapatın; paired
augmentasyonlar `transform(image=..., mask=...)` biçimini kullanır.

Ortak metrikler `busbra.metrics` içindedir. Her deney için `create_run(...)`
`outputs/` altında config, seed ve Git bilgisini kaydeder; eğitim/değerlendirme
sonunda `save_run_results(...)` ile `metrics.json` ve `predictions.csv` yazılır.
Fold sonuçlarını toplamak için:

```powershell
python scripts/aggregate_results.py
```

Bu komut her deneyin fold metrikleri için ortalama, örnek standart sapma ve
geçerli fold sayısını `reports/tables/aggregated_metrics.csv` dosyasına yazar.

İşlenmiş verilerin ortak biçimleri `busbra.data.artifacts` üzerinden yazılır:
ikili tahmin maskeleri `pred_masks/<deney>/fold_N/*.png`, özellik tabloları
`features/*.parquet`, görüntü başına tahminler `predictions/<deney>/fold_N.csv`
altında tutulur. Var olan çıktılar varsayılan olarak ezilmez.

Klasik sınıflandırma için ilk fold baseline'ı:

```powershell
python scripts/run_classical.py --model logistic_regression --fold 1
```

Komut, `configs/classical.yaml` ayarlarını kullanır; özellik önbelleği yoksa
uzman maskelerinden EDA özelliklerini `data/processed/lesion_stats.parquet`
dosyasına çıkarır. İç CV hasta grupludur, eşik validation kümesinde seçilir ve
test fold'u yalnızca son değerlendirmede kullanılır. Her çalışmanın metrikleri
ve tahminleri `outputs/` altına kaydedilir.

Özellik seçimi matrisinden önce tek hücreyle doğrula:

```powershell
python scripts/run_selection_matrix.py --method anova --k 5 --model logistic_regression --fold 1
```

Seçim algoritmaları ve boyutlar `configs/feature_selection.yaml` içinde
tanımlıdır. Filtreleri kaldırmak yapılandırılmış tam matrisi çalıştırır; tamamlanan
R2 koşularını karşılaştırmak ve foldlar arası seçim kararlılığını raporlamak için:

```powershell
python scripts/summarize_feature_selection.py
```

## Atıf

W. Gómez-Flores, M. J. Gregorio-Calas, W. C. de Albuquerque Pereira, "BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems," *Medical Physics*, 2024.

> Bu proje araştırma/eğitim amaçlıdır; klinik tanı aracı değildir.
