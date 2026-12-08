# Makale kaynakları: çekirdek set ve kontrol listeleri

Tam liste [literatur.md](literatur.md)'de (116 kaynak). Bu dosya **makaleye gerçekten girecek** kaynakları ve onların kontrolünü içerir.

**Durum (2026-12-08):** Künyeler DOI üzerinden Crossref ile doğrulandı; sayılar `data/papers/` içindeki PDF'lerden okundu ve sayfa yerleri programla tekrar kontrol edildi. Bu dosya makale yazılırken başvuru listesidir; ayrıca yapılacak kontrol yok. Kaynakçaya geçerken DOI linkleri çıkarılacak (kural: veri seti dışında URL yok).

Sayfa numaraları **PDF görüntüleyicinin alt/üst çubuğunda gördüğün sayfa numarasıdır** (1'den başlar). Dergideki basılı sayfa numarası (ör. 3117) farklıysa parantezde ayrıca yazdım.

---

## 1. Çekirdek set: hangi kaynak, makalenin neresinde?

**Kesin (40 kaynak):** makalede mutlaka kullanılır.

| Makale bölümü | Kaynaklar | Neden |
|---|---|---|
| Giriş: problem | G1, G3, G5, F5, C26 | Meme kanseri yükü; ultrasonun rolü; okuyucu değişkenliği; derin öğrenmenin klinik kanıtı; klasik CAD hattı |
| Veri seti | A1, B1 | BUS-BRA (zorunlu atıf + Zenodo linki); BUSI ile kıyas |
| Değerlendirme protokolü ve sızıntı | H2, H3, H4, A13 | Hasta düzeyinde bölme ve fold içi seçim gerekçesi |
| İlgili çalışmalar: BUS-BRA | A2, A3, A4, A14, A16, A24, A27, A28 | Segmentasyon ve sınıflandırma kıyas çapaları; sızıntı örneği; cihaz farkı; el yapımı + CNN ve özellik seçimi + CNN emsalleri (A24, A27, A28: katkımızı bunlardan ayırırız) |
| Ön-işlem | C1, C5, C6 | SRAD, CLAHE ve meme US'de filtre kıyası |
| Segmentasyon | D1, D6, D7, D9 | U-Net, DeepLabV3+, ResNet omurga, Dice/HD95 tanımları |
| Özellik çıkarımı | C9, C10, C11, C12, C21, C25 | GLCM, LBP; GLCM yön ortalaması; şekil öznitelikleri (C25: morfoloji > doku) |
| Özellik seçimi | C14, C15, C16 | mRMR, LASSO, RFE |
| Sınıflandırma | C18, C19, E5 | SVM, RF; derin + el yapımı füzyon emsali |
| İstatistik ve eşik | E14, E15 | DeLong testi, Youden eşiği |

**Koşullu (8 kaynak):** yalnızca o yöntemi gerçekten kullanırsak eklenir.

| Kaynak | Ne zaman eklenir? |
|---|---|
| C2 (NLM), C3 (bilateral) | S1'de bu filtreler karşılaştırmaya girerse |
| C17 (SMOTE) | Sınıflandırmada SMOTE kullanılırsa |
| C20 (XGBoost) | XGBoost sonuçları rapora girerse |
| E12 (Grad-CAM) | Grad-CAM figürü eklenirse |
| E16 (McNemar) | McNemar testi raporlanırsa |
| C7 (BUSClean) | Kaliper/yazı temizleme (§7.2) yapılırsa |
| A25 (BoostCNN) | PDF okunup protokolü doğrulanırsa |

Özet ve Sonuç Değerlendirme bölümlerinde **hiç atıf yok** (hocanın kuralı).

---

## 2. Künye listesi

| ✓ | ID | Kısa ad | Google Scholar'da aranacak başlık | Scholar künyesi |
|---|---|---|---|---|
| ☐ | A1 | Gómez-Flores vd. 2024 | BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems | |
| ☐ | A2 | Kutlu & Çolak 2026 | CMT-BUSNet: Adaptive fusion-based triple-branch hybrid architecture | |
| ☐ | A3 | Ramollari vd. 2026 | Breast Ultrasound Classification Under Cross-Dataset Shift: A Multi-Seed Benchmark | |
| ☐ | A4 | Shawareb & Owda 2026 | A mask-conditioned deep-learning framework with quantitatively evaluated attention for benign–malignant classification | |
| ☐ | A13 | Wang 2026 | Breast ultrasound AI under dataset shift: A patient-leakage-aware benchmark | |
| ☐ | A14 | Anghelache Nastase vd. 2024 | Role of inter- and extra-lesion tissue, transfer learning, and fine-tuning | |
| ☐ | A16 | Kinalioglu 2026 | Device-specific conformal reliability under scanner-level acquisition shift | |
| ☐ | A24 | Foleis vd. 2025 | Transfer Learning and Handcrafted Features Ensembles for Ultrasound Breast Cancer | |
| ☐ | A27 | Gómez-Flores 2026 | Constructing GLCM-based texture feature expressions using genetic programming | |
| ☐ | A28 | Perales-García & Gómez-Flores 2024 | Genetic programming for feature construction in breast ultrasound tumor classification | |
| ☐ | B1 | Al-Dhabyani vd. 2020 | Dataset of breast ultrasound images | |
| ☐ | C1 | Yu & Acton 2002 | Speckle reducing anisotropic diffusion | |
| ☐ | C5 | Zuiderveld 1994 | Contrast limited adaptive histogram equalization | |
| ☐ | C6 | Gómez Flores vd. 2014 | Breast ultrasound despeckling using anisotropic diffusion guided by texture descriptors | |
| ☐ | C9 | Haralick vd. 1973 | Textural features for image classification | |
| ☐ | C10 | Ojala vd. 2002 | Multiresolution gray-scale and rotation invariant texture classification with local binary patterns | |
| ☐ | C11 | Gómez vd. 2012 | Analysis of co-occurrence texture statistics as a function of gray-level quantization | |
| ☐ | C12 | Gómez-Flores & Hernández-López 2020 | Assessment of the invariance and discriminant power of morphological features | |
| ☐ | C14 | Peng vd. 2005 | Feature selection based on mutual information criteria of max-dependency | |
| ☐ | C15 | Tibshirani 1996 | Regression shrinkage and selection via the lasso | |
| ☐ | C16 | Guyon vd. 2002 | Gene selection for cancer classification using support vector machines | |
| ☐ | C18 | Cortes & Vapnik 1995 | Support-vector networks | |
| ☐ | C19 | Breiman 2001 | Random forests | |
| ☐ | C21 | Shan vd. 2016 | Computer-aided diagnosis for breast ultrasound using computerized BI-RADS features | |
| ☐ | C25 | Gómez Flores vd. 2015 | Improving classification performance of breast lesions on ultrasonography | |
| ☐ | C26 | Cheng vd. 2010 | Automated breast cancer detection and classification using ultrasound images: A survey | |
| ☐ | D1 | Ronneberger vd. 2015 | U-Net: Convolutional networks for biomedical image segmentation | |
| ☐ | D6 | Chen vd. 2018 | Encoder-decoder with atrous separable convolution for semantic image segmentation | |
| ☐ | D7 | He vd. 2016 | Deep residual learning for image recognition | |
| ☐ | D9 | Taha & Hanbury 2015 | Metrics for evaluating 3D medical image segmentation | |
| ☐ | E5 | Daoud vd. 2020 | Breast tumor classification in ultrasound images using combined deep and handcrafted features | |
| ☐ | E14 | DeLong vd. 1988 | Comparing the areas under two or more correlated receiver operating characteristic curves | |
| ☐ | E15 | Youden 1950 | Index for rating diagnostic tests | |
| ☐ | F5 | Dan vd. 2024 | Diagnostic performance of deep learning in ultrasound diagnosis of breast cancer: A systematic review | |
| ☐ | G1 | Bray vd. 2024 | Global cancer statistics 2022: GLOBOCAN estimates | |
| ☐ | G3 | Berg vd. 2008 | Combined screening with ultrasound and mammography vs mammography alone (JAMA) | |
| ☐ | G5 | Lazarus vd. 2006 | BI-RADS lexicon for US and mammography: interobserver variability | |
| ☐ | H2 | Varoquaux & Cheplygina 2022 | Machine learning for medical imaging: methodological failures and recommendations | |
| ☐ | H3 | Yagis vd. 2021 | Effect of data leakage in brain MRI classification using 2D convolutional neural networks | |
| ☐ | H4 | Kapoor & Narayanan 2023 | Leakage and the reproducibility crisis in machine-learning-based science | |

Not: Bazı başlıklar kısaltıldı; Scholar'da ilk kelimelerle aramak yeterli. DOI'ler [literatur.csv](literatur.csv)'de.

---

## 3. Sayı kontrolü (makaleye girecek başka çalışmaların sayıları)

Sadece makalede **yazacağımız** sayılar. Her satır yaklaşık 1–2 dakika sürer.

| ✓ | # | Sayı (makalede yazılacak) | Kaynak | Nerede | Erişim | Not |
|---|---|---|---|---|---|---|
| ☐ | 1 | U-Net Dice 0.9007 ± 0.0060 | A2 | s. 8, Tablo 3, "U-Net" satırı | Açık | |
| ☐ | 2 | DeepLabV3+ Dice 0.8990 ± 0.0076 | A2 | s. 8, Tablo 3 | Açık | |
| ☐ | 3 | CMT-BUSNet 0.9037 ± 0.0047; nnU-Net v2 0.9108 ± 0.0031 | A2 | s. 8, Tablo 3 (metinde s. 7 "0.9036" yazıyor, tablodaki kullanılır) | Açık | |
| ☐ | 4 | BUSI'ye sıfır-atış: U-Net 0.5172, DeepLabV3+ 0.0978 | A2 | s. 18, Tablo 6 | Açık | |
| ☐ | 5 | ResNet-50 AUROC 0.865 ± 0.025 (resmi foldlar, tam görüntü) | A3 | s. 15, Tablo 3, ilk blok | Açık | |
| ☐ | 6 | ResNet-50 ACC 0.808, SEN 0.681, SPEC 0.869 (0.5 eşiği) | A3 | s. 15, Tablo 4, ilk blok | Açık | |
| ☐ | 7 | ROI + uzman maskesi AUC 0.903; otomatik maskeyle 0.849 | A4 | s. 1, Özet "Results" | Açık | |
| ☐ | 8 | Hedef %90 duyarlılık testte 0.773'te kaldı | A4 | s. 1 Özet; s. 18 Tablo 8 | Açık | |
| ☐ | 9 | Maske kanalı katkısı yok: ΔAUC −0.004, p = 0.77 | A4 | s. 16, Tablo 4'ün hemen altındaki paragraf | Açık | |
| ☐ | 10 | ROI girişi dış AUROC'u 0.666 → 0.805 artırdı | A13 | s. 1, Özet | Açık | |
| ☐ | 11 | BUS-BRA'yı 1.875 ayrı hasta sayıyor (gerçekte 1.064) | A13 | s. 7, Tablo 2, "BUS-BRA" satırı | Açık | |
| ☐ | 12 | Görüntü düzeyi rastgele 70/30 bölmeyle AUC 0.994 / 0.954 | A14 | s. 4 (sonuçlar), s. 8 (bölme tarifi) | Açık | |
| ☐ | 13 | Toshiba'da konformal küme kaçırma 0.244; GE'de 0.004 / 0.002 | A16 | PDF s. 2, Özet (s. 1 kapak); tablo hâli s. 7 | Açık | Bağlamıyla yazılmalı (cihaz-dışarıda-bırak senaryosu) |
| ☐ | 14 | ROI + ResNet50: AUC 0.93; ACC 88.64 | A24 | s. 5, Tablo 1, "Input C / ResNet50" | Açık | |
| ☐ | 15 | SVM ile SHAPE2D F1 80.50; GLCM 63.70; LBP 40.30 | A24 | s. 6, Tablo 2 | Açık | |
| ☐ | 16 | Veri seti makalesinin ROI + ResNet50 sonucu: ACC 85.9, SEN 80.8, SPEC 88.3, AUC 0.92 (aktarım) | A24 | s. 5, Tablo 1'den sonraki paragraf | Açık | A1 Tablo 3 ile aynı (Claude teyit etti, 2026-12-08) |
| ☐ | 16b | Yalnızca GLCM ile mRMR MCC 0.571, SFS 0.575; ResNet-50 0.630, SEN 0.697 (dış test) | A27 | s. 12, Tablo 11 | Açık (data/papers'ta) | |
| ☐ | 16c | Kullanılan BUS-BRA sürümü 2.185 görüntü (herkese açık sürüm 1.875) | A27 | s. 5, Tablo 1 | Açık | |
| ☐ | 17 | Kesit düzeyi bölme doğruluğu %29–55 şişirdi | H3 | s. 1, Özet | Açık | |
| ☐ | 18 | SRAD Pratt FOM 0.39; ADLG 0.83 | C6 | Özet (yayıncı sayfasında açık) | Özet | |
| ☐ | 19 | GLCM: yön ortalamasıyla AUC 0.81; ortalamasız 0.87 | C11 | Özet (IEEE sayfası) | Özet | |
| ☐ | 20 | DeepLabV3+ Jaccard 0.807 ± 0.130 (R18) / 0.812 ± 0.117 (R50) | A1 | PDF s. 8 (dergi 3117), Tablo 2, "Final" satırı | data/papers | Dice raporlanmamış; ± görüntüler arası |
| ☐ | 20b | ResNet18 AUC 0.931 ± 0.025, ACC 0.865, SEN 0.859, SPEC 0.868; ResNet50 AUC 0.920 ± 0.021, ACC 0.859, SEN 0.808, SPEC 0.883 | A1 | PDF s. 9 (dergi 3118), Tablo 3, "Mean" ve "SD" satırları | data/papers | |
| ☐ | 20c | Sınıflandırma girdisinin 3. kanalı elle çizilmiş maske; artırmada yukarı-aşağı yansıtma | A1 | PDF s. 7 ("Moon et al." cümlesi); PDF s. 8 ("reflection in the left-right and up-down directions") | data/papers | Bizim hattımızla farkı makalede yazacağız |
| ☐ | 20d | Bölme vaka (hasta) düzeyinde | A1 | PDF s. 5 (dergi 3114), "on the level of the cases" | data/papers | |
| ☐ | 21 | Veri seti: 1.875 görüntü, 1.064 hasta, 722 benign / 342 malign hasta | A1 | Özet (PubMed 37937827) | Açık özet | Bizim CSV kontrolümüzle aynı. Metin PDF s. 3'te 725/345 yazıyor (yazım hatası) → özetteki 722/342 kullanılır |
| ☐ | 22 | Convexity en ayırt edici şekil özniteliği (AUC > 0.81) | C12 | Özet | Özet | |
| ☐ | 23 | Margin ve orientation tüm ML yöntemlerinde seçildi | C21 | Özet | Özet | |
| ☐ | 24 | Kadın meme kanseri yeni vakaların %11.6'sı, ölümlerin %6.9'u | G1 | Özet | Özet | |
| ☐ | 25 | 5 morfolojik öznitelik AUC 0.942; en iyi 4 doku özniteliği 0.897; birleşik set morfolojik setle aynı | C25 | PDF s. 1 Özet; s. 7 (önerilen öznitelik listesi) | data/papers | |
| ☐ | 25b | mRMR sıralaması tüm veride, bootstrap'tan önce yapılmış | C25 | PDF s. 6, "3.1" başlığının ilk paragrafı | data/papers | Bunu yazarsak eleştiri değil, gözlem diliyle |
| ☐ | 26 | mRMR + LDA ACC 0.882, AUC 0.941; CNN'ler ACC 0.828–0.842, AUC 0.893–0.900 | A28 | PDF s. 5, Tablo IV ve Şekil 6 | data/papers | |
| ☐ | 26b | 4 veri seti karışık (BUS-BRA 2.185 görüntü dahil); görüntüler rastgele 5-fold | A28 | PDF s. 3 Tablo II; s. 3–4 "B. Validation framework" | data/papers | |

**PDF'lerin hepsi `data/papers/` klasöründe** (git'e girmez): A2_Kutlu-Colak_2026, A4_Shawareb-Owda_2026, A13_Wang_2026, A14_Nastase_2024, A24_Foleis_2025, H3_Yagis_2021; A3 = algorithms-19-01011; A16 = Device-specific…; A27 = Constructing GLCM…; A28 = Genetic_Programming…; C25 = 1-s2.0-S0031320314002283-main; A1 = Medical Physics - 2023 - Gómez‐Flores…. "Özet" yazan satırlar için PDF gerekmez: `https://doi.org/<DOI>` adresini aç, özeti oku (DOI'ler [literatur.csv](literatur.csv)'de).
