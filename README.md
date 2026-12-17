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

R1 ve R2 deney adları öznitelik setini içerir. Örneğin EDA tablosu
`classical_eda_svm`, `handcrafted_expert.parquet` ise
`classical_expert_svm` adını üretir. Her koşunun `config.yaml` dosyası
kullanılan Parquet yolunu ve dosyanın SHA-256 değerini kaydeder.

Özellik seçimi matrisinden önce tek hücreyle doğrula:

```powershell
python scripts/run_selection_matrix.py --method anova --k 5 --model logistic_regression --fold 1
```

Seçim algoritmaları ve boyutlar `configs/feature_selection.yaml` içinde
tanımlıdır. `k=all` için model başına bir seçimsiz koşu ve yalnızca sıfırdan
farklı katsayıları kullanan bir LASSO koşusu yapılır. Matris komutu tekrar
çalıştırıldığında aynı öznitelik hash’i ve ayarlarla tamamlanmış fold’ları atlar.

Beş fold tamamlandığında aşağıdaki komut karşılaştırma, seçim kararlılığı ve
validation AUC sıralaması tablolarını üretir. Yalnızca sıralamayı güncellemek
için `--validation-only` ekleyin.

```powershell
python scripts/summarize_feature_selection.py
```

### Uzman maskeleriyle R1 ve R2

Aşağıdaki komut, orijinal çözünürlükteki görüntülerden ve uzman maskelerinden
`data/processed/features/handcrafted_expert.parquet` tablosunu (1875 satır, 144
öznitelik) üretir. Her satır bir görüntünün `ID` değerini ve sayısal
özelliklerini içerir. Ayarlar `configs/handcrafted.yaml` dosyasındadır. Tablonun
yanına ayarları, git commit'ini ve kütüphane sürümlerini içeren
`handcrafted_expert.json` yazılır; var olan tablo ezilmez.

```powershell
python scripts/extract_handcrafted.py
```

Her sütunun adı, grubu ve formülü
[handcrafted_feature_dictionary.csv](reports/tables/handcrafted_feature_dictionary.csv)
dosyasındadır. Bu dosya yalnızca varsayılan uzman tablosu (`data/processed`,
`handcrafted_expert`) üretilirken güncellenir. Diğer bütün çalıştırmalar (tahmin
maskeli tablo, başka `--output-root` veya `--name`) sözlüğü kendi tablolarının
yanına `<ad>_dictionary.csv` olarak yazar.

| Grup | Hesaplama |
|---|---|
| Şekil | Alan, çevre, doluluk (solidity), dairesellik, derinlik/genişlik oranı, dışmerkezlik, kenar düzensizliği (çevre / dışbükey çevre), kaplama oranı (extent) ve yön (büyük eksenin dikeyle açısı; 0 = dikine, 90 = yatay). Konturdan 128 eşit aralıklı noktayla radyal uzunluk istatistikleri, kenar pürüzlülüğü ve Fourier tanımlayıcıları (2–11; ölçek, döndürme ve başlangıç noktasından bağımsız). |
| Yoğunluk | Maske içindeki pikseller [0, 1] aralığına çevrilir. Ortalama, standart sapma, çarpıklık, aşırı basıklık, Shannon entropisi ve beş yüzdelik hesaplanır. |
| Doku | GLCM 16 gri seviye, 1 ve 2 piksel mesafe ve dört yönde ayrı ayrı hesaplanır (ortalaması alınmaz). Yalnızca iki ucu da maskede olan piksel çiftleri sayılır. Açılar Haralick (1973) tanımındadır: 45° görüntüde sağ-yukarı köşegen, köşegende `d` mesafesi `d` satır ve `d` sütundur. skimage `graycomatrix` 45° ile 135°'yi ters adlandırır ve 2 piksellik köşegeni 1 piksele yuvarlar; değerler yalnızca 0° ve 90°'de aynıdır. Uniform LBP histogramları `(P=8, R=1)` ve `(P=16, R=2)` için alanla normalize edilir. |
| Lezyon çevresi | Genişliği eşdeğer yarıçapın %20'si olan maske dışı bantta yoğunluk istatistikleri, lezyonla kontrast ve 4 yönlü GLCM. |
| Akustik ve kenar | Arka bölge ortalaması aynı derinlikteki yan bölgelerin ortalamasına bölünür. Ayrıca 5 piksellik maske dışı halka ile lezyon arasındaki yoğunluk farkı ve maske sınırındaki ortalama Sobel gradyanı ölçülür. |

Tabloyu aşağıdaki gibi açıkça verip deney çıktılarını yeni bir dizine yazın.
R2 komutunda yöntem, özellik sayısı, model ve fold filtreleri isteğe bağlıdır.

```powershell
$features = 'data/processed/features/handcrafted_expert.parquet'
python scripts/run_classical.py --features $features --model logistic_regression --fold 1 --output-root outputs/expert_example/r1
python scripts/run_selection_matrix.py --features $features --method anova --k 5 --model logistic_regression --fold 1 --output-root outputs/expert_example/r2
```

### Tahmin maskeleriyle el yapımı tablo

Tam otomatik senaryo için aynı öznitelikler DeepLabV3+ tahmin maskelerinden de
çıkarılır. Her görüntünün maskesi kendi test foldunun modelinden
(`data/processed/pred_masks/seg_deeplabv3plus_r34/fold_<k>/`) okunur. Tablo
`handcrafted_pred_seg_deeplabv3plus_r34.parquet` adını alır; `.json` kaydında
`mask_source: pred:seg_deeplabv3plus_r34` yazar.

```powershell
python scripts/extract_handcrafted.py --mask-source pred:seg_deeplabv3plus_r34
```

## Atıf

W. Gómez-Flores, M. J. Gregorio-Calas, W. C. de Albuquerque Pereira, "BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems," *Medical Physics*, 2024.

> Bu proje araştırma/eğitim amaçlıdır; klinik tanı aracı değildir.
