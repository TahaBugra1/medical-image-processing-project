# PLAN — BUS-BRA Lezyon Segmentasyonu ve Benign/Malign Sınıflandırması

> Durum işaretleri: `[ ]` yapılacak · `[~]` devam ediyor · `[x]` bitti
> Kurallar ve ortam için bkz. [CLAUDE.md](CLAUDE.md). Makale kuralları için bkz. [reports/makale/MAKALE_KURALLARI.md](reports/makale/MAKALE_KURALLARI.md).

## ▶ Şu an neredeyiz? (her oturum başında buraya bak)

| | |
|---|---|
| **Bitti** | Faz 0 (kurulum), Faz 1 (veri indirme, veri kontrolü, EDA) |
| **Şimdi** | **Faz 0.5 — literatür taraması**: Claude taraması bitti ✅, Manus sonucu bekleniyor → ikisi birleştirilecek. Paralelde Faz 2'ye geçilebilir. |
| **Sıradaki** | T1 (Faz 2 eksikleri) PR'da ✅ → **T3 segmentasyon** (eğitim döngüsü + U-Net vs DeepLabV3+) |
| **Çalışma modu** | ⏱ **Zaman kısıtlı** → §7.1 protokolü geçerli. Zaman kalırsa §7.2 listesi sırayla yapılır. |

---

## 0. Özet

| | |
|---|---|
| **Problem** | Meme ultrason (US) görüntülerinde lezyonu bulmak (segmentasyon) ve benign/malign ayırmak (sınıflandırma). |
| **Veri** | BUS-BRA. Histopatoloji ile doğrulanmış etiketler, uzman çizimi maskeler, resmi k-fold bölmeleri. |
| **Notlandırma** | Proje = final notunun **%50**'si → **%40 sonlandırma (proje) + %10 makale**. Hoca şu aşamaları **ayrı ayrı** değerlendiriyor: **(1) Veri kümesi ön-işlem, (2) Özellik çıkarımı, (3) Özellik seçimi, (4) Sınıflandırma.** |
| **Ana yaklaşım** | Notlandırılan 4 aşamanın her biri açık, ölçülmüş ve karşılaştırmalı bir modül olarak kurulur. Segmentasyon (U-Net ailesi) lezyon ROI'sini ve şekil özniteliklerini üreten temel adımdır. İki karşılaştırılan yöntem: **(A) Klasik hat** (el yapımı + derin öznitelikler → özellik seçimi → ML sınıflandırıcı) ve **(B) Uçtan uca derin öğrenme** (CNN / çok görevli model). |
| **Değerlendirme** | Hasta düzeyinde 5-fold CV; Accuracy, Precision, Recall (Sensitivity), Specificity, F-score, AUC, confusion matrix, ROC; segmentasyon için Dice/IoU/HD95. mean ± std. |
| **Çıktılar** | Kod (GitHub), sonuç tabloları + figürler, **makale (TR+EN başlık/özet, hocanın şablonu)**, sunum, (opsiyonel) Gradio demo. |

### Araştırma soruları
1. Ön-işlem adımları (speckle azaltma, kontrast iyileştirme, ROI kırpma) sınıflandırma başarısını nasıl etkiliyor?
2. Hangi öznitelik grupları (şekil / doku / derin) benign-malign ayrımında en ayırt edici?
3. Özellik seçimi yöntemleri (filtre / sarmalayıcı / gömülü) öznitelik sayısını azaltırken başarıyı koruyor ya da artırıyor mu?
4. Klasik hat (A) ile uçtan uca derin öğrenme (B) karşılaştırıldığında hangisi daha başarılı ve neden?
5. Segmentasyon kalitesi (uzman maskesi vs tahmin maskesi) sınıflandırmayı ne kadar etkiliyor?

---

## 1. Ekip ve görev dağılımı

**Makale yazarları:** Mesut Aslan (230260173), Murat Tunç (230260186), Rua Melhem (230260602), Semih Arda Pirlioğlu (240260172), Taha Buğra Ak (240260174).

