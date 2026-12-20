# PLAN — BUS-BRA Lezyon Segmentasyonu ve Benign/Malign Sınıflandırması

> Durum işaretleri: `[ ]` yapılacak · `[~]` devam ediyor · `[x]` bitti
> Kurallar ve ortam için bkz. [CLAUDE.md](CLAUDE.md). Makale kuralları için bkz. [reports/makale/MAKALE_KURALLARI.md](reports/makale/MAKALE_KURALLARI.md).

## ▶ Şu an neredeyiz? (her oturum başında buraya bak)

| | |
|---|---|
| **Bitti** | Faz 0, Faz 1 (veri + EDA), Faz 0.5 literatür (Claude + Manus birleşik + PDF turu, 116 kaynak), Faz 2 altyapısı (Rua) + T1 eksikleri (PR #2, CI testleri), **T3 segmentasyon** (U-Net 0.897 ± 0.007, DeepLabV3+ 0.897 ± 0.006 Dice; 5 fold), **R1/R2 kodu** (Rua, PR #3; kesin koşular S2 tablosuyla), **T4 derin sınıflandırma** (ResNet-50 AUC: tüm görüntü 0.898 ± 0.025, ROI 0.915 ± 0.016, ROI + DeepLabV3+ maskesi 0.904 ± 0.020; 5 fold), **T5 CNN öznitelikleri** (dondurulmuş ResNet-50 + 400 koşuluk seçim matrisi; fold başına seçimle AUC: uzman ROI 0.874 ± 0.032, DeepLabV3+ ROI 0.869 ± 0.034; PR #6), **S1 ön-işlem filtreleri** (Semih, PR #7: median, bilateral, NLM, SRAD, CLAHE + figür), **S2 el yapımı öznitelikler** (Semih, PR #8: 144 öznitelik + sözlük), S1/S2 düzeltmeleri (PR #9), **T5 el yapımı öznitelikler** (uzman ve DeepLabV3+ maskeli tablolar + 400 koşuluk seçim matrisi; fold başına seçimle AUC: uzman maskesi 0.928 ± 0.032, DeepLabV3+ maskesi 0.873 ± 0.036), **S3/S4** (Semih, PR #18/#19: filtreli görüntü önbelleği, S1/S2 yöntem notu), **segmentasyon yeniden eğitimi** (60 epoch programı; test Dice U-Net 0.897, DeepLabV3+ 0.895; validation'da kazanç yok), **önerilen segmentasyon** (4 model ortalaması + yatay çevirmeli TTA, önceden sabit; test Dice 0.9047 ± 0.0068, %95 GA 0.896–0.913; [A2]'nin bütün modelleri, nnU-Net dahil, kural A'ya göre aynı seviye; `reports/tables/seg_ensemble/`), **T6 ön işlem ablasyonu** (filtreler kazanç getirmedi; `srad+clahe` segmentasyonda anlamlı düşüş), **T7 analiz** (cihaz + BI-RADS, 16 istatistik testi, ana tablo, eşik analizi, 4 figür; `reports/tables/t7_analysis/`, `reports/figures/t7_*`, makale notu [t7_tablo_figur_notu.md](reports/makale/t7_tablo_figur_notu.md)) |
| **Şimdi** | **Teslim Pazartesi 21 Aralık 2026.** T6 + T7 main'de (PR #22, 2026-12-20). Akış şeması ve hata analizi figürleri bitti. Sırada: zaman kalırsa birleştirme (CNN + el yapımı). Mesut + Murat: makale (tablo/figür notu hazır); Taha: makale biçimi |
| **Bekleyen** | Teslim saati; sunum var mı |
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

İlke: **Taha kimseyi beklemez.** Semih ve Rua'ya, Taha'nın ana yolunu tıkamayan bağımsız işler verilir (her turda en fazla 2'şer). Taha'nın sırası, ihtiyaç duyduğu dış çıktılar hazır olduktan sonraya denk gelecek şekilde dizilir. İkinci tur (S3, S4, R3, R4) 2026-12-18'de verildi; her işin ayrıntısı kendi GitHub issue'sunda.

**Semih (4 iş, CPU)**

| # | Branch | Klasör | Ne yapar | Bekler mi? |
|---|---|---|---|---|
| S1 | `semih/onislem-filtreler` | `preprocessing/` | Median, bilateral, NLM, SRAD, CLAHE; `apply(img, method)` arayüzü + görsel karşılaştırma figürü + testler | Hayır, hemen başlar |
| S2 | `semih/ozellik-cikarimi` | `features/` | Şekil + doku (GLCM, LBP) + first-order + posterior öznitelikler; uzman maskeleriyle `handcrafted_expert.parquet`; öznitelik sözlüğü (ad, formül). **Öncelik şekil öznitelikleri** (convexity/solidity, kenar düzensizliği, yön / en-boy oranı); **GLCM'de açılar ayrı tutulur, ortalaması alınmaz** (bkz. Faz 0.5 çıkarımları) | Hayır (uzman maskeleri hazır) |
| S3 | `semih/onislem-onbellek` | `preprocessing/` + `scripts/` | T6 hazırlığı (issue #14): seçilen filtreyi (ör. `srad+clahe`) 1875 görüntüye bir kez uygulayıp `data/processed/preprocessed/<yöntem>/<ID>.png` olarak yazan script; tam görüntüye uygulanır, ham veriye dokunmaz, üstüne yazmaz; yanında ayar + commit kaydı (`.json`); T6 için okuma fonksiyonu + testler | Hayır (S1 hazır) |
| S4 | `semih/yontem-notu` | `reports/makale/` | Makale için S1/S2 yöntem notu (issue #15): her filtre ve öznitelik grubunun ne ölçtüğü, formülü, ayarları, kaynağı; Faz 3/5 notlarındaki uyarılar (SRAD q0, GLCM açı tanımı, iki parçalı maskeler). Mesut + Murat Yöntem bölümünü buradan yazar | Hayır |

**Rua (4 iş, CPU)** — ayrıca Faz 2 altyapısının büyük kısmını yaptı ✅ (`23cc51c`)

| # | Branch | Klasör | Ne yapar | Bekler mi? |
|---|---|---|---|---|
| R1 | `rua/klasik-siniflandirma` | `classical/` | Nested CV pipeline (scaler → seçim → sınıflandırıcı), SVM/RF/KNN/LR/XGBoost, eşik validation'da | Hayır: EDA ölçümleri (`lesion_stats.parquet`) + hazır `busbra.metrics` ve `make_fold_split` ile hemen başlar |
| R2 | `rua/ozellik-secimi` | `classical/` | ANOVA, MI, mRMR, RFE, LASSO, RF önemi, PCA; seçim × k × sınıflandırıcı deney matrisi + kararlılık tablosu | S2'nin tablosu gelene kadar EDA ölçümleriyle çalışır |
| R3 | `rua/cihaz-analizi` | `src/busbra/` + `scripts/` | T7 hazırlığı (issue #12): görüntü başına tahminlerden gruba göre (cihaz: `Device`, BI-RADS: `BIRADS`) duyarlılık, özgüllük, malign kaçırma oranı (%95 GA, Wilson) ve AUC; CSV yazan script + testler. BI-RADS yalnızca gruplamada | Hayır: kendi R2 koşularının `predictions.csv`'leriyle denenir |
| R4 | `rua/istatistik-testleri` | `src/busbra/` | T7 hazırlığı (issue #13): DeLong (AUC farkı), McNemar (kesin), Wilcoxon (eşleştirilmiş) + görüntü skorlarını hasta düzeyine indirme (ortalama) + testler; yeni paket yok (scipy) | Hayır |

**Taha (geri kalan her şey, GPU dahil)**

| # | Branch | Ne yapar | Dış bağımlılık |
|---|---|---|---|
| T1 | `taha/faz2-eksikler` | Rua'nın Faz 2'sindeki 4 eksik: test düzeltmesi, HD95 NaN, `youden_threshold`, letterbox + augmentasyon dönüşümleri. **İlk birleştirilen PR** | — |
| T3 | `taha/segmentasyon` | Eğitim döngüsü + U-Net vs DeepLabV3+ (fold 1 deneme, yalnızca validation → 5 fold), out-of-fold tahmin maskeleri, overlay figürleri | — |
| T4 | `taha/derin-siniflandirma` | CNN (tüm görüntü / ROI), Grad-CAM, `predictions.csv` | — |
| T5 | `taha/cnn-oznitelik` | CNN öznitelikleri (`cnn_r50in1k_<maske>.parquet`, dondurulmuş ImageNet ResNet-50) + tahmin maskeleriyle el yapımı öznitelikler (S2 kodu) | S2 kodu (o zamana hazır olur) |
| T6 | `taha/onislem-ablasyon` | En iyi seg + CNN modelini S1 filtreleriyle yeniden koşmak (ham vs filtreli) | S1 (hazır); S3 önbelleği hazırsa kullanılır |
| T7 | `taha/analiz` | Faz 8: ana karşılaştırma tablosu, ROC, confusion matrix, DeLong/McNemar/Wilcoxon, **cihaz bazında analiz (zorunlu**: cihaz başına duyarlılık / malign kaçırma oranı, Toshiba vs GE) + BI-RADS alt grupları | R1, R2 sonuçları (son adım); R3, R4 araçları |
| T8 | `taha/ekstra-*` | §7.2 listesi (zaman kalırsa): kaliper temizleme, Attention U-Net, çok görevli model, demo | — |

**Makale (Mesut, Murat — branch yok, beklemeden başlar):** [literatur.md](reports/makale/literatur.md) ile Giriş + İlgili Çalışmalar; EDA figürleri/tablolarıyla Veri Seti bölümü; [MAKALE_KURALLARI.md](reports/makale/MAKALE_KURALLARI.md)'na göre şablon. Yöntem bölümü S1/S2/R1/R2 birleştikçe, Sonuçlar T7'den sonra yazılır.

**Zaman çizelgesi (gösterim):**
```
Taha  : T1 ─ T3 (GPU) ─ T4 (GPU) ─ T5 ─ T6 ─ T7 ─ T8
Semih : S1 ───────── S2 ──────────────┘(T5'e kod)
        S3 (T6'ya önbellek), S4 (makaleye yöntem notu) — 2026-12-18
Rua   :   R1 ──────────── R2 ─────────────────────┘(T7'ye sonuç)
          R3, R4 (T7'ye analiz araçları) — 2026-12-18
Makale: Giriş + İlgili Çalışmalar + Veri Seti ─── Yöntem ─── Sonuçlar
```

### 1.3 Dosya sözleşmeleri (arayüzler — değiştirmek için ekipte konuşulur)

| Ne | Üreten | Kullanan | Format |
|---|---|---|---|
| Metrikler | Rua (Faz 2) + T1 | herkes | `busbra.metrics`: `classification_metrics(y_true, y_pred, y_score)`, `segmentation_metrics(y_true, y_pred)` (HD95 piksel), `youden_threshold(y_true, y_score)` (T1) |
| Ön işlem | S1 | T6, S2 | `busbra.preprocessing.apply(img: uint8 HxW, method: str) -> uint8 HxW`; `method="none"` görüntüyü aynen döndürür |
| El yapımı öznitelikler | S2 (uzman), T5 (tahmin maskesi) | R1, R2, T7 | `data/processed/features/handcrafted_<maske>.parquet` — satır = görüntü; `ID` + öznitelik sütunları; `<maske>` = `expert` / `pred_<model>` |
| Tahmin maskeleri | T3 | T5 | `busbra.data.artifacts.save_prediction_masks` → `data/processed/pred_masks/<deney>/fold_<N>/<ID>.png` — out-of-fold, orijinal boyut, 0/255 (`read_mask` ile {0,1} okunur) |
| CNN öznitelikleri | T5 | R1/R2 pipeline'ı (Taha koşar), T7 | `data/processed/features/cnn_r50in1k_<maske>.parquet` — `<maske>` = `expert` / `pred_seg_deeplabv3plus_r34`; `ID` + `f0..f2047`; **dondurulmuş ImageNet ResNet-50 (eğitim yok), tek tablo, tüm görüntüler aynı modelden**; yanında aynı adlı `.json` kaynak kaydı |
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
| **Şekil / morfoloji** (maskeden) | alan, çevre, dairesellik, kompaktlık, solidity, convexity, eksantriklik, **en/boy oranı (taller-than-wide)**, kenar pürüzlülüğü, Fourier tanımlayıcıları, normalize radyal uzunluk istatistikleri | düzensiz şekil, spiküler kenar → malign. **Literatürde en güçlü tekil grup** (convexity AUC > 0.81 [C12]; margin ve orientation tüm yöntemlerde seçilmiş [C21]) |
| **First-order yoğunluk** (ROI içi) | ortalama, std, çarpıklık, basıklık, entropi, percentile'lar | ekojenite |
| **Doku – GLCM** | kontrast, korelasyon, enerji, homojenlik, dissimilarity (çoklu mesafe/açı; **açılar ayrı tutulur, ortalaması alınmaz**: literatürde ortalama alınca AUC 0.87 → 0.81, [C11]) | iç yapı heterojenliği |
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

### Faz 0.5 — Hedefli literatür taraması `[x] bitti (2026-12-08)`
- [x] Manus taraması ([manus_literatur_prompt.md](reports/makale/manus_literatur_prompt.md)) → [literatur_manus.md](reports/makale/literatur_manus.md): 32 kaynak; 20'si bizde vardı, 12 yeni (künyeler Crossref/DataCite ile doğrulandı)
- [x] Claude taraması → [literatur_claude.md](reports/makale/literatur_claude.md) (+ `.csv`, `.bib`): 99 kaynak (A 21, B 7, C 26, D 16, E 16, F 3, G 5, H 5); 98 DOI Crossref/DataCite ile doğrulandı (E11 EfficientNet DOI'siz, PMLR). Ham notlar: `reports/makale/research_notes/`
- [x] İkisi birleştirildi → [literatur.md](reports/makale/literatur.md) (+ `.csv`, `.bib`): **111 kaynak**. Farklar ve kararlar §0.1'de. ⚠️ Manus'un BUS-BRA makalesinden aktardığı temel sayılar (DeepLabV3+ IoU 0.807, ResNet18 AUC 0.931) PDF alınmadan makaleye konmaz → ✅ 2026-12-08 PDF ile teyit edildi
- [x] İkinci kontrol turu (2026-12-08, literatur.md §0.3 ve §8): BUS-BRA'ya atıf yapan 265 yayın OpenAlex'ten tarandı; 9 açık erişimli makalenin tam metni okundu; 3 kaynak eklendi (A24–A26) → **114 kaynak**; Taha'nın indirdiği Gómez-Flores 2026 okununca A27 eklendi → **115 kaynak**. Katkı iddiası ve sınıflandırma hedefi düzeltildi
- [x] Çekirdek set (40 kesin + 8 koşullu) ve kontrol listeleri → [makale_kaynaklari.md](reports/makale/makale_kaynaklari.md)
- [x] PDF turu (2026-12-08, literatur.md §0.4): Taha 6 PDF indirdi (`data/papers/`, git'e girmez), Claude okudu. A1 temel sayıları teyit edildi (uzman maskesi girdi kanalı ve dikey yansıtma notuyla); C25 (Gómez Flores 2015) okundu; Perales-García 2024 okundu → **A28**, toplam **116 kaynak**. BoostCNN (A25) alınmadı, yalnızca özet → koşullu kalıyor
- [x] Künyeler Crossref ile, sayılar PDF'lerden doğrulandı; ayrı manuel kontrol gerekmiyor

Amaç: makalenin Giriş + İlgili Çalışmalar bölümü, yöntem seçimlerinin gerekçesi ve sonuçlarımız için **kıyas değerleri**. Kapsamlı değil, hedefli: ~20–25 kaynak.
- [ ] BUS-BRA'yı kullanan çalışmalar ve raporladıkları Dice / AUC (doğrudan kıyas tablosu)
- [ ] Diğer meme US veri setleri (BUSI, UDIAT Dataset B) üzerindeki önemli çalışmalar
- [ ] Klasik CAD: BI-RADS tabanlı şekil/doku öznitelikleri, speckle filtreleme, özellik seçimi
- [ ] Derin segmentasyon (U-Net, U-Net++, Attention U-Net, DeepLabV3+) ve meme US uyarlamaları
- [ ] Derin sınıflandırma + çok görevli (seg+cls) yaklaşımlar
- [ ] Çıktı: `reports/makale/literatur.md` → her kaynak için APA künyesi, DOI, veri seti, yöntem, sonuç, bizimle ilişkisi
- ⚠️ Her kaynak **gerçekten var olduğu DOI/Scholar üzerinden doğrulanarak** eklenir; künyeler APA formatında Scholar'dan alınır.

**Literatürden çıkanlar (2026-12-08, ayrıntı: [literatur.md](reports/makale/literatur.md))** — her iş bunlara göre yapılır:

| Konu | Karar | Kaynak |
|---|---|---|
| Segmentasyon hedefi | **Dice ≈ 0.89–0.90** (resmi foldlarda U-Net 0.9007, DeepLabV3+ 0.8990). Veri seti makalesinde DeepLabV3+ Jaccard 0.807–0.812 → ortalama Dice en fazla ≈ 0.90; tutarlı | [A2], [A1] |
| Sınıflandırma hedefi | **Girdiye bağlı.** Tam görüntü: resmi foldlarda ResNet-50 AUC 0.865 ± 0.025 [A3]. **ROI (bizim ana model): AUC ≈ 0.90–0.92.** Veri seti makalesi ResNet18 0.931 ± 0.025 / ResNet50 0.920 ± 0.021 [A1 Tablo 3], ama ROI uzman maskesinden ve maske ayrıca girdi kanalı, artırmada dikey yansıtma var → **iyimser üst referans**, makalede bu fark yazılır. A4: uzman maskeli ROI 0.903, otomatik maskeyle 0.849 → uzman ve tahmin maskesi ROI'leri ayrı raporlanır (§4.1). Hasta düzeyi tek bölmede 0.953 raporu da var [A26, düşük profilli] | [A3], [A1], [A4] |
| Sızıntı kontrolü | Dice > 0.92 ya da AUC > 0.95 çıkarsa bölme/sızıntı **kontrol edilir** (otomatik "hata" sayılmaz; hasta düzeyinde 0.953 raporlayan çalışma var) | [A14], [A17], [H3] |
| Makalenin katkısı | Üç yakın çalışma var: [A24] el yapımı (şekil + doku) + SVM vs CNN (3-fold, hasta düzeyi belirtilmemiş, seçim yok); [A27] yalnızca GLCM + mRMR/SFS vs CNN (2.185 görüntülük sürümde eğitim, dış test); [A28] şekil + doku + mRMR/SFS vs CNN, ama 4 veri seti karışık, görüntüler rastgele bölünmüş, BUS-BRA'ya ayrı sonuç yok. **Bizim farkımız (son hali):** herkese açık BUS-BRA'nın resmi hasta düzeyi foldları + mean ± std, şekil + doku öznitelikleri, fold içi özellik seçimi karşılaştırması, 4 aşamanın ayrı ayrı ölçülmesi. "İlk biz yaptık" denmez, "bildiğimiz kadarıyla" denir. Hedef (Taha, 2026-12-19): "Bizim literatürdeki değerlerle aynı veya az da olsa fark atmamız gerekiyor" (§9, karar günlüğü 2026-12-19). PDF'lerden doğrulanmış kıyaslar, kullanılabilir ve kullanılamaz cümleler: [literaturle_fark.md](reports/makale/literaturle_fark.md) (cihaz analizi özgün katkı değil, [A16] var) | literatur.md §0.3–0.4 |
| Öznitelikler (S2) | Şekil öznitelikleri öncelikli; GLCM açıları ayrı tutulur. BUS-BRA'da da doğrulandı: SVM ile şekil F1 80.5, GLCM 63.7, LBP 40.3. C25: 5 morfolojik öznitelik AUC 0.942 > 4 doku 0.897; aday şekil öznitelikleri arasında depth-to-width ratio, orientation, dışbükey zarf/elips oranları olmalı | [C11], [C12], [C21], [A24], [C25] |
| Ön işlem (S1, T6) | Kanıt zayıf; SRAD kenar korumada kötü → ham vs filtreli karşılaştırmamız boşluğu doldurur | [C6] |
| Derin sınıflandırma (T4) | ROI kırpma güçlü biçimde destekleniyor; maskeyi ek kanal yapmak katkı sağlamıyor → ana model ROI üzerinde | [A13], [A4] |
| Eşik ve raporlama | Duyarlılık testte düşebiliyor (0.90 → 0.773) → sens/spec her zaman raporlanır, eşik yalnızca validation'da (Youden) | [A4] |
| Cihaz farkı (T7) | Cihaz bazında analiz zorunlu | [A16] |
| HD95 | Piksel cinsinden (veri setinde piksel aralığı yok) | [A1] |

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
- [x] Filtreler + kontrast modülü — S1 (Semih, PR #7, 2026-12-16): `busbra.preprocessing.apply(img, method)`; median, bilateral, NLM, SRAD, CLAHE, `none` ve `+` ile zincir (ör. `srad+clahe`); ayarlar [preprocessing.yaml](configs/preprocessing.yaml). ROI kırpma T4'ten (`busbra.data.roi`).
- [x] Görsel karşılaştırma figürü [preprocessing_comparison.png](reports/figures/preprocessing_comparison.png) (2 benign + 2 malign, her biri ayrı hasta)
- [x] Ablasyon (ham / `clahe` / `srad+clahe`) — T6, 2026-12-19, 5 fold, tablo `reports/tables/t6_preprocessing/t6_summary.csv`. Segmentasyon Dice (U-Net r34, 60 epoch): ham 0.8966 ± 0.0075, clahe 0.8952 ± 0.0099, srad+clahe 0.8926 ± 0.0043. ROI ResNet-50 AUC, uzman maskesi: ham 0.9154 ± 0.0160, clahe 0.9135 ± 0.0201, srad+clahe 0.9021 ± 0.0157; DeepLabV3+ maskesi: 0.9040 / 0.9023 / 0.8928. Filtreler ortalamada hiçbir görevde artış getirmedi; srad+clahe en düşük. Anlamlılık (Wilcoxon / DeLong) T7'de ilk iş; o zamana kadar "fark var" denmez

Notlar (S1 incelemesi, 2026-12-16):
- Görüntü başına süre (BUS-BRA, CPU): median ~1 ms, bilateral ~5 ms, CLAHE ~1 ms, SRAD ~180 ms, NLM ~260 ms → T6'da filtrelenmiş görüntüler bir kez hesaplanıp önbelleğe yazılmalı.
- 20 görüntüde lezyon içi standart sapma (gürültü göstergesi) ham görüntüye göre: median ×0.85, bilateral ×0.84, NLM ×0.84, SRAD ×0.90, CLAHE ×1.81; lezyon ile 5 piksellik çevre bandı arasındaki kontrast: ×0.95 / 0.92 / 0.95 / 0.97 / 1.60 (aynı sırayla). Bu ayarlarla SRAD en hafif yumuşatıcı.
- Makale için: SRAD formülü Yu ve Acton (2002) ile aynı, ancak başlangıç gürültü düzeyi q0 homojen bir bölgeden değil tüm görüntünün (sıfır olmayan piksellerin) değişim katsayısından tahmin ediliyor ve q0(t) = q0·exp(−ρt) ile azalıyor. Yöntem bölümünde belirtilmeli.

### Faz 4 — Segmentasyon `[x] bitti (2026-12-09, commit 222a2b7)`
- [x] U-Net (ResNet34) ve DeepLabV3+ (ResNet34) 5 fold; **out-of-fold tahmin maskeleri** `data/processed/pred_masks/seg_unet_r34/`, `.../seg_deeplabv3plus_r34/` (1875 görüntü)
- [x] Tablo [aggregated_metrics.csv](reports/tables/aggregated_metrics.csv) (mean, std, %95 GA, 5 fold) + overlay figürleri [U-Net](reports/figures/seg_overlay_seg_unet_r34.png), [DeepLabV3+](reports/figures/seg_overlay_seg_deeplabv3plus_r34.png)

| Model | Dice | IoU | HD95 (px) | Dice < 0.5 | Val Dice |
|---|---|---|---|---|---|
| U-Net | 0.8974 ± 0.0067 | 0.8266 ± 0.0085 | 13.95 ± 0.95 | %1.4 (27/1875) | 0.8981 |
| DeepLabV3+ | 0.8970 ± 0.0056 | 0.8249 ± 0.0069 | 13.77 ± 0.95 | %1.2 (22/1875) | 0.8993 |

Literatürdeki resmi fold sonuçlarıyla tutarlı (A2: U-Net 0.9007 ± 0.0060, DeepLabV3+ 0.8990 ± 0.0076). Başarısız örnekler: model lezyon yerine başka bir hipoekoik yapıyı işaretliyor ya da hiç maske üretmiyor (U-Net 7, DeepLabV3+ 6 görüntüde Dice = 0); 13 görüntü iki modelde de başarısız. Başarısızların malign oranı tüm veriden yüksek (U-Net 0.48, DeepLabV3+ 0.41; tümü 0.32), küçük sayı. İki model arası anlamlılık testi T7'de (Wilcoxon).

Notlar: (1) T6 için — segmentasyon eğitim kodu (`busbra.train`) şu an yalnızca `data.preprocessing: none` kabul ediyor, başka değerde hata veriyor; S1 filtreleri T6'da buraya bağlanmalı. (T6'da bağlandı: `data.preprocessing` S3 önbelleğinden okunur.) (2) Makale için — cosine öğrenme hızı 100 epoch'a göre ayarlı, erken durdurma ~40. epoch'ta bitirdiği için öğrenme hızı neredeyse hiç azalmadı (sonuçları geçersiz kılmaz; hakem sorarsa bilinmeli).

### Faz 5 — Özellik çıkarımı
- [x] El yapımı öznitelikler — S2 (Semih, PR #8, 2026-12-16; Rua'nın koduna eklendi): uzman maskesiyle 1875 × 144 öznitelik (şekil 24, yoğunluk 10, GLCM 48, LBP 28, lezyon çevresi 31, akustik 3); eksik/sonsuz/sabit sütun yok. Ayarlar [handcrafted.yaml](configs/handcrafted.yaml); tablonun yanına ayar + commit kaydı (`.json`) yazılır. Uzman tablosu temiz commit'ten (`f365d6f`, sha256 `dd70be67…`). DeepLabV3+ tahmin maskeli tablo T5'te (2026-12-17): `handcrafted_pred_seg_deeplabv3plus_r34.parquet` (commit `80ee04a`, temiz ağaç, sha256 `4bfc7af1…`), `--mask-source pred:seg_deeplabv3plus_r34`; her görüntünün maskesi kendi test foldunun modelinden
  - Makale için GLCM açı tanımı: Haralick (1973) — 45° görüntüde sağ-yukarı köşegen, köşegende `d` mesafesi `d` satır + `d` sütun. skimage `graycomatrix` 45°/135°'yi ters adlandırır ve 2 piksellik köşegeni 1 piksele yuvarlar (doğrulandı: 0° ve 90° birebir aynı, köşegenler bu iki fark kadar farklı).
  - 3 uzman maskesi iki parçalı: alan/doluluk gibi öznitelikler iki parçayı, radyal/Fourier kontur öznitelikleri yalnızca büyük parçayı kullanır (1875'te 3, etkisi ihmal edilebilir).
  - T5 tahmin maskeli kısım için: boş tahmin maskesinde çıkarım hata verir, tek piksellik maske anlamsız değerler üretir (uzman maskelerinin en küçüğü 511 piksel). T5'te kontrol edildi: DeepLabV3+ maskelerinde boş yok, hepsi tek parça, en küçüğü 620 piksel; özel işlem gerekmedi. Lezyon yerine başka yapıyı çizen 6 maske (Dice = 0) olduğu gibi kullanıldı (tam otomatik senaryo).
- [x] Derin öznitelikler (ROI) — T5 (2026-12-15, commit 34fb414; koşular temiz ağaçta)
  - Öznitelik: dondurulmuş ImageNet `resnet50.tv_in1k` (eğitim yok), T4'ün ROI kırpması (%20 pay, 256 letterbox), GAP → 2048 boyut; TF32 kapalı, aynı tablo yeniden çıkarılınca bit düzeyinde aynı. Tablolar `data/processed/features/cnn_r50in1k_{expert,pred_seg_deeplabv3plus_r34}.parquet`.
  - Sınıflandırma: Faz 6 matrisi (aşağıda) uzman tablosunda; her foldda yalnızca o foldun validation AUC'siyle seçilen yapılandırma tahmin maskesi tablosunda yeniden eğitildi (5 koşu). Tablolar [uzman](reports/tables/cnn_r50in1k_expert/fold_selection_summary.csv), [tahmin maskesi](reports/tables/cnn_r50in1k_pred_seg_deeplabv3plus_r34/fold_selection_summary.csv).
- [x] Öznitelik sözlüğü (ad, grup, formül) → [handcrafted_feature_dictionary.csv](reports/tables/handcrafted_feature_dictionary.csv); makalenin denklemleri buradan

T5 sonuçları (CNN öznitelikleri, fold başına seçim, 5 fold):

| ROI | AUC (%95 GA) | Duyarlılık (%95 GA) | Özgüllük (%95 GA) | Dengeli doğ. | F1 |
|---|---|---|---|---|---|
| Uzman maskesi (oracle) | 0.874 ± 0.032 (0.834–0.914) | 0.762 ± 0.070 (0.676–0.849) | 0.805 ± 0.069 (0.719–0.891) | 0.784 ± 0.032 | 0.703 ± 0.040 |
| DeepLabV3+ maskesi | 0.869 ± 0.034 (0.827–0.911) | 0.792 ± 0.111 (0.654–0.930) | 0.769 ± 0.111 (0.630–0.907) | 0.780 ± 0.042 | 0.697 ± 0.054 |

Fold başına seçilen yapılandırma (validation AUC): f1 LASSO-tümü + XGBoost (0.901), f2 seçimsiz + SVM (0.920), f3 seçimsiz + XGBoost (0.895), f4 LASSO-tümü + XGBoost (0.905), f5 seçimsiz + SVM (0.927). Hiçbir foldda k = 5/10 seçilmedi; LASSO-tümü 2048 öznitelikten 912–997'sini tutuyor. T4 bağlamı: uçtan uca, bu veride ince ayarlı ResNet-50 ROI'de 0.915 / 0.904 (uzman / tahmin maskesi); dondurulmuş ImageNet öznitelikleri + klasik sınıflandırıcı ~0.04 geride (senaryo farkı: T5'te ağ bu veride eğitilmedi). Uzman → tahmin maskesi düşüşü T5'te −0.005, T4'te −0.011. Anlamlılık T7'de (DeLong, hasta düzeyinde). **El yapımı öznitelik sonuçları aşağıda; anlamlılık T7'de.**

Notlar (makale/T7 için):
- Uzman maskesi satırı oracle senaryodur (gerçek kullanımda uzman maskesi yok); gerçekçi senaryo DeepLabV3+ satırı.
- [feature_selection_validation_ranking.csv](reports/tables/cnn_r50in1k_expert/feature_selection_validation_ranking.csv) yalnızca betimseldir. Foldların validation AUC ortalamasıyla seçim sızıntılıdır: fold k'nın validation görüntüleri başka foldların testinde (toplam 855/1875). Bu yüzden seçim her foldda yalnızca o foldun validation AUC'siyle yapılır (proje kuralı; T7'de el yapımı için de).
- Tahmin maskesi `fold_selection.csv` dosyasındaki `validation_auc` tahmin maskesi koşularınındır, seçim temeli değildir (seçim uzman koşularından).
- LASSO (saga, `max_iter: 2000`, Rua'nın ayarı) tam yakınsamıyor (fold 1'de doğrulandı: 2000/2000 iterasyon). Seçim yaklaşık L1 çözümüdür; her foldda ve her sınıflandırıcıda aynı öznitelikler seçildi, sızıntı yok. Aynı ayar el yapımı koşularında da geçerli.
- T3 sınırlılığı: T5'te kullanılan DeepLabV3+ maskeleri T3'te foldların ortalama validation Dice'ıyla seçildi; bu kural sonradan sızıntılı bulundu. İki modelin test Dice'ı neredeyse aynı (0.8974 / 0.8970), etkisi ihmal edilebilir; yeniden seçim yapılmadı.

T5 sonuçları (el yapımı öznitelikler, fold başına seçim, 5 fold):

| Maske | AUC (%95 GA) | Duyarlılık (%95 GA) | Özgüllük (%95 GA) | Dengeli doğ. | F1 |
|---|---|---|---|---|---|
| Uzman maskesi (oracle) | 0.928 ± 0.032 (0.889–0.968) | 0.842 ± 0.100 (0.718–0.967) | 0.881 ± 0.057 (0.810–0.951) | 0.862 ± 0.046 | 0.804 ± 0.060 |
| DeepLabV3+ maskesi | 0.873 ± 0.036 (0.828–0.917) | 0.795 ± 0.084 (0.690–0.899) | 0.793 ± 0.026 (0.761–0.824) | 0.794 ± 0.041 | 0.712 ± 0.047 |

Fold başına seçilen yapılandırma (validation AUC): f1 LASSO k = 10 + lojistik regresyon (0.949), f2 RFE k = 10 + lojistik regresyon (0.965), f3 mRMR k = 10 + random forest (0.928), f4 LASSO-tümü + XGBoost (0.961), f5 seçimsiz + lojistik regresyon (0.912). CNN'den farklı olarak üç foldda k = 10 seçildi; LASSO-tümü 144 öznitelikten 66–78'ini tutuyor. Tablolar [uzman](reports/tables/handcrafted_expert/fold_selection_summary.csv), [tahmin maskesi](reports/tables/handcrafted_pred_seg_deeplabv3plus_r34/fold_selection_summary.csv); koşular `outputs/t5_hc_expert` (400) ve `outputs/t5_hc_pred` (5), commit `80ee04a`, temiz ağaç. Bağlam: CNN öznitelikleri 0.874 / 0.869, T4 uçtan uca ResNet-50 ROI 0.915 / 0.904 (uzman / tahmin maskesi). Uzman maskesiyle el yapımı sayısal olarak en yüksek; tahmin maskesine geçişte düşüş el yapımında −0.056, CNN'de −0.005, T4'te −0.011 (araştırma sorusu 5). Olası açıklama: el yapımında şekil öznitelikleri doğrudan maskeden ölçülüyor, CNN ve T4'te maske yalnızca kırpma kutusunu belirliyor. Farkların anlamlılığı T7'de (DeLong, hasta düzeyinde).

Notlar (el yapımı, makale/T7 için):
- Uzman maskesi satırı oracle senaryodur; gerçekçi senaryo DeepLabV3+ satırı. [Validation sıralaması](reports/tables/handcrafted_expert/feature_selection_validation_ranking.csv) yalnızca betimseldir (gerekçe CNN notunda). Rua'nın [expert_rua](reports/tables/expert_rua/) ara tablolarının (R1/R2 ilk koşuları, commit `76d8402`) yerini bu tablolar aldı; dosyalar silinmedi.
- Seçilen yapılandırmanın validation AUC'si iki foldda 0.95'in üstünde (f2 0.965, f4 0.961), bu yüzden sızıntı kontrolü yapıldı: tabloda `ID` dışında yalnızca 144 öznitelik var (etiket, fold, hasta, BI-RADS ya da cihaz sütunu yok) ve iki koşunun girdisi tam bu 144 öznitelik; ölçekleme, seçim ve sınıflandırıcı eğitim kısmında hasta gruplu iç CV'li pipeline içinde fit ediliyor, validation ve test yalnızca skorlanıyor. Sızıntı bulunmadı. Yüksek değerin olası nedenleri: validation kümesi küçük (~220 görüntü) ve 80 yapılandırmanın en yükseği seçiliyor (iyimser seçim); bu iki foldun test AUC'si 0.952 ve 0.887.
- İkinci derece etki (sınırlılık): tahmin maskeli tabloda fold j'nin eğitim görüntülerinin maskeleri, fold j'nin test görüntülerinin maskelerini (sınıf etiketlerini değil) eğitimde görmüş segmentasyon modellerinden gelir. CNN'de maske yalnızca kırpma kutusunu belirliyordu; burada şekil özniteliklerini doğrudan belirlediği için CNN'deki gerekçe aynen taşınmaz. Etki etiket bilgisi taşımaz; makalede sınırlılık olarak yazılır.
- LASSO yakınsaması (fold 1 eğitim verisi, 1281 görüntü): saga hem uzman hem tahmin maskeli tabloda 2000/2000 iterasyonda durdu, yani tam yakınsamadı; seçim CNN'deki gibi yaklaşık L1 çözümüdür. Tahmin maskesi koşularında görülen 23 `ConvergenceWarning` (f1 ve f4, ikisi de LASSO) bunun görünen hali.
- Uyarılar ve `mrmr`: `mrmr` paketi içe aktarılınca (`mrmr/main.py`) `warnings.filterwarnings("ignore")` ile süreçteki bütün uyarıları kapatıyor. Uzman matrisinde mRMR koşuları LASSO'dan önce geldiği için ilk mRMR koşusundan sonra log'a hiç uyarı düşmedi (doğrulandı); tahmin maskesi koşularında her fold ayrı süreç olduğu için uyarılar göründü. Sonuçları değiştirmez, ama `mrmr`'yi içe aktaran bir süreçte log'da uyarı olmaması "uyarı yok" demek değildir. Düzeltme önerisi: `classical/selection.py`'deki içe aktarma `warnings.catch_warnings()` içine alınır.

### Faz 6 — Özellik seçimi + klasik sınıflandırma
- [x] Nested CV pipeline (scaler → seçim → sınıflandırıcı)
- [x] Seçim yöntemleri × k × sınıflandırıcı deney matrisi
- [x] Kararlılık tablosu, en iyi konfigürasyon
- **CNN tablosunda tam matris bitti (T5, 2026-12-15):** 16 seçim durumu (7 yöntem × k = 5/10, LASSO-tümü, seçimsiz) × 5 sınıflandırıcı × 5 fold = 400 koşu (`outputs/t5_cnn_expert`), config [feature_selection_cnn.yaml](configs/feature_selection_cnn.yaml) (Rua'nınkinden farkı: öznitelik tablosu, `n_jobs: 8`, RFE adımı 0.1). Tablolar: [karşılaştırma](reports/tables/cnn_r50in1k_expert/feature_selection_comparison.csv), [fold başına seçim](reports/tables/cnn_r50in1k_expert/fold_selection.csv); kararlılık CSV'si büyük olduğu için git'te yok (`summarize_feature_selection.py` ile yeniden üretilir). El yapımı matrisi aşağıda.
  - Betimsel (test AUC; 5 fold ve 5 sınıflandırıcı ortalaması; seçimde kullanılmadı): seçimsiz 0.861, LASSO-tümü 0.861. k = 10'da ANOVA, MI, mRMR, RF önemi ve PCA 0.832–0.843, k = 5'te 0.811–0.832. RFE ve LASSO k = 5/10'da 0.675–0.749. Yani 2048 yerine 10 öznitelikle kayıp ~0.02–0.03. RFE/LASSO'nun küçük k'da düşük kalmasının olası nedenleri (ayrıştırılmadı): ilişkili çok sayıda öznitelikte doğrusal ağırlıklar dağılır; RFE adımı kaba (her turda 204, 212'den k'ya bir-iki turda iniliyor); LASSO tam yakınsamadı (Faz 5 notu).
- **El yapımı tabloda tam matris bitti (T5, 2026-12-17):** 400 koşu (16 seçim durumu × 5 sınıflandırıcı × 5 fold, `outputs/t5_hc_expert`), config [feature_selection_handcrafted.yaml](configs/feature_selection_handcrafted.yaml) (CNN config'inin kopyası, tek fark öznitelik tablosu; `tests/test_selection_configs.py` doğrular). Tablolar: [karşılaştırma](reports/tables/handcrafted_expert/feature_selection_comparison.csv), [fold başına seçim](reports/tables/handcrafted_expert/fold_selection.csv), [kararlılık](reports/tables/handcrafted_expert/feature_selection_stability.csv) (11520 satır; öznitelik adları anlamlı olduğu için git'te).
  - Betimsel (test AUC; 5 fold ve 5 sınıflandırıcı ortalaması; seçimde kullanılmadı): seçimsiz 0.927, LASSO-tümü 0.925. k = 10'da 0.905–0.918 (RFE 0.918, PCA 0.917, mRMR 0.915, ANOVA 0.907, RF önemi 0.906, LASSO 0.906, MI 0.905), k = 5'te 0.882–0.914 (PCA 0.914, RFE 0.913, mRMR 0.905, MI 0.897, ANOVA 0.897, RF önemi 0.894, LASSO 0.882). Yani 144 yerine 10 öznitelikle kayıp ~0.01–0.02 (CNN'de 2048 → 10 ile ~0.02–0.03). RFE burada k = 5/10'da en iyiler arasında (her turda 14 öznitelik eleniyor); CNN'de en düşüklerdendi.
  - En sık seçilen öznitelikler (kararlılık tablosu, betimsel): seçim sınıflandırıcıdan bağımsız olduğu için her yöntem × fold bir kez sayıldı; PCA hariç (bileşenler tüm özniteliklerden kurulur). k = 10'da 6 yöntemin 30 seçiminde `shape_solidity`, `shape_perimeter_to_convex_perimeter` ve Fourier kontur katsayıları `shape_fourier_6`, `_8`, `_9`, `_10`, `_11` 20/30 (ANOVA, MI, mRMR ve RF önemi her foldda seçti, RFE ve LASSO hiç seçmedi); `shape_depth_width_ratio` 17/30, `shape_circularity` ve `shape_fourier_7` 15/30. İlk 10'un hepsi şekil özniteliği; literatürdeki "şekil en güçlü grup" bulgusuyla uyumlu [C11, C12, C21, A24].

### Faz 7 — Derin sınıflandırma `[x] bitti (2026-12-10, commit 72aabca)` — çok görevli model §7.2'de
- [x] ResNet-50 (`resnet50.tv_in1k`) tüm görüntü vs ROI (uzman maskesi kutusu + %20 pay), 5 fold; ROI modeli ayrıca DeepLabV3+ tahmin maskesi ROI'siyle test edildi (yeniden eğitim yok, eşik aynı koşuldaki validation'dan)
- [x] Görüntü başına test tahminleri `data/processed/predictions/cls_r50_{full,roi,roi_predmask}/fold_N.csv` (T7 için), tablo [aggregated_metrics.csv](reports/tables/aggregated_metrics.csv), Grad-CAM figürleri [tüm görüntü](reports/figures/gradcam_cls_r50_full.png), [ROI](reports/figures/gradcam_cls_r50_roi.png), [ROI + tahmin maskesi](reports/figures/gradcam_cls_r50_roi_predmask.png)
- Not: T4 değerlendirmesinde PyTorch varsayılanı gereği cuDNN konvolüsyonlarına TF32 izni açıktı (autocast yok); hangi konvolüsyonların gerçekten TF32 çekirdeğiyle koştuğu kayıtlı değil. T5 çıkarımında TF32 kapalı.

| Model | AUC | Duyarlılık | Özgüllük | Dengeli doğ. | F1 | Val AUC |
|---|---|---|---|---|---|---|
| Tüm görüntü | 0.898 ± 0.025 | 0.797 ± 0.116 | 0.825 ± 0.127 | 0.811 ± 0.036 | 0.740 ± 0.053 | 0.929 |
| ROI (uzman maskesi) | 0.915 ± 0.016 | 0.812 ± 0.060 | 0.863 ± 0.038 | 0.838 ± 0.019 | 0.774 ± 0.021 | 0.937 |
| ROI (DeepLabV3+ maskesi) | 0.904 ± 0.020 | 0.802 ± 0.074 | 0.821 ± 0.065 | 0.812 ± 0.020 | 0.738 ± 0.024 | 0.937 |

Literatürle: tüm görüntü A3 resmi foldlarda 0.865 ± 0.025 → bizimki 0.898; ROI hedefi 0.90–0.92 içinde. Uzman → tahmin maskesi geçişinde AUC 0.915 → 0.904 (−0.011); literatürde 0.903 → 0.849 (−0.054) [A4]. Boş tahmin maskesi yok. **Raporlama notu (makale):** ana ölçüt AUC (eşikten bağımsız). Tüm görüntü modelinde Youden eşiği foldlar arasında 0.002–0.97, duyarlılık 0.67–0.91, özgüllük 0.66–0.92 arasında oynuyor: model aşırı emin skorlar üretiyor (eğitim kaybı ~0.02) ve eşik 218 validation görüntüsünden seçiliyor. ROI modelinde eşik 0.37–0.67. Duyarlılık/özgüllük fold aralığıyla ve bu açıklamayla verilir; test sonuçları görüldükten sonra yöntem değiştirilmedi (kural 3). Havuzlanmış AUC (tüm test görüntüleri tek seferde): 0.884 / 0.908 / 0.897; hasta düzeyinde (görüntü skorlarının ortalaması, 1064 hasta): 0.889 / 0.915 / 0.907. Ön bakış, cihaz başına AUC (tüm görüntü / ROI): GE Logiq 5 0.897 / 0.935, GE Logiq 7 0.879 / 0.883, Toshiba (139 görüntü) 0.830 / 0.887, U-Systems (25) 0.844 / 0.922 — asıl analiz T7'de güven aralıklarıyla.

Grad-CAM (nitel, deney başına 8 örnek, her hastadan en fazla 1 görüntü): ROI modellerinde ısı haritası lezyonda ya da hemen çevresinde (kenar, bazı örneklerde lezyon arkasındaki akustik bölge). **Tüm görüntü modelinde bir kaçırılan malign örnekte (FN, `bus_0258-r`) ısı haritası lezyona değil, ekrandaki yazının ("MAMA DIREITA QSE") bulunduğu alt bölgeye odaklanıyor** (Grad-CAM son katmanda 8×8 ızgara, bir hücre ≈ 32 piksel; yazının kendisi mi, altındaki doku mu ayrılamaz) — tüm görüntüde modelin lezyon dışı işaretlerden etkilenebildiğinin örneği; ROI kırpmanın gerekçelerinden biri. Kumpas işaretleri lezyon sınırında olduğundan etkileri bu figürlerle ayrılamaz. Farkların anlamlılığı T7'de (DeLong, hasta düzeyinde). Deneme koşuları (fold 1, yalnızca validation) tabloya girmez; ayar değişikliği yapılmadı.

### Faz 8 — Analiz ve karşılaştırma `[x] bitti (2026-12-20, T7)`
- [x] Ana karşılaştırma tablosu (`reports/tables/t7_analysis/main_table.csv`: aşama başına satır, test ortalaması ± std + %95 GA, literatür sütunu kural A ile; öznitelik seçimi ve sınıflandırıcı satırlarında temsilci her foldun kendi validation'ıyla), ROC ve confusion matrix (`reports/figures/t7_roc`, `t7_confusion_matrix`), istatistik testleri (`stat_tests.csv`), BI-RADS alt grupları (`birads_metrics.csv`, yalnızca gruplama), eşik analizi (`threshold_analysis.csv`)
- [x] **Cihaz bazında analiz (zorunlu):** `device_metrics.csv` (duyarlılık, özgüllük, malign kaçırma oranı, Wilson %95 aralığı; 3 model), `seg_device.csv` (önerilen segmentasyonun cihaz başına Dice), figür `t7_device`. Literatürde cihaz-dışarıda-bırak senaryosunda konformal tahmin kümesinin malign kaçırma oranı Toshiba'da 0.244, GE'de 0.002–0.004 [A16] (normal modelin hata oranı değil); bizimki aynı foldlarda cihaz başına sonuç, [A16]'ya atıfla
- [x] Akış şeması figürü (`reports/figures/t7_akis_semasi`, 2026-12-20)
- [x] Hata analizi figürü (`reports/figures/t7_hata_analizi`, örnekler önceden sabit kuralla seçildi; 2026-12-20)
- Sonuçların özeti ve makalede kullanılacak cümleler: [t7_tablo_figur_notu.md](reports/makale/t7_tablo_figur_notu.md)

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
1. **Deneme:** Derin modeller yalnızca **fold 1**'de eğitilir → model ve ayar seçimi **yalnızca validation sonucuna göre** (`--trial`: test foldu hiç değerlendirilmez, çünkü fold 1'in testi kesin sonuca girer). Bu sayılar makaleye girmez.
2. **Kesin sonuç:** Seçilen modeller (2 segmentasyon + 1 derin sınıflandırma) **5 fold** koşar → makaledeki sayılar (mean ± std).
3. **Klasik yöntemler** her zaman 5 fold (dakikalar sürer).

### 7.2 Zaman kalırsa (öncelik sırasıyla)

1. [ ] Denemede elenen derin modelleri de 5 fold koşmak (karşılaştırma tablosu büyür)
2. [ ] Klasik segmentasyon (Otsu/watershed) — derin modellerle kıyas için (2026-12-08'de zorunlu listeden çıkarıldı: segmentasyon ayrı notlanmıyor, maskeleri sonraki aşamalarda kullanılmayacak)
3. [ ] Cetvel / + işareti / yazı temizleme (inpainting) ve "temiz vs ham" ablasyonu
4. [ ] Attention U-Net; çok görevli (segmentasyon + sınıflandırma) model
5. [ ] Grad-CAM / SHAP, BI-RADS alt grup analizi (cihaz analizi artık T7'de zorunlu)
6. [ ] Gradio demo

### 7.3 Genel öncelik

**Zorunlu (notlanan):** 4 aşamanın her biri en az iki yöntemin karşılaştırmasıyla; segmentasyon (U-Net vs DeepLabV3+; klasik segmentasyon §7.2'de); klasik ML vs CNN karşılaştırması; confusion matrix + ROC + metrik tabloları; makale.
**İyi olur:** Çok görevli model, ön-işlem ablasyonunun tamamı, SHAP/Grad-CAM, BI-RADS alt grup analizi, istatistik testleri.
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
- [x] Literatürle ilişki: Taha (2026-12-18): "Hoca koymadı ama literatürden farkımızın olmasını göstermemizi istedi yani." Taha (2026-12-19): "Bizim literatürdeki değerlerle aynı veya az da olsa fark atmamız gerekiyor." (Bu satırda önce "hoca geçmeyi şart koşmadı" yazıyordu; o Claude'un yorumuydu, Taha öyle söylemedi, 2026-12-19'da düzeltildi.)
- [~] **Teslim:** Pazartesi 21 Aralık 2026 (Taha, 2026-12-19); saat bilinmiyor. Sunum olup olmadığı bilinmiyor
- [x] Makale dosya formatı ve biçimi: Taha halledecek (2026-12-19)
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
| 2026-12-08 | Literatür sonucu: S2'de şekil öznitelikleri öncelikli ve GLCM açıları ayrı; cihaz bazında analiz zorunlu (T7) | Şekil en güçlü grup [C11, C12, C21, A24]; cihaz kayması belirgin [A16] |
| 2026-12-08 | Literatür kapandı: A1 sayıları PDF'le teyit edildi, A28 eklendi, katkı iddiası son haline geldi | A1'in sınıflandırma temel modeli uzman maskesi + dikey yansıtma kullanıyor → bizim sonuçlarla kıyas bu farkla yazılır |
| 2026-12-08 | T3 modelleri: U-Net ve DeepLabV3+ (ResNet34, ImageNet); klasik segmentasyon §7.2'ye | §7.1 aşama başına 2 yöntem; transfer öğrenme literatürde standart |
| 2026-12-09 | T5 tahmin maskeleri **DeepLabV3+** (`pred_seg_deeplabv3plus_r34`) | Önceden belirlenen kural: ortalama val Dice (0.8993 vs 0.8981). Test Dice'ları pratikte aynı (0.8970 vs 0.8974) |
| 2026-12-09 | Sonuç tablolarında %95 GA t-dağılımıyla (5 fold, 4 sd); `_trial` koşuları tabloya girmez | CLAUDE.md kural 5; deneme koşuları test foldunu görmez |
| 2026-12-10 | S2: Semih, Rua'nın `features/handcrafted.py`'sini temel alıp genişletir (GLCM yön başına, parametreler config'e, Fourier/radyal uzunluk/kenar pürüzlülüğü); R1/R2 kesin koşuları S2 tablosuyla | Semih S2'ye başlamamıştı; Rua'nın kodu incelendi ve birleştirildi (PR #3) |
| 2026-12-10 | T4: ResNet-50 `tv_in1k`, tek logit, `BCEWithLogitsLoss(pos_weight = eğitim foldu benign/malign)`; erken durdurma validation AUC; eşik Youden (validation, her senaryo kendi koşulunda) | Literatürdeki ResNet-50 sonuçlarıyla kıyas; test foldu seçime karışmaz |
| 2026-12-10 | T4 ROI: uzman maskesi kutusu + %20 pay, eğitimde kutu oynatma; ROI modeli DeepLabV3+ tahmin maskesiyle ayrıca test edilir (`cls_r50_roi_predmask`); tahmin-maskesi validation ROI'leri out-of-fold maskelerden | Makalenin özgün katkısı: kendi segmentasyonumuzun sınıflandırmaya etkisi resmi foldlarda |
| 2026-12-10 | T4 ayarları fold 1 deneme koşusundan sonra değiştirilmedi | İki model de hedefin üstünde (val AUC 0.935 / 0.927), ayar gerektiren işaret yok. Not: fold 1 validation hastaları fold 2–5'te test hastası; ayar değişmediği için seçim etkisi yok |
| 2026-12-14 | T5: CNN öznitelikleri **dondurulmuş ImageNet ResNet-50** (`resnet50.tv_in1k`, eğitim yok), ROI üzerinde, tek tablo; eski sözleşme (T4 ince ayarlı 5 modelin out-of-fold çıktıları) kaldırıldı | Eski sözleşme geçersizdi: satırlar 5 ayrı modelden geldiği için öznitelik uzayları farklı; ayrıca fold k testinde eğitim satırları, fold k test görüntülerini etiketleriyle görmüş modellerden geliyordu (dolaylı sızıntı). Dondurulmuş model etiket görmez, tek uzay verir, PLAN §4.3 ile aynıdır |
| 2026-12-14 | **Fold başına seçim kuralı (proje geneli; T7'de el yapımı ve birleşik tablolar için de geçerli):** her test foldu j için yapılandırma yalnızca fold j'nin kendi `validation_auc`'siyle seçilir; eşitlikte küçük k, sonra config sırası. Manşet sonuç: seçilen yapılandırmaların kendi test foldlarındaki metrikleri | 5 foldun validation ortalamasıyla seçmek CLAUDE.md kural 3'ü ihlal eder: her test foldunun %41–50'si başka foldun validation'ında (855/1875 görüntü) |
| 2026-12-14 | T5 tahmin maskesi senaryosu: tahmin maskesi tablosunda **yeniden fit**; fold j'de kullanılan yapılandırma fold j'nin uzman tablosu validation'ında seçilendir (5 koşu) | Tam otomatik sistem senaryosu; yöntem seçimine tahmin maskesi testi karışmaz. T4 `cls_r50_roi_predmask`'tan farkı: orada model uzman maskesiyle eğitilip yalnızca test tahmin maskesiyle yapıldı; makalede ayrı adlarla yazılır, sayılar doğrudan kıyaslanmaz |
| 2026-12-17 | S1 (PR #7) ve S2 (PR #8) incelemeden sonra Semih'e geri gönderilmeden birleştirildi; küçük düzeltmeler Taha'nın `taha/s1-s2-duzeltme` branch'inde (GLCM seviye kontrolü, ayarların kısmen değiştirilebilmesi, tablo yanında ayar/commit kaydı, sözlüğün yalnızca varsayılan çalıştırmada güncellenmesi, figürde hasta başına tek görüntü, README) | İkisinde de sonucu değiştiren hata yoktu (iki bağımsız inceleme + gerçek veride çalıştırma); düzeltmeler mevcut ayarlarla tablo değerlerini değiştirmiyor (bit düzeyinde aynı). Kritik yol beklemedi |
| 2026-12-17 | T5 el yapımı öznitelikler, yaklaşım A: seçim config'i [feature_selection_handcrafted.yaml](configs/feature_selection_handcrafted.yaml) CNN config'inin kopyası, tek fark öznitelik tablosu (RFE adımı 0.1 = 144'te 14, `n_jobs: 8`); tahmin maskeli tablo `--mask-source pred:seg_deeplabv3plus_r34` ile, her görüntünün maskesi kendi test foldunun modelinden; Dice = 0 olan 6 maske olduğu gibi kullanılır | El yapımı ile CNN sonuçları arasındaki tek fark öznitelik tablosu olsun (öznitelik çıkarımı aşamasının adil karşılaştırması). Elenenler: B (Rua'nın ayarları, RFE turda 1 öznitelik), C (Rua'nın config'i değiştirilmeden; `n_jobs: 1`, 5–7 saat). 17 Aralık süre ölçümü koşuları (fold 1, lojistik regresyon, k = 10; RFE `step: 1`, yani yaklaşım B'nin ayarı) fold 1 test AUC'lerini ekrana yazdı; karar bu sayılara değil CNN ile aynı hattı kullanmaya dayanıyor; koşular silindi ve hiçbir yerde kullanılmadı |
| 2026-12-18 | Literatür kıyası cümle kuralı: d = bizim 5 fold ortalaması − literatür ortalaması, s = bizim foldlar arası std; d ≥ s "daha yüksek", \|d\| < s "aynı seviye", d ≤ −s "daha düşük" ([literaturle_fark.md](reports/makale/literaturle_fark.md)) | Başka çalışmaların tahminleri yok, istatistik test yapılamaz; kural sonuçlardan önce sabitlendi ki kelime seçimi sonuca göre yapılmasın. Taha A seçeneğini seçti (B: yalnızca ortalamaya bakmak, elendi) |
| 2026-12-18 | Rua ve Semih'e ikinci tur işler: R3 cihaz/BI-RADS alt grup analizi (#12), R4 istatistik testleri (#13), S3 filtrelenmiş görüntü önbelleği (#14), S4 S1/S2 yöntem notu (#15); her iş ayrı branch ve PR, ayrıntılar GitHub issue'larında | Ekip boşta kalmasın; işler Taha'nın yolunu tıkamıyor ve T6/T7'nin tasarımı ne olursa olsun gereken parçalar (dosya yeri, adlar gibi ayrıntılar PR incelemesinde netleşir) |
| 2026-12-19 | **Hedef ve bitti tanımı.** Taha: "Bizim literatürdeki değerlerle aynı veya az da olsa fark atmamız gerekiyor." Ölçülebilir hali: resmi 5 foldu kullanan her literatür kıyasında cümle kuralına göre "aynı seviye" ya da "daha yüksek"; T6, T7 ve makale sayıları teslimden önce hazır. Cümle kuralı yalnızca resmi 5 fold kıyaslarına uygulanır; farklı düzendekiler ([A4], [A24], [A26], [A28]) yalnızca betimsel yazılır | Şu an sınıflandırmada hedef karşılanıyor ([A3]: tüm görüntü ve tam otomatik hat "daha yüksek"; [A1]: aynı seviye); açık yalnızca segmentasyonda, [A2]'nin CMT-BUSNet (0.9037) ve nnU-Net (0.9108) sonuçları karşısında. Not: 2026-12-18'de "Makalenin katkısı" satırına ve §9'a "hoca geçmeyi şart koşmadı" yazılmıştı; Claude'un yorumuydu, Taha öyle söylemedi, düzeltildi |
| 2026-12-19 | **Kalan süre planı (A').** Sıra: T6 kodu → T6 GPU koşusu ayrı git worktree'de arka planda (temiz commit kuralı bozulmasın) + bu sırada segmentasyon ortalaması (validation) ve T7 çekirdeği → Pazar sabahı birleştirme. Saat kapısı yok (Taha, 2026-12-19: "eğiteceksek eğitelim"); öncelik sırası geçerli, segmentasyon yeniden eğitimi GPU'da hemen başlar (aşağıdaki satır). Kapsam dışı: yeni segmentasyon/CNN mimarileri (U-Net++, 384 giriş, ConvNeXt, EfficientNet, nnU-Net), sıkıştırarak boyutlandırma ablasyonu ([A24] Tablo 1'e atıf: ROI'de oran korumadan 0.88 → koruyarak 0.93), `srad+clahe` dışındaki filtreler, birden fazla seed, demo | Teslim Pazartesi; Yol 2 tasarımının tamamı (~5–7 saat GPU + kod) yetişmez. Ön işlem aşaması notlanıyor ve şu an yalnızca figürü var, bu yüzden T6 önce. İki bağımsız inceleme (critical-review, red-team) ve yol haritası sonrası; Taha onayladı. Ayrıntı: `docs/superpowers/specs/2026-12-18-yol2-literatur-fark-design.md` başındaki A' bölümü (yerel) |
| 2026-12-19 | **T6 kolları: ham / `clahe` / `srad+clahe`** (SRAD speckle azaltma, CLAHE kontrast); U-Net r34 (yeni öğrenme hızı programı) ve ROI ResNet-50, 5 fold, mevcut ayarlar; koşular ikinci ayrı klasörden (`C:/busbra_run_t6`); yorum kuralı p < 0.05 (Wilcoxon / DeLong hasta düzeyi), tek seed notuyla. `clahe` kolu critical-review sonrası eklendi (Taha onayladı): SRAD'ın katkısını CLAHE'den ayırır ve aşamada iki gerçek yöntem olur. T6 sonucu sonraki adımlara girmez (onlar ham görüntüyle kalır). Sınıflandırmanın ham kolu mevcut T4 `cls_r50_roi` koşusudur: T4 commit'inden (72aabca) bu yana eğitim tarifi değişmedi (`git diff 72aabca`: yalnızca ön işlem okuma yolu ve eğitimde kullanılmayan `write_feature_provenance`). Ayrıntı T6 tasarımında | §7.1 "kontrast + gürültü azaltma" protokolü; klasik kullanım önce despeckle sonra CLAHE (S4 notu); S3 önbelleği bu filtre için yazıldı |
| 2026-12-19 | **Birleştirme tanımı (koşudan önce sabit):** iki senaryo. Uzman: `cls_r50_roi` + uzman maskeli el yapımı (T5 fold başına seçilmiş yapılandırma). Tam otomatik: `cls_r50_roi_predmask` + DeepLabV3+ maskeli el yapımı (T5 ile aynı maskeler). TTA yok. CNN tarafı logit, el yapımı tarafı sınıflandırıcı skoru; her biri fold j'nin validation skorlarının ortalama/std'siyle z-skor (etiket kullanılmaz), eşit ağırlıkla ortalama, eşik validation'da Youden. CNN skorları `best.pt`'den validation + test birlikte yeniden çıkarılır; kayıtlı test skorlarıyla en büyük fark ≤ 1e-3 olmalı, el yapımı yeniden fit T5 test skorlarını tekrar üretmeli. Ana ölçüt AUC. Sonuç ne çıkarsa çıksın raporlanır; sonuçtan sonra yeni varyant denenmez | Yeni eğitim yok; sayılar sonuçtan önce sabit (test seçimde kullanılmaz). Tam otomatik senaryo segmentasyon ortalamasının maskelerini değil T5'teki DeepLabV3+ maskelerini kullanır (Claude'un kararı: yeni öznitelik çıkarımı ve süre gerektirmez, T4/T5 ile doğrudan karşılaştırılır) |
| 2026-12-19 | **Segmentasyon yeniden eğitimi (koşulsuz) + ortalama.** (1) U-Net r34 ve DeepLabV3+ r34 düzeltilmiş öğrenme hızı programıyla yeniden eğitilir: [seg_unet_cos60.yaml](configs/seg_unet_cos60.yaml), [seg_deeplabv3plus_cos60.yaml](configs/seg_deeplabv3plus_cos60.yaml); tek fark epochs 100 → 60 ve erken durdurma kapalı (patience 60), cosine 60. epoch'ta sıfıra iner, checkpoint en iyi validation Dice. Bu iki model makalenin ana tek model sonucu olur (önceden sabit, seçim yok); eski koşular da raporlanır. (2) Önerilen segmentasyon = 4 modelin (eski + yeni U-Net ve DeepLabV3+) her biri yatay çevirmeli test zamanı artırımıyla (hflip TTA), olasılıklar orijinal boyutta eşit ağırlıkla ortalanır → eşik 0.5 → mevcut son işlem; model listesi sabit, validation ya da test sonucuna göre model çıkarılmaz. (3) T6'nın segmentasyon kolu da yeni programla koşar (ham kolu = (1)'deki U-Net) | Faz 4 notu 2: eski programda cosine 100 epoch'a ayarlıydı, erken durdurma en iyi epoch 17–72'de (medyan 29) kesince öğrenme hızı hâlâ tepe değerin %62–83'ündeydi (`build_scheduler` ile hesaplandı); yeni programda 60. epoch'ta %0.1. 60 epoch, eski en iyi epoch'ların çoğunu kapsar. Taha: "eğiteceksek eğitelim"; GPU ~2,2 saat (fold başı ~13 dk, tahmin: eski koşular 12–13 sn/epoch). Kazancın büyüklüğü bilinmiyor |
| 2026-12-20 | **T7 test düzeni (p'ye bakmadan sabit).** Testler hasta düzeyinde (bir hastanın görüntüleri ortalanır). AUC: fold içinde DeLong, foldlar eşit ağırlıkla birleştirilir (skorlar foldlar arasında aynı ölçekte değil, tek havuzda sıralanmaz). Dice: hasta düzeyi eşleştirilmiş Wilcoxon. McNemar görüntü düzeyinde, yalnızca destekleyici. T6 testleri T6'nın kuralıyla (ham p < 0.05, düzeltmesiz, 6 test); diğerleri aile içinde Holm. Ana tabloda temsilci her foldun kendi validation AUC'siyle | Ortalama validation'la seçim sızıntı olur (bir foldun validation hastaları diğerlerinin test hastası); critical-review düzeltmeleri, spec `docs/superpowers/specs/2026-12-20-t7-analiz-design.md` |
| 2026-12-20 | **T7 sonuçları.** Önerilen segmentasyon iki tek modelden anlamlı olarak iyi (Holm p < 0.001). U-Net ↔ DeepLabV3+: p = 0.006 ama fark 0.0007 Dice (pratikte önemsiz). T6: `srad+clahe` Dice'ı düşürdü (p = 0.004); `clahe` ve sınıflandırmadaki 4 testte fark gösterilemedi. El yapımı > CNN özniteliği (p < 0.001). ROI ↔ tüm görüntü (Holm p = 0.11), uzman ↔ tahmin maskesi (Holm p = 0.055), el yapımı ↔ ROI CNN (p = 0.12): fark gösterilemedi. Cihaz: Toshiba'da segmentasyon zayıf (Dice 0.845, %6.5'i 0.5 altı); U-Systems 25 görüntü, yorum yapılamaz | `reports/tables/t7_analysis/stat_tests.csv`, `device_metrics.csv`, `seg_device.csv` |
