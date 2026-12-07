# T1 — Faz 2 eksikleri (kısa tasarım)

Branch: `taha/faz2-eksikler` · Sahip: Taha · Tarih: 2026-12-08

## Amaç

Rua'nın Faz 2 altyapısındaki (`23cc51c`) 4 eksiği kapatmak, böylece T3 (segmentasyon eğitimi) eksiksiz bir temelle başlasın. Ek olarak, PR'lar için `CODEOWNERS` ve otomatik test workflow'u eklemek.

**Kapsam dışı:** eğitim döngüsü, model kodu (T3); ön işlem filtreleri (Semih, S1). Rua'nın mevcut API adları (`classification_metrics`, `segmentation_metrics`, `make_fold_split`, `BUSBRADataset`) değişmez — sadece eklenir/düzeltilir.

## Yapılacaklar

### 1. Ortama bağlı test (`tests/test_experiment.py`)
`assert run["git_dirty"] is True` → yalnızca `isinstance(run["git_dirty"], bool)` kontrol edilir. Temiz ve kirli çalışma ağacında da geçer.

### 2. HD95'te boş tahmin (`busbra/metrics.py`)
Şu an tek bir görüntüde tahmin ya da maske boşsa bütün batch'in `hd95` değeri NaN oluyor.
- **Karar (Claude'un önerisi, Taha'nın onayına):** (a) HD95 ortalaması tanımlı görüntüler üzerinden alınır (`nanmean`); tanımsız görüntü sayısı ayrı anahtar olarak döner: `hd95_undefined` (adet). Hepsi tanımsızsa `hd95 = NaN`.
- Gerekçe: Dice bu görüntülere zaten 0 veriyor (ceza yansıyor); literatürde yaygın; tek uç değerin ortalamayı bozmasını önler.
- Alternatif (b) "en kötü değer = görüntü köşegeni" seçilmedi.

### 3. Youden eşiği (`busbra/metrics.py`)
`youden_threshold(y_true, y_score) -> float`: ROC eğrisinde `TPR − FPR`'yi en büyükleyen eşik (`sklearn.metrics.roc_curve`). Eşitlikte en küçük eşik değil, ilk maksimum alınır (deterministik). Tek sınıf varsa `ValueError`. Yalnızca **validation** tahminleriyle çağrılır (CLAUDE.md kural 3) — docstring'de yazılır.

### 4. Letterbox + augmentasyon (`busbra/data/transforms.py`, yeni)
- `letterbox(size)`: Albumentations 2.0.8 `LongestMaxSize(size)` + `PadIfNeeded(size, size, position="center", border_mode=BORDER_CONSTANT, fill=0, fill_mask=0)`. Görüntü bilineer, maske **nearest** (maskede 0/1 dışı değer oluşmaz).
- `unletterbox(pred, original_hw, size)`: tahmin maskesini pad'i kırpıp orijinal boyuta (nearest) geri döndürür — metrikler orijinal boyutta hesaplanır (CLAUDE.md).
- `build_transforms(cfg, train: bool)`: train → letterbox + augmentasyon; val/test → yalnızca letterbox.
- Augmentasyon (değerler `configs/*.yaml` → `augment:` bölümünden, varsayılan):
  - `HorizontalFlip(p=0.5)`
  - `Affine(scale=(0.9, 1.1), rotate=(-10, 10), translate_percent=(-0.05, 0.05), p=0.5)`
  - `RandomBrightnessContrast(0.2, 0.2, p=0.5)`
  - `GaussNoise` (hafif, p=0.2)
  - **Dikey flip yok** (CLAUDE.md kural 6) — test ile korunur.
- `configs/seg_unet.yaml`'a `augment:` bölümü eklenir.

### 5. `.github/CODEOWNERS`
`* @TahaBugra1` — "Require review from Code Owners" ile her PR Taha'nın onayını gerektirir.

### 6. `.github/workflows/tests.yml`
PR ve `main` push'unda: Ubuntu, Python 3.12, CPU torch + `requirements.txt` + `pip install -e .`, `pytest -q`. Veri gerektiren testler (veri yok) otomatik atlanır.

## Testler (TDD — önce test)
- HD95: bir görüntü boş tahminli batch → `hd95` sonlu, `hd95_undefined == 1`; hepsi boş → NaN.
- Youden: elle hesaplanabilen küçük örnekte beklenen eşik; tek sınıfta hata.
- Letterbox: farklı en-boy oranlı görüntü → 256×256, maske yalnızca {0,1}, oran korunmuş (pad bölgesi 0); `unletterbox(letterbox(x))` orijinal boyuta döner ve maske korunur.
- Augmentasyon: pipeline'da `VerticalFlip` yok; train/val farkı; çıktı boyutu sabit.
- `git_dirty` testi her iki durumda geçer.

## Kabul kriteri
`pytest -q` tamamı geçer (temiz checkout'ta da); PR'da GitHub Actions yeşil.