**Roller (2026-12-08'den itibaren):**
- **Kod:** Taha Buğra Ak (koordinasyon, repo sahibi), Semih Arda Pirlioğlu, Rua Melhem — paralel çalışır.
- **Makale:** Mesut Aslan, Murat Tunç — kod yazmaz, branch açmaz; `reports/makale/` üzerinde çalışır.

### 1.1 Git akışı

- Her iş için **kısa ömürlü özellik branch'i**: `<isim>/<iş>` (ör. `semih/onislem-filtreler`). Birkaç günde biter.
- Bitince GitHub'da **Pull Request** → ekipten biri bakar → `main`'e birleştirilir → branch silinir.
- `main`'e doğrudan push yok. Herkes yeni işe başlamadan önce `git pull` ile güncel `main`'i alır.
- Herkes kendi klasöründe çalışır; ortak dosyalara (`data/meta.py`, `metrics.py`, `configs/`) dokunan değişiklik küçük, ayrı bir PR olur.

### 1.2 Branch'ler ve bağımlılıklar

İlke: **Taha kimseyi beklemez.** Semih ve Rua'ya, Taha'nın ana yolunu tıkamayan, en fazla 2'şer bağımsız iş verilir. Taha'nın sırası, ihtiyaç duyduğu dış çıktılar hazır olduktan sonraya denk gelecek şekilde dizilir.

**Semih (2 iş, CPU)**

| # | Branch | Klasör | Ne yapar | Bekler mi? |
|---|---|---|---|---|
| S1 | `semih/onislem-filtreler` | `preprocessing/` | Median, bilateral, NLM, SRAD, CLAHE; `apply(img, method)` arayüzü + görsel karşılaştırma figürü + testler | Hayır, hemen başlar |
| S2 | `semih/ozellik-cikarimi` | `features/` | Şekil + doku (GLCM, LBP) + first-order + posterior öznitelikler; uzman maskeleriyle `handcrafted_expert.parquet`; öznitelik sözlüğü (ad, formül) | Hayır (uzman maskeleri hazır) |

**Rua (2 iş, CPU)** — ayrıca Faz 2 altyapısının büyük kısmını yaptı ✅ (`23cc51c`)

| # | Branch | Klasör | Ne yapar | Bekler mi? |
|---|---|---|---|---|
| R1 | `rua/klasik-siniflandirma` | `classical/` | Nested CV pipeline (scaler → seçim → sınıflandırıcı), SVM/RF/KNN/LR/XGBoost, eşik validation'da | Hayır: EDA ölçümleri (`lesion_stats.parquet`) + hazır `busbra.metrics` ve `make_fold_split` ile hemen başlar |
| R2 | `rua/ozellik-secimi` | `classical/` | ANOVA, MI, mRMR, RFE, LASSO, RF önemi, PCA; seçim × k × sınıflandırıcı deney matrisi + kararlılık tablosu | S2'nin tablosu gelene kadar EDA ölçümleriyle çalışır |

**Taha (geri kalan her şey, GPU dahil)**

| # | Branch | Ne yapar | Dış bağımlılık |
|---|---|---|---|
| T1 | `taha/faz2-eksikler` | Rua'nın Faz 2'sindeki 4 eksik: test düzeltmesi, HD95 NaN, `youden_threshold`, letterbox + augmentasyon dönüşümleri. **İlk birleştirilen PR** | — |
| T3 | `taha/segmentasyon` | Eğitim döngüsü + U-Net vs DeepLabV3+ (fold 0 deneme → 5 fold), out-of-fold tahmin maskeleri, overlay figürleri | — |
| T4 | `taha/derin-siniflandirma` | CNN (tüm görüntü / ROI), Grad-CAM, `predictions.csv` | — |
| T5 | `taha/cnn-oznitelik` | CNN öznitelikleri (`cnn_<model>.parquet`) + tahmin maskeleriyle el yapımı öznitelikler (S2'nin kodu, `pred_<model>` maskeleriyle) | S2 kodu (o zamana hazır olur) |
| T6 | `taha/onislem-ablasyon` | En iyi seg + CNN modelini S1 filtreleriyle yeniden koşmak (ham vs filtreli) | S1 (o zamana hazır olur) |
| T7 | `taha/analiz` | Faz 8: ana karşılaştırma tablosu, ROC, confusion matrix, DeLong/McNemar/Wilcoxon, cihaz + BI-RADS alt grupları | R1, R2 sonuçları (son adım) |
| T8 | `taha/ekstra-*` | §7.2 listesi (zaman kalırsa): kaliper temizleme, Attention U-Net, çok görevli model, demo | — |

**Makale (Mesut, Murat — branch yok, beklemeden başlar):** [literatur_claude.md](reports/makale/literatur_claude.md) ile Giriş + İlgili Çalışmalar; EDA figürleri/tablolarıyla Veri Seti bölümü; [MAKALE_KURALLARI.md](reports/makale/MAKALE_KURALLARI.md)'na göre şablon. Yöntem bölümü S1/S2/R1/R2 birleştikçe, Sonuçlar T7'den sonra yazılır.

**Zaman çizelgesi (gösterim):**
```
Taha  : T1 ─ T3 (GPU) ─ T4 (GPU) ─ T5 ─ T6 ─ T7 ─ T8
Semih : S1 ───────── S2 ──────────────┘(T5'e kod)
Rua   :   R1 ──────────── R2 ─────────────────────┘(T7'ye sonuç)
Makale: Giriş + İlgili Çalışmalar + Veri Seti ─── Yöntem ─── Sonuçlar
```

### 1.3 Dosya sözleşmeleri (arayüzler — değiştirmek için ekipte konuşulur)

| Ne | Üreten | Kullanan | Format |
|---|---|---|---|
| Metrikler | Rua (Faz 2) + T1 | herkes | `busbra.metrics`: `classification_metrics(y_true, y_pred, y_score)`, `segmentation_metrics(y_true, y_pred)` (HD95 piksel), `youden_threshold(y_true, y_score)` (T1) |
| Ön işlem | S1 | T6, S2 | `busbra.preprocessing.apply(img: uint8 HxW, method: str) -> uint8 HxW`; `method="none"` görüntüyü aynen döndürür |
| El yapımı öznitelikler | S2 (uzman), T5 (tahmin maskesi) | R1, R2, T7 | `data/processed/features/handcrafted_<maske>.parquet` — satır = görüntü; `ID` + öznitelik sütunları; `<maske>` = `expert` / `pred_<model>` |
| Tahmin maskeleri | T3 | T5 | `busbra.data.artifacts.save_prediction_masks` → `data/processed/pred_masks/<deney>/fold_<N>/<ID>.png` — out-of-fold, orijinal boyut, 0/255 (`read_mask` ile {0,1} okunur) |
| CNN öznitelikleri | T5 | R1/R2 pipeline'ı (Taha koşar), T7 | `data/processed/features/cnn_<model>.parquet` — `ID` + `f0..fN`; her görüntü kendi test foldunun modelinden |
| Tahminler | herkes | Faz 8 | `busbra.experiment.save_run_results` → `outputs/<run>/predictions.csv` — `ID, fold, label, score` (seg için `dice, iou, hd95`) |

Fold bilgisi her yerde `busbra.data.meta.load_metadata()` → `fold5` (1–5); train/val/test bölmesi yalnızca `busbra.data.splits.make_fold_split` ile yapılır, kimse kendi bölmesini yazmaz. Görüntü kimliği sütunu her dosyada `ID`.

---|---|
| Mesut Aslan | (1) Ön-işlem |
| Murat Tunç | Segmentasyon |
| Rua Melhem | (2) Özellik çıkarımı |
| Semih Arda Pirlioğlu | (3) Özellik seçimi + (4) klasik sınıflandırma |
| Taha Buğra Ak | Koordinasyon, altyapı, derin sınıflandırma, makale |

**Sonuçları:**
- Fazlar **sıralı** ilerler (paralel değil) → kapsam disiplinli tutulmalı; önce §7'deki zorunlu kısım biter, sonra "iyi olur".
- Git akışı: tek geliştirici; büyük adımlar için kısa ömürlü branch, küçük işler doğrudan `main`. Her faz sonunda commit + push.
- Uzun GPU eğitimleri arka planda/gece koşulurken CPU'daki klasik ML işleri ilerletilir.

---

## 2. Veri seti: BUS-BRA

> ✅ 2026-12-07: indirilen dosyalarla doğrulandı. Konum: `C:\data\BUSBRA\BUSBRA\` (OneDrive dışında; MD5 doğrulandı, zip 133.9 MB).

**Dosyalar:** `Images/bus_XXXX-{l,r,s}.png` (1875), `Masks/mask_XXXX-{l,r,s}.png` (1875), `bus_data.csv`, `5-fold-cv.csv`, `10-fold-cv.csv`, `LICENSE.txt`.
- `bus_data.csv` sütunları: `ID, Case, Histology, Pathology, BIRADS, Device, Width, Height, Side, BBOX` → **`Case` = hasta ID'si**; `BBOX` = `[x, y, w, h]`.
- `-l` / `-r` = aynı hastanın aynı lezyonuna ait **çift görüntü** (ekranın sol/sağ paneli, iki farklı kesit); `-s` = tek görüntülü hasta. Yani `-l/-r` meme tarafı değil.

**İstatistikler:**
- **1875 görüntü, 1064 hasta.** Görüntü: 1268 benign / 607 malign (2.09:1). Hasta: 722 benign / 342 malign. Hiçbir hastada karışık etiket yok.
- Hasta başına görüntü: 811 hasta × 2, 253 hasta × 1.
- Görüntü boyutu: genişlik 240–579, yükseklik 268–478 px (medyan 286×383) → 256×256 giriş uygun.
- Görüntüler 8-bit gri (`L`), maskeler 1-bit ikili; boyutlar birebir eşleşiyor. 1872 maskede tek bileşen, **3 maskede 2 bileşen**.
- Cihaz (benign/malign): GE Logiq 5 566/243, GE Logiq 7 617/285, Toshiba Aplio 300 71/68, U-Systems 14/11 → iki küçük cihaz alt grubu analizde temkinli yorumlanmalı.
- BI-RADS (benign/malign): 2 → 552/10, 3 → 432/31, 4 → 280/413, 5 → 4/153. BI-RADS etiketle çok güçlü ilişkili (girdi olarak kullanılmaz); asıl zor grup **BI-RADS 4**.
- Histoloji: fibroadenom 835, invaziv duktal karsinom 520, kist 142, fibrokistik değişiklik 106, invaziv lobüler karsinom 42, ...

**Bölmeler:**
- `kFold` sütunu hasta düzeyinde ✅ (hiçbir hasta iki foldda yok; 5-fold ve 10-fold için doğrulandı). 5-fold test boyutları 365–385 görüntü, sınıf oranı dengeli.
- `valid_k` sütunları: test foldu için `NaN`, kalanlar `1` (~%80, eğitim) / `0` (~%20, validation).
- ⚠️ **`valid_k` iç bölmesi hasta düzeyinde DEĞİL:** her foldda ~200–216 hastanın bir görüntüsü eğitimde, diğeri validation'da. → **Resmi `valid_k` kullanılmaz**; iç validation'ı kendimiz `StratifiedGroupKFold` (grup = `Case`) ile oluştururuz (§3.1).

**Görüntü içeriği — önemli:**
- Görüntüler lezyon çevresinden kırpılmış, ancak **kumpas işaretleri (`+`, numaralar) ve ekrana yazılmış metin** (ör. "MAMA ESQUERDA", "QSE") **duruyor**. Kumpaslar lezyon sınırının hemen üzerinde → modelin lezyon yerine işaretleri öğrenmesi (**shortcut learning**) riski. Ön-işlemde ele alınacak (§4.1).

**Lisans:** `LICENSE.txt` MIT tarzı izin verici bir lisans (Zenodo sayfası CC BY 4.0 gösteriyor olabilir; her iki durumda da atıf yapılır). Makalede veri seti **yalnızca link** olarak verilir (hoca kuralı): https://zenodo.org/records/8231412 ; veri setini tanıtan makale normal APA kaynağı olarak gösterilir.

---

## 3. Deney protokolü (her şeyden önce sabitlenecek)

### 3.1 Bölmeler ve sızıntı önleme
- **Dış döngü:** Resmi **5-fold CV** (hasta düzeyinde). Her turda 1 fold test.
- **İç döngü:** Kalan 4 fold içinde `StratifiedGroupKFold` (grup = hasta ID). Hiperparametre araması, **özellik seçimi** ve eşik seçimi yalnızca burada yapılır.
- ⚠️ **En kritik tuzak:** Özellik seçimi ve normalizasyon (`StandardScaler`) **tüm veri üzerinde yapılırsa sonuçlar geçersiz olur.** Hepsi bir `sklearn.Pipeline` içinde, yalnızca eğitim foldunda fit edilir (nested CV).
- Derin modellerde: eğitim foldlarından hasta düzeyinde (`StratifiedGroupKFold`, grup = `Case`) %15–20 validation → erken durdurma ve model seçimi. Resmi `valid_k` sütunları hasta düzeyinde olmadığı için **kullanılmaz** (§2).
- `tests/test_splits.py`: hiçbir hasta iki bölmede yok; her görüntü tam bir kez test ediliyor.

### 3.2 Metrikler (makalede istenenler kalın)
**Sınıflandırma** (pozitif sınıf = malign):
- **Accuracy, Precision, Recall (= Sensitivity), F-score**, Specificity, Balanced Accuracy, **AUC**
- **Confusion matrix** (5 foldun birleştirilmiş tahminleri üzerinden) ve **ROC eğrileri** (yöntem karşılaştırmalı, tek grafikte)
- Not: Sınıflar dengesiz (≈2:1) → yalnız accuracy yanıltıcıdır; makalede bu tartışılır.
- Eşik: iç döngüde Youden J ile seçilir.

**Segmentasyon:** Dice (ana), IoU, HD95, piksel precision/recall, Dice < 0.5 olan görüntü oranı.

### 3.3 Raporlama ve istatistik
- Her sayı **mean ± std (5 fold)**. Tablolar **gerçek tablo** olarak (CSV → Markdown/Word/LaTeX) üretilir; **görsel olarak tablo konmaz** (hoca kuralı).
- Yöntem karşılaştırması: McNemar (sınıflandırma kararları), DeLong (AUC), Wilcoxon (fold/görüntü başına skor).

### 3.4 Tekrar üretilebilirlik
- Her run: `outputs/<tarih>_<deney>_f<fold>/` → `config.yaml`, `metrics.json`, `predictions.csv`, checkpoint, log, git hash, seed.

---

## 4. Yöntem — notlanan 4 aşama

### 4.1 Aşama 1 — Veri kümesi ön-işlem
Her adımın **etkisi ölçülür** (ablasyon tablosu makaleye girer):
- **Okuma ve standartlaştırma:** gri seviye, [0,1] normalizasyon, z-score.
- **Boyutlandırma:** oran koruyan resize + pad (letterbox), 256×256 (derin modeller); öznitelik çıkarımı orijinal çözünürlükte.
- **Gürültü azaltma (speckle):** median, Gaussian, bilateral, Non-Local Means, **SRAD / Perona-Malik anizotropik difüzyon** → PSNR/SSIM yerine dolaylı olarak sınıflandırma/segmentasyon başarısıyla kıyaslanır; ayrıca görsel karşılaştırma figürü.
- **Kontrast iyileştirme:** histogram eşitleme vs **CLAHE**.
- **Kumpas ve metin temizleme (artefakt giderme):** parlak, küçük, yüksek kontrastlı işaretler top-hat / eşikleme + bağlantılı bileşen analiziyle tespit edilir, **inpainting** (Telea / Navier-Stokes) ile doldurulur. Ablasyon: temizlenmiş vs ham görüntü → modelin kumpaslara dayanıp dayanmadığı (Grad-CAM ile de kontrol). Klasik görüntü işlemenin doğrudan katkısı olarak makalede öne çıkarılır.
- **ROI çıkarımı:** maskenin sınırlayıcı kutusu + %20 kenar payı (uzman maskesi ve tahmin maskesi ile ayrı ayrı).
- **Veri artırma (yalnız derin modeller, yalnız eğitim):** yatay flip, ±15° döndürme, ölçek/kaydırma, parlaklık/kontrast, gamma, speckle gürültü. **Dikey flip yok** (posterior akustik gölgenin yönü tanısal).
- **Sınıf dengesizliği:** sınıf ağırlıkları vs SMOTE (yalnız eğitim foldunda, öznitelik uzayında) karşılaştırması.

### 4.2 Segmentasyon (ROI ve şekil öznitelikleri için temel adım)
- **Klasik:** filtre → Otsu / adaptif eşik + morfoloji + merkeze en yakın bileşen; **watershed**; **aktif kontur (Chan-Vese)**.
- **Derin** (`segmentation_models_pytorch`): U-Net (ResNet34), U-Net++, DeepLabV3+, Attention U-Net (scSE). Kayıp Dice+BCE, AdamW, cosine LR, AMP, early stopping.
- Post-processing: en büyük bileşen + delik doldurma.
- Çıktı: her görüntü için **out-of-fold tahmin maskesi** (her görüntünün maskesi, o görüntüyü görmemiş modelden gelir) → Aşama 2'nin gerçekçi senaryosu bunu kullanır.

### 4.3 Aşama 2 — Özellik çıkarımı
`src/busbra/features/` → her görüntü için bir satır, `data/processed/features_<maske_kaynağı>.parquet`.

| Grup | Öznitelikler (örnek) | Klinik karşılığı |
|---|---|---|
| **Şekil / morfoloji** (maskeden) | alan, çevre, dairesellik, kompaktlık, solidity, convexity, eksantriklik, **en/boy oranı (taller-than-wide)**, kenar pürüzlülüğü, Fourier tanımlayıcıları, normalize radyal uzunluk istatistikleri | düzensiz şekil, spiküler kenar → malign |
| **First-order yoğunluk** (ROI içi) | ortalama, std, çarpıklık, basıklık, entropi, percentile'lar | ekojenite |
| **Doku – GLCM** | kontrast, korelasyon, enerji, homojenlik, dissimilarity (çoklu mesafe/açı, ortalaması) | iç yapı heterojenliği |
| **Doku – LBP** | uniform LBP histogramı (P=8,R=1 ve P=16,R=2) | mikro doku |
| **Doku – diğer** | GLRLM / Gabor filtre bankası / dalgacık (wavelet) enerjileri (en az biri) | |
| **Posterior akustik / kenar** | lezyon altı bölge / yan bölgeler yoğunluk oranı; lezyon içi-dışı kontrast; kenar gradyan şiddeti | posterior gölgelenme → malign |
| **Derin öznitelikler** | ImageNet ön-eğitimli ResNet50 / EfficientNet'in GAP çıktısı (ROI üzerinde, 2048/1280 boyut) | |

- Opsiyonel: `pyradiomics` ile standart radyomik öznitelikler (kurulum Windows'ta sorunluysa el ile yazılanlar yeterli).
- Toplam el yapımı öznitelik ≈ 80–120; derin ≈ 1000–2000.
- Her öznitelik grubu **ayrı ayrı ve birlikte** sınıflandırmaya sokulur (grup katkısı tablosu).
- Uzman maskesi ile ve tahmin maskesi ile hesaplanır (segmentasyon hatasının etkisi).

### 4.4 Aşama 3 — Özellik seçimi
Tüm seçimler **yalnızca eğitim foldunda** (bkz. §3.1). Karşılaştırılacak yöntemler:
- **Filtre:** varyans eşiği + yüksek korelasyonlu (|r|>0.95) olanları eleme; ANOVA F-testi; Mutual Information; **mRMR**; (Mann-Whitney U ile p-değeri sıralaması).
- **Sarmalayıcı (wrapper):** **RFE / RFECV** (SVM-lineer veya LR), Sequential Forward Selection (küçük öznitelik kümesinde).
- **Gömülü (embedded):** **L1-LASSO lojistik regresyon**, Random Forest / XGBoost öznitelik önemi.
- **Boyut indirgeme (karşılaştırma için):** PCA (seçim değil, dönüşüm olduğu makalede vurgulanır).
- Çıktılar: (a) yöntem × öznitelik sayısı (k = 5, 10, 20, 30, 50, hepsi) → AUC/F-score eğrisi; (b) 5 foldda **en sık seçilen öznitelikler** tablosu (seçim kararlılığı); (c) en iyi 10 özniteliğin benign/malign kutu grafikleri.

### 4.5 Aşama 4 — Sınıflandırma
**(A) Klasik ML** (seçilmiş öznitelikler üzerinde, nested CV ile hiperparametre araması):
SVM (RBF + lineer), Random Forest, KNN, Lojistik Regresyon, XGBoost/LightGBM, MLP; opsiyonel: soft-voting ensemble.

**(B) Uçtan uca derin öğrenme:**
- CNN (ResNet50 / EfficientNet-B0 / ConvNeXt-Tiny, ImageNet ön-eğitimli, ince ayar) — tüm görüntü vs ROI.
- **Çok görevli model:** ortak encoder → segmentasyon decoder'ı + sınıflandırma başlığı, `L = L_seg + λ·L_cls`.
- Ağırlıklı kayıp (sınıf dengesizliği), AMP, early stopping.

**Karşılaştırma (makalenin ana tablosu):** en iyi (A) vs en iyi (B) vs (A)+derin öznitelikler; McNemar/DeLong ile anlamlılık.
**Açıklanabilirlik:** Grad-CAM (B), öznitelik önemi / SHAP (A).

### 4.6 Analiz
- Confusion matrix, ROC eğrileri, ön-işlem ablasyonu, öznitelik grup katkısı, seçim yöntemi karşılaştırması.
- Alt gruplar: cihaz, BI-RADS (özellikle BI-RADS 4), lezyon boyutu.
- Hata analizi: en emin yanlış sınıflandırılan örnekler + en kötü segmentasyonlar (ekran görüntüleri makaleye).

---

## 5. Teknik altyapı

- **Kütüphaneler:** PyTorch, segmentation-models-pytorch, timm, albumentations, opencv, scikit-image, scikit-learn, imbalanced-learn, xgboost, mrmr-selection, pandas, matplotlib/seaborn, grad-cam, shap, medpy, gradio, pytest.
- **Donanım (RTX 4060, 8 GB):** 256², AMP, batch 16. Segmentasyon modelinin 5 foldu ≈ 1.5–2.5 saat. Klasik ML kısmı CPU'da dakikalar sürer.
- Önbellek: ön-işlenmiş görüntüler ve öznitelik tabloları `data/processed/` altında.
- Sonuç toplama: `scripts/aggregate_results.py` → `reports/tables/*.csv` + makaleye yapıştırılabilir tablo formatı.

---

## 6. İş planı (fazlar)

> ⚠️ Teslim tarihleri henüz bilinmiyor → öğrenilince her faza tarih yazılacak. Fazlar sıralı ilerler (Taha + Claude).

### Faz 0 — Kurulum
- [x] CLAUDE.md, PLAN.md, README.md, requirements.txt, .gitignore, dizin yapısı
- [x] `git init`, GitHub remote (`TahaBugra1/medical-image-processing-project`)
- [x] `scripts/download_data.py`
- [x] İlk commit + push
- [x] `.venv` (Python 3.12) + PyTorch 2.6 cu124 + tüm bağımlılıklar kuruldu; GPU (RTX 4060) görünüyor

### Faz 0.5 — Hedefli literatür taraması `[~] şu an burada`
- [ ] Manus taraması ([manus_literatur_prompt.md](reports/makale/manus_literatur_prompt.md)) → `literatur_manus.md`
- [x] Claude taraması → [literatur_claude.md](reports/makale/literatur_claude.md) (+ `.csv`, `.bib`): 99 kaynak (A 21, B 7, C 26, D 16, E 16, F 3, G 5, H 5); 98 DOI Crossref/DataCite ile doğrulandı (E11 EfficientNet DOI'siz, PMLR). Ham notlar: `reports/makale/research_notes/`
- [ ] Ücretli makalelerin PDF'leri kütüphaneden → `C:\data\papers\` (repoya girmez). Liste: literatur_claude.md §7. İlk üç: BUS-BRA makalesi (10.1002/mp.16812), Ramollari 2026 Tablo 4/S5 (10.3390/a19111011), Gómez Flores 2015 Pattern Recognition (10.1016/j.patcog.2014.06.006)
- [ ] İkisi birleştirilip doğrulanır → `literatur.md`

Amaç: makalenin Giriş + İlgili Çalışmalar bölümü, yöntem seçimlerinin gerekçesi ve sonuçlarımız için **kıyas değerleri**. Kapsamlı değil, hedefli: ~20–25 kaynak.
- [ ] BUS-BRA'yı kullanan çalışmalar ve raporladıkları Dice / AUC (doğrudan kıyas tablosu)
- [ ] Diğer meme US veri setleri (BUSI, UDIAT Dataset B) üzerindeki önemli çalışmalar
- [ ] Klasik CAD: BI-RADS tabanlı şekil/doku öznitelikleri, speckle filtreleme, özellik seçimi
- [ ] Derin segmentasyon (U-Net, U-Net++, Attention U-Net, DeepLabV3+) ve meme US uyarlamaları
- [ ] Derin sınıflandırma + çok görevli (seg+cls) yaklaşımlar
- [ ] Çıktı: `reports/makale/literatur.md` → her kaynak için APA künyesi, DOI, veri seti, yöntem, sonuç, bizimle ilişkisi
- ⚠️ Her kaynak **gerçekten var olduğu DOI/Scholar üzerinden doğrulanarak** eklenir; künyeler APA formatında Scholar'dan alınır.

### Faz 1 — Veri edinme ve EDA
- [x] BUS-BRA indirildi → `C:/data/BUSBRA/BUSBRA`; §2 gerçek dosyalarla doğrulandı
- [x] `scripts/check_data.py`: 16 PASS / 3 WARN / 0 FAIL (tekrar eden görüntü yok; 3 maske 2 parçalı, 4 CSV boyut hatası, `bus_0845-s` BBOX hatası — zararsız) → `reports/tables/data_check.json`
- [x] `notebooks/01_eda.ipynb`: dağılımlar, boyutlar, lezyon tanımlayıcıları, konum, örnekler, fold dengesi + **bulgular tablosu (§9 hücresi)** → `reports/figures/eda/`, `reports/tables/eda_*.csv`
- [x] `tests/test_splits.py`: fold sızıntı testleri (6 test geçiyor)
- **Çıktı:** makalenin "Veri Seti" alt bölümü + EDA figürleri

### Faz 2 — Ortak altyapı ✅ (Rua — `23cc51c`, 2026-12-07; inceleme: Claude, 2026-12-08)
- [x] İç bölme: `busbra.data.splits.make_fold_split` — dış test = resmi fold, iç validation hasta bazlı `StratifiedGroupKFold` (~%14); sızıntı kontrolleri içinde
- [x] Dataset: `busbra.data.dataset.BUSBRADataset` — görüntü + maske + etiket + `patient_id`; dönüşüm dışarıdan (Albumentations) verilir
- [x] `busbra.metrics`: `classification_metrics(y_true, y_pred, y_score)` (Acc, Precision, Recall/Sens, Spec, BalAcc, F1, AUC, tn/fp/fn/tp), `segmentation_metrics(y_true, y_pred)` (Dice, IoU, HD95 piksel)
- [x] Run kaydı: `busbra.experiment.create_run` / `save_run_results` (seed, config, git hash + dirty, python/torch sürümü) → `outputs/<zaman>_<deney>_f<fold>/`
- [x] Sonuç toplama: `aggregate_fold_metrics` + `scripts/aggregate_results.py` (mean ± std, n_folds)
- [x] Ortak çıktı yazıcıları: `busbra.data.artifacts` (tahmin maskeleri, öznitelik parquet, tahmin CSV)
- [x] Testler: 48/48 geçiyor (veri yokken 42 geçer + 6 atlanır)
- **Eksikler → T1 (Taha)** — `taha/faz2-eksikler`, kapatıldı:
  - [x] `git_dirty` testi ortamdan bağımsız
  - [x] HD95: tanımlı görüntüler üzerinden ortalama + `hd95_undefined` sayacı
  - [x] `busbra.metrics.youden_threshold(y_true, y_score)` (yalnızca validation'da)
  - [x] `busbra.data.transforms`: `letterbox`, `unletterbox`, `build_transforms(cfg, train)`; augmentasyon `configs/*.yaml → augment:` (dikey flip yok)
  - [x] `.github/CODEOWNERS` + `.github/workflows/tests.yml` (her PR'da pytest)
- Eğitim döngüsü T3'te (segmentasyonla birlikte) yazılır.

### Faz 3 — Ön-işlem
- [ ] Filtreler + kontrast + ROI kırpma modülü (`src/busbra/preprocessing/`)
- [ ] Görsel karşılaştırma figürü; ablasyon (Faz 5–6 sonuçlarıyla birlikte)

### Faz 4 — Segmentasyon
- [ ] Klasik segmentasyon 5 fold sonuçları
- [ ] U-Net ailesi 5 fold; **out-of-fold tahmin maskeleri** `data/processed/pred_masks/`
- [ ] Dice/IoU/HD95 tablosu + örnek overlay figürleri

### Faz 5 — Özellik çıkarımı
- [ ] El yapımı öznitelikler (uzman maskesi ile başla, tahmin maskesi gelince tekrar)
- [ ] Derin öznitelikler (ROI)
- [ ] Öznitelik sözlüğü (ad, grup, formül) → makalenin denklemleri buradan

### Faz 6 — Özellik seçimi + klasik sınıflandırma
- [ ] Nested CV pipeline (scaler → seçim → sınıflandırıcı)
- [ ] Seçim yöntemleri × k × sınıflandırıcı deney matrisi
- [ ] Kararlılık tablosu, en iyi konfigürasyon

### Faz 7 — Derin sınıflandırma
- [ ] CNN tüm görüntü vs ROI; çok görevli model; Grad-CAM

### Faz 8 — Analiz ve karşılaştırma
- [ ] Ana karşılaştırma tablosu, ROC, confusion matrix, istatistik testleri, alt grup analizi, hata analizi

### Faz 9 — Makale + sunum
- [ ] Makale (bkz. [reports/makale/MAKALE_KURALLARI.md](reports/makale/MAKALE_KURALLARI.md))
- [ ] Kaynaklar: Google Scholar'dan, APA formatı, metinde geçiş sırasına göre numaralı
- [ ] Sunum; opsiyonel Gradio demo (`app/`)

---

## 7. Önceliklendirme

### 7.1 Zaman kısıtlı protokol (şu an geçerli)

Her notlanan aşamada **2 yöntem** karşılaştırılır:

| Aşama | Yöntem 1 | Yöntem 2 |
|---|---|---|
| Ön işlem | Ham görüntü | Ön işlenmiş (kontrast iyileştirme + gürültü azaltma) |
| Segmentasyon | U-Net | DeepLabV3+ |
| Özellik çıkarımı | El yapımı (şekil + doku) | CNN öznitelikleri |
| Özellik seçimi | ANOVA / mRMR | LASSO |
| Sınıflandırma | Klasik (SVM, RF) | Derin (CNN) |

GPU süresi (~40 saat → ~8–10 saat):
1. **Deneme:** Derin modeller yalnızca **fold 0**'da eğitilir → model ve ayar seçimi. Bu sayılar makaleye girmez.
2. **Kesin sonuç:** Seçilen modeller (2 segmentasyon + 1 derin sınıflandırma) **5 fold** koşar → makaledeki sayılar (mean ± std).
3. **Klasik yöntemler** her zaman 5 fold (dakikalar sürer).

### 7.2 Zaman kalırsa (öncelik sırasıyla)

1. [ ] Denemede elenen derin modelleri de 5 fold koşmak (karşılaştırma tablosu büyür)
2. [ ] Cetvel / + işareti / yazı temizleme (inpainting) ve "temiz vs ham" ablasyonu
3. [ ] Attention U-Net; çok görevli (segmentasyon + sınıflandırma) model
4. [ ] Grad-CAM / SHAP, alt grup analizi (cihaz, BI-RADS)
5. [ ] Gradio demo

### 7.3 Genel öncelik

**Zorunlu (notlanan):** 4 aşamanın her biri en az iki yöntemin karşılaştırmasıyla; segmentasyon (en az klasik + U-Net); klasik ML vs CNN karşılaştırması; confusion matrix + ROC + metrik tabloları; makale.
**İyi olur:** Çok görevli model, ön-işlem ablasyonunun tamamı, SHAP/Grad-CAM, alt grup analizi, istatistik testleri.
**Bonus:** Gradio demo, transformer tabanlı model, cihazlar arası genelleme, pyradiomics.

---

## 8. Riskler ve önlemler

| Risk | Etki | Önlem |
|---|---|---|
| Özellik seçimi / scaler / SMOTE tüm veride yapılır | Geçersiz, şişirilmiş sonuç | `sklearn`/`imblearn` Pipeline + nested CV; kod incelemesinde kontrol |
| Hasta düzeyi sızıntı | Şişirilmiş sonuç | Resmi foldlar + gruplu iç CV + otomatik test |
| Uzman maskesiyle elde edilen sonucu gerçekçi sanmak | Yanlış iddia | İki senaryo ayrı raporlanır: uzman maskesi (üst sınır) / tahmin maskesi (gerçekçi) |
| Sınıf dengesizliği | Yanıltıcı accuracy | F-score, recall, AUC, balanced accuracy; sınıf ağırlığı / SMOTE |
| Segmentasyon eğitimi uzun sürer | Sonraki aşamalar bekler | Özellik çıkarımı **uzman maskesiyle hemen başlar**, tahmin maskeleri gelince tekrar koşulur; GPU eğitimi sürerken CPU işleri ilerler |
| Tek kişi + sıralı iş → kapsam şişer, süre yetmez | Zorunlu kısım bitmez | §7 önceliklerine sadık kal; her fazın "kabul" kriteri sağlanınca sonrakine geç |
| GPU tek dizüstü / 8 GB | Derin deneyler sıkışır | 256² + AMP; gerekirse Colab/Kaggle; klasik ML CPU'da |
| Makale kurallarına uymamak (tablo görsel, URL atıf, Özet'te atıf) | Not kaybı | Teslimden önce kontrol listesi ([MAKALE_KURALLARI.md](reports/makale/MAKALE_KURALLARI.md)) |
| OneDrive senkronizasyonu | Yavaşlık | `data/`, `outputs/` OneDrive dışında olabilir, yol config'te |

---

## 9. Açık sorular

- [x] Ekip: 5 kişi (§1)
- [x] Notlandırma: %40 proje + %10 makale; 4 aşama ayrı değerlendirilir
- [x] Rapor formatı: hocanın makale şablonu (TR+EN başlık/özet)
- [x] Klasik kısım: **zorunlu** kabul edildi (özellik çıkarımı + seçimi ayrı notlanıyor)
- [ ] **Teslim tarihleri** (proje sonlandırma, makale, sunum)
- [ ] Makale dosya formatı (Word mü, PDF mi, sayfa sınırı var mı?) ve dili (gövde Türkçe mi?)
- [ ] Kod teslimi isteniyor mu (GitHub linki yeterli mi)? Sunum/demo var mı, kaç dakika?

---

## 10. Karar günlüğü

| Tarih | Karar | Gerekçe |
|---|---|---|
| 2026-12-06 | Ana protokol: resmi 5-fold CV, iç döngüde hasta gruplu CV | Karşılaştırılabilirlik + sızıntısız model/öznitelik seçimi |
| 2026-12-06 | Ana çözünürlük 256×256, AMP | 8 GB VRAM |
| 2026-12-06 | BI-RADS girdi olarak kullanılmaz | Etikete yakın bilgi → sızıntı |
| 2026-12-06 | Dikey flip yok | Posterior akustik özelliklerin yönü tanısal |
| 2026-12-06 | Plan 4 notlanan aşama etrafında yeniden kuruldu; klasik hat (A) vs derin (B) ana karşılaştırma | Hocanın değerlendirme kriterleri |
| 2026-12-06 | Özellik çıkarımı uzman maskesiyle başlar, tahmin maskesiyle tekrarlanır | Segmentasyonu beklemeden ilerlemek + segmentasyon etkisini ölçmek |
| 2026-12-06 | Tüm iş Taha + Claude tarafından yapılır; görev dağılımı kağıt üzerinde | Ekip kararı |
| 2026-12-07 | Zaman kısıtlı protokol (§7.1): aşama başına 2 yöntem; derin modeller fold 0'da denenir, yalnızca seçilenler 5 fold | Zaman az; GPU süresi ~40 → ~8–10 saat; raporlanan sayılar yine 5 fold |
| 2026-12-07 | Sıra: önce literatür taraması, sonra Faz 2 | Kıyas değerleri ve yöntem gerekçesi literatürden gelir |
| 2026-12-08 | Faz 2 altyapısı Rua'nın `23cc51c` commit'i olarak kabul edildi; API adları (`classification_metrics`, `ID`, `pred_masks/<deney>/fold_N`) sözleşme oldu | İnceleme: doğru, 4 küçük eksik T1'e |
| 2026-12-08 | Kod: Taha + Semih + Rua paralel, özellik branch'leri + PR; Mesut + Murat makale | Ekip kararı; bağımlılıklar dosya sözleşmeleriyle çözülür (§1.2–1.3) |
