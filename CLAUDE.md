# CLAUDE.md

Bu dosya, bu repoda çalışan Claude Code (ve ekip üyeleri) için proje kurallarını içerir.

## Proje

**Meme Ultrason Görüntülerinde Derin Öğrenme Tabanlı Lezyon Segmentasyonu ve Benign/Malign Sınıflandırılması — BUS-BRA**

Medikal Görüntü İşleme dersi dönem projesi. İki görev:
1. **Segmentasyon:** Ultrason görüntüsündeki lezyonun piksel düzeyinde maskesi.
2. **Sınıflandırma:** Lezyonun benign / malign olarak ayrılması (histopatoloji ile doğrulanmış etiket).

Veri seti: BUS-BRA — https://zenodo.org/records/8231412 (CC BY 4.0; atıf: Gómez-Flores et al., *Medical Physics*, 2024).
Ayrıntılı yol haritası, deney listesi ve kabul kriterleri: **[PLAN.md](PLAN.md)**. İşe başlamadan önce ilgili fazı oku.

## Ortam

- Windows 11, GPU: **RTX 4060 Laptop, 8 GB VRAM** → AMP (mixed precision) açık, 256×256 girişte batch 16 civarı.
- Python 3.13 sistemde var; proje sanal ortamı `.venv` içinde.
- Kurulum:
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
  pip install -r requirements.txt
  pip install -e .
  ```
- Komutlar (kod yazıldıkça güncellenecek):
  ```powershell
  python scripts/check_data.py --root data/raw/BUSBRA          # veri bütünlüğü kontrolü
  python -m busbra.train --config configs/seg_unet.yaml --fold 0
  python -m busbra.evaluate --run outputs/<run_id>
  pytest -q
  ```

## Dizin yapısı

```
configs/        YAML deney konfigürasyonları (her deney = bir config)
data/raw/       Orijinal BUS-BRA (git'e girmez, ASLA değiştirilmez)
data/processed/ Ön işlenmiş/önbellek veriler (git'e girmez)
notebooks/      EDA ve görselleştirme (mantık burada değil, src'de olur)
scripts/        Tek seferlik araçlar (indirme, kontrol, figür üretimi)
src/busbra/     Paket kodu: data/, models/, losses.py, metrics.py, train.py, evaluate.py, classical/
tests/          pytest testleri (metrikler, split sızıntısı, dataset)
outputs/        Run çıktıları: checkpoint, log, tahmin (git'e girmez)
reports/        Rapor, sunum, figürler, sonuç tabloları
app/            Gradio demo
```

## Değişmez kurallar (bilimsel geçerlilik)

1. **Hasta düzeyinde bölme.** Bir hastanın birden fazla görüntüsü var. Train/val/test bölmeleri her zaman *hasta ID* üzerinden yapılır; veri setinin resmi k-fold bölmeleri kullanılır. Aynı hasta iki farklı bölmede olamaz — `tests/test_splits.py` bunu doğrular.
2. **Test verisine dokunma.** Hiperparametre, eşik (threshold), erken durdurma ve model seçimi yalnızca validation üzerinden yapılır. Test foldu yalnızca nihai değerlendirmede bir kez kullanılır.
3. **BI-RADS girdi olarak kullanılmaz.** BI-RADS radyoloğun kararıdır, etikete çok yakındır → sızıntı. Sadece alt grup analizi için kullanılır.
4. **Raporlanan her sayı `mean ± std` (5 fold)** ve mümkünse %95 güven aralığı ile verilir. Tek bir şanslı run raporlanmaz.
5. **Dikey flip augmentasyonu yok.** Arka akustik gölgelenme/güçlenme (posterior features) tanısal bilgidir ve yönü anlamlıdır.
6. **Ham veri değiştirilmez.** Her dönüşüm kodla, tekrar üretilebilir şekilde yapılır.
7. **Tekrar üretilebilirlik:** Her run seed, config, git commit hash ve ortam bilgisini `outputs/<run_id>/` altına kaydeder.

## Kod konvansiyonları

- Kod, değişken ve fonksiyon adları **İngilizce**; dokümanlar, rapor ve commit açıklamaları **Türkçe** olabilir.
- Hiperparametreler kodda sabit yazılmaz → `configs/*.yaml`.
- Görüntüler tek kanallı (grayscale) okunur; ImageNet ön-eğitimli encoder için 3 kanala kopyalanır.
- Maskeler ikili (0/1) `uint8`; interpolasyonda maskeler için **nearest** kullanılır.
- Metrikler `src/busbra/metrics.py` içinde tek yerde tanımlanır ve test edilir.
- Notebook'lar keşif içindir; tekrar kullanılan her mantık `src/` altına taşınır.

## Dikkat edilecek tuzaklar

- Sınıf dengesizliği (~2:1 benign:malign) → accuracy tek başına anlamsız; AUC, sensitivity, specificity, balanced accuracy, F1 raporlanır.
- Görüntü boyutları farklı → oran koruyarak pad + resize; tahmin maskesi orijinal boyuta geri döndürülerek metrik hesaplanır.
- Windows'ta DataLoader `num_workers>0` için `if __name__ == "__main__":` koruması gerekir.
- OneDrive klasöründeyiz: büyük `data/` ve `outputs/` klasörleri senkronizasyonu yavaşlatabilir → gerekirse OneDrive dışında tutulup config'te yol verilir.
