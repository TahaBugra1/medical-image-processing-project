# PLAN — BUS-BRA Lezyon Segmentasyonu ve Benign/Malign Sınıflandırması

> Durum işaretleri: `[ ]` yapılacak · `[~]` devam ediyor · `[x]` bitti
> Kurallar ve ortam için bkz. [CLAUDE.md](CLAUDE.md).

---

## 0. Özet

| | |
|---|---|
| **Problem** | Meme ultrason (US) görüntülerinde lezyonu bulmak (segmentasyon) ve benign/malign ayırmak (sınıflandırma). |
| **Veri** | BUS-BRA (Brezilya, INCa). Histopatoloji ile doğrulanmış etiketler, uzman çizimi maskeler, resmi k-fold bölmeleri. |
| **Ana yaklaşım** | (1) U-Net ailesi ile segmentasyon, (2) CNN ile sınıflandırma, (3) **ortak encoder'lı çok görevli (multi-task) model** — projenin özgün katkısı. |
| **Kıyas** | Klasik görüntü işleme hattı (filtreleme + eşikleme/aktif kontur + el yapımı öznitelik + SVM/RF). Ders "görüntü işleme" olduğu için bu kısım önemli. |
| **Değerlendirme** | Hasta düzeyinde 5-fold CV; Dice/IoU/HD95 ve AUC/Sensitivity/Specificity; mean ± std + %95 GA; istatistiksel test. |
| **Çıktılar** | Kod (repo), sonuç tabloları + figürler, IEEE formatında rapor, sunum, Gradio demo. |

### Araştırma soruları
1. Ön-eğitimli encoder'lı U-Net türevleri BUS-BRA'da hangi Dice'a ulaşıyor; klasik yöntemlere göre kazanç ne?
2. Segmentasyonu ve sınıflandırmayı **birlikte** öğrenmek (multi-task) sınıflandırmayı iyileştiriyor mu?
3. Sınıflandırmaya lezyon bölgesini (ROI / maske) vermek, tüm görüntüyü vermekten daha mı iyi?
4. Ön işleme (speckle azaltma, CLAHE) derin modellere katkı sağlıyor mu?
5. Model farklı cihazlarda ve BI-RADS kategorilerinde (özellikle BI-RADS 4) nasıl davranıyor?

---

## 1. Veri seti: BUS-BRA

> ⚠️ Zenodo bu ortamdan erişilemedi; aşağıdaki bilgiler yayınlanmış makaleye dayanır. **Faz 1'de indirilen dosyalarla doğrulanmalı** ve bu bölüm güncellenmeli.

- **1875 görüntü, 1064 hasta** (kadın). Görüntü düzeyinde ~1268 benign / ~607 malign (≈ 2:1).
- Etiketler **biyopsi/histopatoloji** ile doğrulanmış; ayrıca histolojik alt tip bilgisi var.
- **BI-RADS** kategorileri (2, 3, 4, 5) mevcut.
- Uzman radyolog tarafından çizilmiş **ikili lezyon maskeleri** (görüntü başına tek lezyon).
- **4 farklı US cihazı** ile toplanmış → cihaz kaynaklı alan kayması (domain shift) incelenebilir.
- Hastaların çoğunun 1, bir kısmının 2+ görüntüsü var (farklı düzlem/kesit) → **hasta düzeyinde bölme şart.**
- Resmi **5-fold ve 10-fold** çapraz doğrulama bölmeleri (hasta düzeyinde, sınıf oranı korunmuş) veriyle birlikte gelir.
- Beklenen dosyalar (doğrulanacak): `Images/bus_XXXX-[l|r|s].png`, `Masks/mask_XXXX-[l|r|s].png`, `bus_data.csv` (ID, Histology, Pathology, BIRADS, Device, Height, Width, Side, BBOX vb.), `5-fold-cv.csv`, `10-fold-cv.csv`.
- Görüntüler gri seviye, değişken boyutlu; annotasyon işaretlerinden arındırılmış ve lezyon çevresinde kırpılmış olarak dağıtılıyor (doğrulanacak).
- Lisans: **CC BY 4.0** → raporda mutlaka atıf:
  > W. Gómez-Flores, M. J. Gregorio-Calas, W. C. de Albuquerque Pereira, "BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems," *Medical Physics*, 2024.

