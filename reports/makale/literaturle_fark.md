# Literatürle farkımız (doğrulanmış, 2026-12-18; güncelleme 2026-12-19)

Makalenin Giriş ("mevcut yöntemlerin eksiklikleri", "önerilen yöntemin üstünlükleri") ve Deneysel Sonuçlar bölümleri için. Literatür tarafındaki her sayı ve ifade `data/papers/` altındaki PDF'lerden kontrol edildi (A26 hariç, bkz. §4). Bizim sayılarımız PLAN.md sonuç tablolarından (5 fold, ortalama ± std).

**Genel kural:** Başka çalışmaların tahminleri elimizde yok, istatistik test yapılamaz. "Anlamlı şekilde üstün" denmez. Kendi içimizde bir ablasyon yoksa "şu yöntem sayesinde" de denmez.

**Cümle kuralı (Taha'nın kararı, 2026-12-18):** d = bizim 5 fold ortalamamız − literatür ortalaması, s = bizim foldlar arası standart sapmamız.
- d ≥ s → "daha yüksek" ("geçtik" yalnızca burada)
- |d| < s → "aynı seviye (ortalamada |d| kadar yüksek/düşük)"
- d ≤ −s → "daha düşük"
- Kural yalnızca resmi 5 foldu kullanan kıyaslara uygulanır; farklı düzendekiler yalnızca betimsel yazılır (2026-12-19). s, 5 foldun örneklem standart sapmasıdır (ddof = 1, tablolarımızdaki gibi).

## 1. Kullanılabilir karşılaştırmalar

| # | Kıyas | Onlar | Biz | Makalede söylenebilecek | Dikkat |
|---|---|---|---|---|---|
| 1 | Tüm görüntü sınıflandırma, [A3] Ramollari vd. 2026 | Resmi 5 fold, ResNet-50, görüntü en-boy oranı bozularak 224×224, sabit 0.5 eşik: AUC 0.865 ± 0.025, duyarlılık 0.681 ± 0.047 | Aynı foldlar, ResNet-50, en-boy oranı korunarak 256 (letterbox), eşik validation'da (Youden): AUC 0.898 ± 0.025, duyarlılık 0.797 ± 0.116 | Aynı resmi foldlarda ve aynı mimariyle daha yüksek AUC (d = +0.033 ≥ s = 0.025) | Eğitim tarifi başka yönlerden de farklı (giriş boyutu, epoch, artırma); farkın sebebi tek bir seçime bağlanamaz. Duyarlılık farkı (+0.116) bizim fold sapmamızla aynı büyüklükte (s = 0.116): kurala göre aynı seviye, "duyarlılığı artırdık" denmez |
| 1b | Tam otomatik hat, [A3] (2026-12-19 eklendi) | Aynı satır 1 | DeepLabV3+ maskesiyle kırpılan ROI, ResNet-50 (`cls_r50_roi_predmask`): AUC 0.904 ± 0.020, duyarlılık 0.802 ± 0.074 | Testte iki sistem de yalnızca ham görüntüyü alıyor, elle maske yok. Daha yüksek AUC (d = +0.039 ≥ s = 0.020) ve daha yüksek duyarlılık (d = +0.121 ≥ s = 0.074) | Bizim segmentasyon modelimiz uzman maskeleriyle eğitildi, [A3] hiç maske kullanmadı; bu yazılmalı. Girdi de farklı (ROI ve tüm görüntü) |
| 2 | Uzman maskeli ROI, veri seti makalesi [A1] Gómez-Flores vd. 2024 (Tablo 3) | Resmi 5 fold; uzmanın elle çizdiği maske CNN'e ek kanal; artırmada yukarı-aşağı yansıtma: ResNet50 AUC 0.920 ± 0.021, ResNet18 0.931 ± 0.025 | Aynı uzman maskesinden şekil + doku öznitelikleri, her foldda seçim yöntemi (seçimsiz dahil) validation'a göre: AUC 0.928 ± 0.032 | Cümle kuralına göre ikisiyle de aynı seviye: ResNet50'den ortalamada 0.008 yüksek, ResNet18'den 0.003 düşük (s = 0.032) | Bizim yöntem de uzman maskesine dayanıyor (şekil öznitelikleri maskeden); "maskesiz" denmez. "Veri seti makalesini geçtik" denmez |
| 3 | Otomatik maskeye geçişte kayıp, [A4] Shawareb & Owda 2026 (Özet, Tablo 10) | Tek hasta düzeyi 70/15/15 bölme; maske modele 4. kanal: uzman maskesiyle AUC 0.903, otomatik maskeyle 0.849 (−0.054) | ROI CNN: uzman maskesiyle 0.915, DeepLabV3+ maskesiyle 0.904 (−0.011) | Tam otomatik hatta kayıp çok daha küçük | Değerlendirme düzeni farklı (tek bölme). Onlarda maske girdi kanalı, bizde yalnızca kırpma için; küçük kayıp bu tasarım farkından olabilir |
| 4 | Segmentasyon, [A2] Kutlu & Çolak 2026 (Tablo 3) | Resmi 5 fold: U-Net 0.9007 ± 0.0060, DeepLabV3+ 0.8990 ± 0.0076 | U-Net 0.8974 ± 0.0067, DeepLabV3+ 0.8970 ± 0.0056 | Aynı mimariyle aynı seviye (ortalamada 0.002–0.003 düşük; s = 0.006–0.007) | "Geçtik" denmez. Makalenin ana tek model sonucu 60 epoch'luk eğitim (2026-12-20 eklendi): U-Net 0.8966 ± 0.0075 (d = −0.0041), DeepLabV3+ 0.8954 ± 0.0046 (d = −0.0036), ikisi de aynı seviye; soldaki sayılar ilk eğitim (T3). Aynı tablonun diğer modelleri (kurala göre, 2026-12-19): U-Net++ 0.9030 → ikimiz de aynı seviye; CMT-BUSNet 0.9037 → U-Net aynı seviye (d = −0.0063, s = 0.0067), DeepLabV3+ **daha düşük** (d = −0.0067, s = 0.0056); nnU-Net v2 0.9108 → ikimiz de **daha düşük** (nnU-Net farklı eğitim düzeninde: 1000 epoch, 384×320; diğerleri 256×256, en çok 100 epoch; bu yazılır). **Önerilen segmentasyon (2026-12-19, önceden sabit 4 model ortalaması + yatay çevirmeli test zamanı artırımı, hflip TTA): Dice 0.9047 ± 0.0068 (%95 GA 0.8962–0.9131), [A2]'nin bütün modelleri karşısında aynı seviye:** U-Net d = +0.0040, DeepLabV3+ +0.0057, U-Net++ +0.0017, CMT-BUSNet +0.0010, nnU-Net −0.0061 (s = 0.0068). Ortalamada CMT-BUSNet'ten 0.001 yüksek ama bu "geçtik" değil. Tablo: `reports/tables/seg_ensemble/summary.csv` |
| 5 | Şekil öznitelikleri, [A24] Foleis vd. 2025 (Tablo 2) | 3 fold; SHAPE2D + SVM F1 80.50 | El yapımı öznitelikler (uzman maskesi) F1 0.804 ± 0.060 | Benzer sonuç, daha sıkı değerlendirme düzeninde (betimsel; düzen farklı, cümle kuralı uygulanmaz) |
| 6 | ROI CNN, [A24] Foleis vd. 2025 (Tablo 1, Input C; 2026-12-19 eklendi, aleyhimize) | 3 fold, hasta gruplaması belirtilmemiş; ROI oranı korunarak 224: ResNet50 AUC 0.93 ± 0.006 | ROI ResNet-50 (uzman maskesi): 0.915 ± 0.016 | Yalnızca betimsel (düzen farklı, cümle kuralı uygulanmaz); makalede yazılır, saklanmaz | Aynı çalışmada oran korunmadan (Input B) 0.88 ± 0.005: oranı korumanın ROI'de faydası orada gösterilmiş | Onlarınki yalnızca şekil grubu; bizimki tüm gruplar + seçim |

## 2. Değerlendirme düzeni farkları (yöntemsel katkı)

1. **Resmi, hasta düzeyi 5 fold + ortalama ± std.** [A4] tek bölme; [A26] tek bölme (bkz. §4); [A24] 3 fold, hasta gruplamasından söz edilmiyor; [A28] dört veri seti (3.043 görüntü) birleştirilip öznitelik çıkarımından sonra rastgele 5 gruba bölünmüş; [A27] BUS-BRA'nın 2.185 görüntülük sürümüyle eğitilip yalnızca başka veri setlerinde test edilmiş.
2. **Uzman maskesi ve tahmin maskesi sonuçları ayrı raporlanıyor** (tam otomatik hattın gerçekçi sonucu). [A1]'in sınıflandırması uzman maskesini girdi olarak kullanıyor.
3. **Dört aşama aynı foldlarda karşılaştırılıyor**: el yapımı öznitelik, CNN özniteliği ve uçtan uca CNN; 7 seçim yöntemi × k × 5 sınıflandırıcı (400 koşu) ve seçim kararlılığı. [A24]'te özellik seçimi yok, 8.191 geç füzyon kombinasyonundan "en etkili" olan seçilmiş ve seçimin ayrı bir veriyle yapıldığı belirtilmemiş. [A27] yalnızca GLCM doku öznitelikleri.
4. **Sızıntıya karşı kurallar**: seçim, ölçekleme ve eşik yalnızca eğitim/validation verisinde; dikey yansıtma yok (arka akustik özellikler tanısal); BI-RADS girdi değil. [A1] artırmada yukarı-aşağı yansıtma kullanıyor.
5. **Ön işlem karşılaştırması (T6, 2026-12-19)**: literatürde kanıt zayıf [C6]. Biz ham / CLAHE / SRAD+CLAHE'yi aynı foldlarda, segmentasyon ve sınıflandırmada karşılaştırdık; filtreler ortalamada artış getirmedi (U-Net Dice 0.8966 / 0.8952 / 0.8926; ROI ResNet-50 AUC 0.915 / 0.914 / 0.902). T7 testleri (2026-12-20, hasta düzeyi, önceden sabit kural: ham p < 0.05, düzeltmesiz, 6 test, tek seed): `srad+clahe` segmentasyonda Dice'ı anlamlı olarak düşürdü (Wilcoxon p = 0.004); `clahe` segmentasyonda (p = 0.996) ve sınıflandırmadaki 4 testte (DeLong p = 0.47–0.89) fark gösterilemedi. Yazılabilecek cümle: "Bu düzende filtreler başarıyı artırmadı; SRAD+CLAHE segmentasyonu kötüleştirdi." "Filtreler işe yaramaz" denmez (tek seed, tek mimari). Tablolar: `reports/tables/t6_preprocessing/t6_summary.csv`, `reports/tables/t7_analysis/stat_tests.csv`

## 3. Söylenmeyecekler

- "Cihaz bazında analiz özgün katkımız": değil. [A16] BUS-BRA'da cihaz bazında analiz yapıyor: bir cihazı dışarıda bırakma senaryosunda konformal tahmin kümesinin malign kaçırma oranı Toshiba'da 0.244, GE'de 0.002–0.004 (normal modelin hata oranı değil; "model Toshiba'da malignlerin %24'ünü kaçırıyor" denmez). Bizim cihaz analizimiz (T7) farklı bir soru sorar (aynı foldlarda cihaz başına duyarlılık/özgüllük) ve A16'ya atıfla sunulur. T7 sonucu (tam otomatik hat, görüntü düzeyi, Wilson %95 aralığı): duyarlılık GE Logiq 5 0.840 (0.788–0.880), GE Logiq 7 0.772 (0.720–0.817), Toshiba 0.794 (0.684–0.873), U-Systems 0.818 (0.523–0.949, 25 görüntü). Segmentasyon Toshiba'da belirgin zayıf (Dice 0.845; GE'lerde 0.899–0.921). Aralıklar örtüştüğü için "cihazlar arasında duyarlılık farkı var" denmez; segmentasyon farkı betimsel yazılır (test yapılmadı). Tablolar: `reports/tables/t7_analysis/device_metrics.csv`, `seg_device.csv`.
- "Segmentasyonda literatürü geçtik" (geçerli değil: önerilen segmentasyon [A2]'nin bütün modelleriyle aynı seviye, bkz. §1 satır 4).
- "BUS-BRA'daki en iyi sonuç".
- "El yapımı öznitelikler maske kullanmadan ...".
- "Her foldda öznitelik seçimiyle" (fold 5'te seçimsiz model kazandı).
- [A26]'nın 0.953–0.982'si ve [A28]'in 0.941'i ile doğrudan kıyas (düzenleri farklı ve iyimser).

## 4. Doğrulama durumu

- PDF'ten kontrol edildi: A1, A2, A3, A4, A16, A24, A27, A28.
- A26'nın PDF'i yok; söylenenler [literatur.md](literatur.md) notlarına dayanıyor (tam metin daha önce okunmuştu).
- Yol 2 denemeleri (segmentasyon birleştirme, CNN + el yapımı birleştirme) sonuç verirse §1 ve §3 güncellenir.