---

## 2. Deney protokolü (her şeyden önce sabitlenecek)

### 2.1 Bölmeler
- **Ana protokol:** Resmi **5-fold CV**. Her turda 1 fold test, kalan 4 foldun içinden **hasta düzeyinde, sınıfa göre tabakalı %15** validation ayrılır (sabit seed). Validation: erken durdurma, model seçimi, eşik seçimi.
- Nihai sonuç = 5 test foldunun her birindeki metriklerin **mean ± std**'si + 5 foldun birleştirilmiş tahminleri üzerinden **bootstrap %95 GA** (1000 tekrar, hasta düzeyinde yeniden örnekleme).
- Hızlı geliştirme döngüsünde yalnızca fold 0 kullanılır; nihai tablolara giren her model 5 foldun tamamında koşulur.
- `tests/test_splits.py`: hiçbir hasta ID'sinin iki bölmede bulunmadığını ve tüm görüntülerin tam bir kez test edildiğini doğrular.

### 2.2 Metrikler
**Segmentasyon** (orijinal çözünürlüğe geri ölçeklenmiş maske üzerinde, görüntü başına hesaplanıp ortalaması alınır):
- Dice (DSC) — ana metrik
- IoU (Jaccard)
- HD95 (piksel; mümkünse mm değil, çünkü piksel aralığı bilinmiyorsa piksel)
- Piksel düzeyinde Precision / Recall
- Başarısızlık oranı: Dice < 0.5 olan görüntü yüzdesi (ortalamanın gizlediği hataları gösterir)

**Sınıflandırma** (pozitif sınıf = malign):
- **AUC-ROC** — ana metrik (eşikten bağımsız)
- Sensitivity, Specificity, Balanced Accuracy, F1, (PR-AUC)
- Eşik: validation'da **Youden J** ile seçilir; ek olarak klinik açıdan "Sensitivity ≥ 0.95'te Specificity" raporlanır (kanseri kaçırmak pahalı).
- Kalibrasyon: reliability diagram + Brier skoru (bonus).

### 2.3 İstatistik
- Model karşılaştırmaları: fold başına / görüntü başına skorlar üzerinde **Wilcoxon signed-rank**; AUC karşılaştırması için **DeLong testi**.
- Birden fazla karşılaştırmada Holm düzeltmesi.

### 2.4 Tekrar üretilebilirlik
- Her run: `outputs/<tarih>_<deney>_f<fold>/` → `config.yaml`, `metrics.json`, `predictions.csv`, `best.pt`, log (TensorBoard veya CSV), git hash, seed.
- Seed sabitlenir (Python/NumPy/PyTorch); `cudnn.benchmark` açık kalabilir (küçük nondeterminism kabul edilir, raporda belirtilir).

---

## 3. Yöntemler

### 3.1 Ön işleme
- Gri seviye okuma, [0,1] normalizasyon, veri seti ortalaması/std ile standartlaştırma.
- **Oran koruyan** resize: uzun kenarı 256'ya getir + kısa kenarı pad'le (letterbox). Ana çözünürlük **256×256**; en iyi modelle **384×384** ablasyonu.
- Ön-eğitimli encoder için tek kanal → 3 kanal kopyalama.
- **Ablasyon (görüntü işleme katkısı):**
  - Ham görüntü
  - CLAHE (kontrast iyileştirme)
  - Speckle azaltma: anisotropic diffusion (SRAD / Perona-Malik) veya bilateral / NLM filtre
  - 3 kanallı girdi: [ham, CLAHE, filtrelenmiş] birleşimi

### 3.2 Augmentasyon (albumentations)
- Yatay flip, küçük döndürme (±15°), ölçek/kaydırma (ShiftScaleRotate), parlaklık/kontrast, gamma, Gaussian/speckle (multiplicative) gürültü, hafif elastik deformasyon, blur.
- **Yok:** dikey flip (posterior akustik gölge yönü tanısal), aşırı renk/kontrast bozulması.
- Maske ile aynı geometrik dönüşüm; maske interpolasyonu nearest.

### 3.3 Klasik görüntü işleme hattı (baseline)
Dersin odağı nedeniyle tam bir klasik hat kurulacak:
- **Segmentasyon:** speckle filtre → Otsu / adaptif eşik + morfolojik işlemler + en büyük/merkeze en yakın bileşen; alternatif: **watershed** ve **aktif kontur (Chan-Vese / morphological snakes)**. Opsiyonel: lezyonun kabaca konumunu veren başlangıç (görüntü merkezi) ile region growing.
- **Sınıflandırma öznitelikleri** (maskeden + ROI'den):
  - Şekil: alan, çevre, dairesellik, düzgünsüzlük (solidity, convexity), eksen oranı (en/boy — "taller-than-wide" klinik bulgu), kenar pürüzlülüğü.
  - Doku: GLCM (kontrast, homojenlik, enerji, korelasyon), LBP histogramı, first-order istatistikler.
  - Posterior akustik: lezyon altı bölge / yan bölgeler yoğunluk oranı.
- Sınıflandırıcı: SVM (RBF), Random Forest, (XGBoost/LightGBM). Hiperparametreler iç CV ile.
- Bu öznitelikler hem **uzman maskesi** hem **tahmin maskesi** ile hesaplanır → segmentasyon hatasının sınıflandırmaya etkisi ölçülür.

### 3.4 Derin segmentasyon
`segmentation_models_pytorch` (smp) ile:
| ID | Model | Encoder |
|---|---|---|
| S0 | U-Net (sıfırdan, vanilla) | — |
| S1 | U-Net | ResNet34 (ImageNet) |
| S2 | U-Net++ | ResNet34 / EfficientNet-B3 |
| S3 | DeepLabV3+ | ResNet50 |
| S4 | Attention U-Net (veya smp `scse` dikkatli U-Net) | ResNet34 |
| S5 (opsiyonel) | Transformer tabanlı (SegFormer-B0/B2 veya TransUNet) | MiT |

- Kayıp: **Dice + BCE** (ana); ablasyon: Focal Tversky (küçük lezyonlar için).
- Optimizer: AdamW, lr 1e-4 (encoder) / 1e-3 (decoder), cosine schedule + warmup, 100 epoch, early stopping (val Dice, patience 15), AMP.
- Çıkarım: sigmoid eşik 0.5 (val'de ayarlanabilir), **en büyük bağlantılı bileşeni tut** + delik doldurma post-processing (ablasyon), opsiyonel TTA (yatay flip).

### 3.5 Derin sınıflandırma
| ID | Girdi | Model |
|---|---|---|
| C1 | Tüm görüntü | ResNet50, EfficientNet-B0/B3, ConvNeXt-Tiny (timm, ImageNet) |
| C2 | **ROI kesiti** (uzman maskesinin bounding box'ı + %20 kenar boşluğu) | en iyi C1 mimarisi |
| C3 | **ROI kesiti, tahmin maskesinden** (gerçekçi senaryo — S'nin çıktısı) | aynı |
| C4 | Görüntü + maske 4. kanal / maske ile dikkat | aynı |

- Kayıp: ağırlıklı BCE (pos_weight ≈ 2) veya Focal; ablasyon: WeightedRandomSampler.
- Hasta düzeyinde birleştirme (bir hastanın birden çok görüntüsü varsa olasılık ortalaması) — ek tablo.
- **Önemli:** C2 test sırasında uzman maskesi kullanır → "üst sınır" (oracle). Klinik açıdan geçerli sonuç C3'tür; raporda bu ayrım net yapılmalı.

### 3.6 Çok görevli model (ana katkı)
- **M1:** Ortak encoder (ResNet34/EfficientNet) → (a) U-Net decoder: maske, (b) encoder'ın en derin özniteliği üzerinde GAP + MLP: benign/malign.
- **M2:** Sınıflandırma başlığı, decoder'ın tahmin ettiği maske ile **mask-guided pooling** yapar (öznitelikler lezyon bölgesine odaklanır).
- Kayıp: `L = L_seg + λ · L_cls`; λ ∈ {0.1, 0.5, 1.0} validation ile; alternatif: belirsizlik tabanlı ağırlıklandırma (Kendall et al., 2018).
- Karşılaştırma: M1/M2 ↔ en iyi tek görevli S ve C modelleri. Hipotez: segmentasyon sinyali sınıflandırmayı düzenler (regularize) ve özellikle küçük veri rejiminde yardımcı olur.

### 3.7 Açıklanabilirlik ve hata analizi
- **Grad-CAM / Grad-CAM++** (sınıflandırıcı): dikkat lezyon üzerinde mi? Isı haritası ile uzman maskesi örtüşmesi (pointing game / IoU) nicel olarak ölçülür.
- En kötü 20 segmentasyon ve en emin yanlış 20 sınıflandırma görsel olarak incelenir; ortak örüntüler (küçük lezyon, belirsiz sınır, gölgelenme, kistler) kategorize edilir.
- Alt grup analizi: **cihaza göre**, **BI-RADS'a göre** (özellikle BI-RADS 4 = en belirsiz grup), lezyon boyutuna göre (küçük/orta/büyük), histolojik alt tipe göre.
- Bonus: **leave-one-device-out** genelleme deneyi (alan kayması).

### 3.8 Demo
- `app/` altında **Gradio**: görüntü yükle → maske overlay + malign olasılığı + Grad-CAM. Sunumda canlı gösterim. Uyarı metni: "Araştırma amaçlıdır, klinik tanı aracı değildir."

---

## 4. Teknik altyapı

- **Kütüphaneler:** PyTorch, torchvision, segmentation-models-pytorch, timm, albumentations, opencv-python, scikit-image, scikit-learn, pandas, numpy, matplotlib/seaborn, medpy veya monai (HD95), pytorch-grad-cam, gradio, pyyaml, tqdm, tensorboard, pytest.
- **Donanım bütçesi (RTX 4060, 8 GB):** 256² U-Net-ResNet34 batch 16 + AMP ≈ 3–4 GB; bir fold ~100 epoch ≈ 15–30 dk tahmini → bir modelin 5 foldu ≈ 1.5–2.5 saat. Toplam deney matrisi ~25–40 GPU saati → gece koşuları planlanmalı.
- Veri yükleme darboğazını önlemek için ön işlenmiş görüntüler `data/processed/` altında önbelleklenir (ör. 256² npy / png).
- Deneyler config tabanlı ve tek komutla çalışır: `python -m busbra.train --config configs/<x>.yaml --fold all`.
- Sonuç toplama: `scripts/aggregate_results.py` → `reports/tables/*.csv` ve LaTeX/Markdown tablo.

---

## 5. İş planı (fazlar)

> Süre tahminleri 2–4 kişilik ekip ve haftada ~10 saat/kişi varsayımıyla. Teslim tarihine göre sıkıştırılmalı (bkz. §8).

### Faz 0 — Kurulum (0.5 hafta)
- [x] CLAUDE.md, PLAN.md, README.md, requirements.txt, .gitignore, dizin yapısı
- [x] `git init`
- [ ] GitHub (private) remote, ekip üyeleri eklenir; ilk commit
- [x] `scripts/download_data.py` (Zenodo API, resume, MD5 doğrulama, açma)
- [ ] `.venv` + CUDA'lı PyTorch kurulumu; `torch.cuda.is_available()` doğrulanır
- [ ] `pyproject.toml` ile `src/busbra` paketi düzenlenebilir kurulur

### Faz 1 — Veri edinme ve EDA (1 hafta)
- [ ] BUS-BRA'yı indir → `python scripts/download_data.py` → `data/raw/BUSBRA/` (ham, dokunulmaz)
- [ ] §1'deki bilgileri gerçek dosyalarla doğrula ve PLAN.md'yi güncelle (CSV sütunları, dosya adları, fold dosyaları)
- [ ] `scripts/check_data.py`: her görüntünün maskesi var mı, boyutlar eşit mi, maske ikili mi, tek bileşen mi, CSV ↔ dosya tutarlılığı
- [ ] `notebooks/01_eda.ipynb`: sınıf dağılımı, hasta başına görüntü sayısı, cihaz/BI-RADS/histoloji dağılımı, görüntü boyut histogramı, lezyon alanı/oranı dağılımı (benign vs malign), örnek görüntü+maske ızgarası, yoğunluk histogramları
- [ ] Hasta ID'sinin dosya adından nasıl çıkarıldığını belirle; resmi foldların hasta düzeyinde olduğunu doğrula
- **Çıktı:** EDA figürleri (`reports/figures/eda_*`), veri bölümü taslağı

### Faz 2 — Veri hattı ve değerlendirme altyapısı (1 hafta)
- [ ] `src/busbra/data/`: Dataset (görüntü, maske, etiket, meta), split yükleyici (fold + iç validation), letterbox transform, albumentations pipeline'ı
- [ ] `src/busbra/metrics.py`: Dice, IoU, HD95, cls metrikleri, Youden eşiği, bootstrap GA
- [ ] `tests/`: metrik birim testleri (bilinen girdilerle), split sızıntı testi, dataset şekil/tip testi
- [ ] `train.py` iskeleti: config okuma, seed, AMP, early stopping, checkpoint, logging; `evaluate.py`: tahminleri orijinal boyuta geri çevirip metrik
- [ ] Augmentasyon görselleştirme (sanity check)
- **Kabul:** S1 modeli fold 0'da çalışıyor, overfit-one-batch testi geçiyor

### Faz 3 — Baseline'lar (1–1.5 hafta)
- [ ] Klasik segmentasyon (§3.3) → 5 fold test sonuçları
- [ ] Klasik öznitelik + SVM/RF sınıflandırma (uzman maskesi ve klasik maske ile)
- [ ] S1 (U-Net-ResNet34) 5 fold; C1 (ResNet50, tüm görüntü) 5 fold
- **Kabul:** İlk sonuç tablosu. Literatür referans aralığı (yaklaşık): Dice ~0.85–0.90, AUC ~0.85–0.93. Çok altındaysak hata ayıklanır; çok üstündeyse **sızıntı** aranır.

### Faz 4 — Ana deneyler (2 hafta)
- [ ] Segmentasyon mimari karşılaştırması S0–S4 (S5 opsiyonel)
- [ ] Kayıp ablasyonu (Dice+BCE vs Focal Tversky), post-processing ve TTA ablasyonu
- [ ] Sınıflandırma C1 mimari karşılaştırması, C2/C3/C4 ROI deneyleri
- [ ] Multi-task M1, M2 + λ taraması
- [ ] Ön işleme ablasyonu (ham / CLAHE / speckle filtre / 3 kanal) en iyi S ve C modelinde
- [ ] Çözünürlük ablasyonu (256 vs 384)

### Faz 5 — Analiz (1 hafta)
- [ ] Sonuç toplama scripti, ana tablolar (mean ± std, %95 GA), istatistik testleri
- [ ] ROC eğrileri, kutu grafikleri (fold/görüntü başına Dice), en iyi/en kötü örnek ızgaraları
- [ ] Grad-CAM figürleri + nicel örtüşme
- [ ] Alt grup analizi (cihaz, BI-RADS, boyut, histoloji); opsiyonel leave-one-device-out
- [ ] Hata kategorizasyonu

### Faz 6 — Rapor, sunum, demo (1–1.5 hafta)
- [ ] Gradio demo (`app/app.py`)
- [ ] Rapor (IEEE 2 sütun, LaTeX/Overleaf): Özet, Giriş, İlgili Çalışmalar, Veri, Yöntem, Deneyler, Sonuçlar, Tartışma (kısıtlar dahil), Sonuç, Kaynaklar
- [ ] Sunum (~15 dk) + demo videosu (canlı demo bozulursa yedek)
- [ ] README'de tüm sonuçların tek komutla nasıl üretildiği

**Toplam:** ~8–9 hafta. Sıkışık takvimde **MVP** (§6) önceliklidir.

---

## 6. Önceliklendirme

**MVP (mutlaka):** Faz 1–3 + S1/S2/S3 + C1/C3 + M1 + temel ablasyon + Grad-CAM + rapor/sunum.
**İyi olur:** Ön işleme ablasyonu, M2, alt grup analizi, Gradio demo, istatistik testleri.
**Bonus:** Transformer modeli (S5), leave-one-device-out, kalibrasyon, 10-fold sonuçlar, hasta düzeyi birleştirme.

---

## 7. Riskler ve önlemler

| Risk | Etki | Önlem |
|---|---|---|
| Hasta düzeyi sızıntı | Şişirilmiş, geçersiz sonuçlar | Resmi foldlar + otomatik test; şüpheli yüksek skorlarda kontrol |
| Test setinde ayar yapmak | Geçersiz sonuçlar | Eşik/model seçimi sadece val'de; test değerlendirmesi ayrı script |
| Sınıf dengesizliği | Yanıltıcı accuracy | AUC/Sens/Spec/BalAcc; ağırlıklı kayıp |
| Küçük veri → overfit | Yüksek varyans | Ön-eğitimli encoder, augmentasyon, early stopping, 5-fold raporlama |
| GPU 8 GB / süre | Deney matrisi bitmez | 256², AMP, önce fold 0'da eleme, sadece adayları 5 fold koş, gece koşuları |
| C2 (oracle ROI) sonucunu gerçekçi sanmak | Yanlış iddia | Raporda C2 = üst sınır, C3 = gerçekçi senaryo |
| Zenodo indirme sorunu | Faz 1 gecikir | Erken indir, ekip içi paylaşımlı yedek (Drive) |
| OneDrive senkronizasyonu | Yavaşlık, dosya kilidi | `data/` ve `outputs/` OneDrive dışında, yol config'te |
| Windows DataLoader sorunları | Eğitim çöker | `__main__` koruması, gerekirse `num_workers=0`, önbelleklenmiş veri |
| Ekip içi çakışma | Kayıp iş | Git branch'leri, faz başına sahiplik (§9) |

---

## 8. Açık sorular (ekip/hoca ile netleştirilecek)

- [ ] Teslim tarihleri (ara rapor / final / sunum)? → §5 takvimi buna göre sıkıştırılacak
- [ ] Ekip kaç kişi, kim hangi fazın sahibi?
- [ ] Rapor dili (TR/EN) ve formatı (IEEE? sayfa limiti?)
- [ ] Hoca klasik yöntem kısmını zorunlu mu görüyor yoksa yalnızca derin öğrenme yeterli mi?
- [ ] Kod teslimi isteniyor mu (GitHub linki)? Demo şart mı?
- [ ] Kaynak: GPU sadece bu dizüstü mü, Colab/Kaggle yedek olarak kullanılabilir mi?

---

## 9. Önerilen görev dağılımı (ekip boyutuna göre uyarlanır)

| Rol | Sorumluluk |
|---|---|
| Veri & altyapı | Faz 1–2, metrikler, testler, sonuç toplama |
| Segmentasyon | Klasik + derin segmentasyon deneyleri, post-processing |
| Sınıflandırma | Klasik öznitelikler + CNN + ROI deneyleri, Grad-CAM |
| Multi-task & rapor | M1/M2, analiz figürleri, rapor/sunum koordinasyonu |

---

## 10. Karar günlüğü

| Tarih | Karar | Gerekçe |
|---|---|---|
| 2026-12-06 | Ana protokol: resmi 5-fold CV, iç %15 hasta düzeyi validation | Literatürle karşılaştırılabilirlik + sızıntısız model seçimi |
| 2026-12-06 | Ana çözünürlük 256×256, AMP | 8 GB VRAM ve deney sayısı bütçesi |
| 2026-12-06 | BI-RADS girdi olarak kullanılmaz | Etikete yakın bilgi → sızıntı |
| 2026-12-06 | Dikey flip yok | Posterior akustik özelliklerin yönü tanısal |
