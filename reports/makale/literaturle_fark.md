# Literatürle farkımız (doğrulanmış, 2026-12-18)

Makalenin Giriş ("mevcut yöntemlerin eksiklikleri", "önerilen yöntemin üstünlükleri") ve Deneysel Sonuçlar bölümleri için. Literatür tarafındaki her sayı ve ifade `data/papers/` altındaki PDF'lerden kontrol edildi (A26 hariç, bkz. §4). Bizim sayılarımız PLAN.md sonuç tablolarından (5 fold, ortalama ± std).

**Genel kural:** Başka çalışmaların tahminleri elimizde yok, istatistik test yapılamaz. Makalede "daha yüksek AUC elde edildi" denir; "anlamlı şekilde üstün" denmez. Kendi içimizde bir ablasyon yoksa "şu yöntem sayesinde" de denmez.

## 1. Kullanılabilir karşılaştırmalar

| # | Kıyas | Onlar | Biz | Makalede söylenebilecek | Dikkat |
|---|---|---|---|---|---|
| 1 | Tüm görüntü sınıflandırma, [A3] Ramollari vd. 2026 | Resmi 5 fold, ResNet-50, görüntü en-boy oranı bozularak 224×224, sabit 0.5 eşik: AUC 0.865 ± 0.025, duyarlılık 0.681 ± 0.047 | Aynı foldlar, ResNet-50, en-boy oranı korunarak 256 (letterbox), eşik validation'da (Youden): AUC 0.898 ± 0.025, duyarlılık 0.797 ± 0.116 | Aynı resmi foldlarda ve aynı mimariyle daha yüksek AUC ve duyarlılık | Eğitim tarifi başka yönlerden de farklı (giriş boyutu, epoch, artırma); farkın sebebi tek bir seçime bağlanamaz |
| 2 | Uzman maskeli ROI, veri seti makalesi [A1] Gómez-Flores vd. 2024 (Tablo 3) | Resmi 5 fold; uzmanın elle çizdiği maske CNN'e ek kanal; artırmada yukarı-aşağı yansıtma: ResNet50 AUC 0.920 ± 0.021, ResNet18 0.931 ± 0.025 | Aynı uzman maskesinden şekil + doku öznitelikleri, her foldda seçim yöntemi (seçimsiz dahil) validation'a göre: AUC 0.928 ± 0.032 | ResNet50 sonucundan yüksek, ResNet18'e yakın (0.003 düşük) | Bizim yöntem de uzman maskesine dayanıyor (şekil öznitelikleri maskeden); "maskesiz" denmez. "Veri seti makalesini geçtik" denmez |
| 3 | Otomatik maskeye geçişte kayıp, [A4] Shawareb & Owda 2026 (Özet, Tablo 10) | Tek hasta düzeyi 70/15/15 bölme; maske modele 4. kanal: uzman maskesiyle AUC 0.903, otomatik maskeyle 0.849 (−0.054) | ROI CNN: uzman maskesiyle 0.915, DeepLabV3+ maskesiyle 0.904 (−0.011) | Tam otomatik hatta kayıp çok daha küçük | Değerlendirme düzeni farklı (tek bölme). Onlarda maske girdi kanalı, bizde yalnızca kırpma için; küçük kayıp bu tasarım farkından olabilir |
| 4 | Segmentasyon, [A2] Kutlu & Çolak 2026 (Tablo 3) | Resmi 5 fold: U-Net 0.9007 ± 0.0060, DeepLabV3+ 0.8990 ± 0.0076 | U-Net 0.8974 ± 0.0067, DeepLabV3+ 0.8970 ± 0.0056 | Aynı seviye | Şu an 0.002–0.003 gerideyiz; "geçtik" denmez. Aynı tabloda U-Net++ 0.9030, CMT-BUSNet 0.9037, nnU-Net v2 0.9108 (nnU-Net farklı düzende: 1000 epoch, 384×320; diğerleri 256×256, en çok 100 epoch) |
| 5 | Şekil öznitelikleri, [A24] Foleis vd. 2025 (Tablo 2) | 3 fold; SHAPE2D + SVM F1 80.50 | El yapımı öznitelikler (uzman maskesi) F1 0.804 ± 0.060 | Aynı seviye, daha sıkı değerlendirme düzeninde | Onlarınki yalnızca şekil grubu; bizimki tüm gruplar + seçim |

## 2. Değerlendirme düzeni farkları (yöntemsel katkı)

1. **Resmi, hasta düzeyi 5 fold + ortalama ± std.** [A4] tek bölme; [A26] tek bölme (bkz. §4); [A24] 3 fold, hasta gruplamasından söz edilmiyor; [A28] dört veri seti (3.043 görüntü) birleştirilip öznitelik çıkarımından sonra rastgele 5 gruba bölünmüş; [A27] BUS-BRA'nın 2.185 görüntülük sürümüyle eğitilip yalnızca başka veri setlerinde test edilmiş.
2. **Uzman maskesi ve tahmin maskesi sonuçları ayrı raporlanıyor** (tam otomatik hattın gerçekçi sonucu). [A1]'in sınıflandırması uzman maskesini girdi olarak kullanıyor.
3. **Dört aşama aynı foldlarda karşılaştırılıyor**: el yapımı öznitelik, CNN özniteliği ve uçtan uca CNN; 7 seçim yöntemi × k × 5 sınıflandırıcı (400 koşu) ve seçim kararlılığı. [A24]'te özellik seçimi yok, 8.191 geç füzyon kombinasyonundan "en etkili" olan seçilmiş ve seçimin ayrı bir veriyle yapıldığı belirtilmemiş. [A27] yalnızca GLCM doku öznitelikleri.
4. **Sızıntıya karşı kurallar**: seçim, ölçekleme ve eşik yalnızca eğitim/validation verisinde; dikey yansıtma yok (arka akustik özellikler tanısal); BI-RADS girdi değil. [A1] artırmada yukarı-aşağı yansıtma kullanıyor.
5. **Ön işlem karşılaştırması (T6, yapılacak)**: literatürde kanıt zayıf [C6].

## 3. Söylenmeyecekler

- "Cihaz bazında analiz özgün katkımız": değil. [A16] BUS-BRA'da cihaz bazında analiz yapıyor: bir cihazı dışarıda bırakma senaryosunda konformal tahmin kümesinin malign kaçırma oranı Toshiba'da 0.244, GE'de 0.002–0.004 (normal modelin hata oranı değil; "model Toshiba'da malignlerin %24'ünü kaçırıyor" denmez). Bizim cihaz analizimiz (T7) farklı bir soru sorar (aynı foldlarda cihaz başına duyarlılık/özgüllük) ve A16'ya atıfla sunulur.
- "Segmentasyonda literatürü geçtik" (şu an geçerli değil, bkz. §1 satır 4).
- "BUS-BRA'daki en iyi sonuç".
- "El yapımı öznitelikler maske kullanmadan ...".
- "Her foldda öznitelik seçimiyle" (fold 5'te seçimsiz model kazandı).
- [A26]'nın 0.953–0.982'si ve [A28]'in 0.941'i ile doğrudan kıyas (düzenleri farklı ve iyimser).

## 4. Doğrulama durumu

- PDF'ten kontrol edildi: A1, A2, A3, A4, A16, A24, A27, A28.
- A26'nın PDF'i yok; söylenenler [literatur.md](literatur.md) notlarına dayanıyor (tam metin daha önce okunmuştu).
- Yol 2 denemeleri (segmentasyon birleştirme, CNN + el yapımı birleştirme) sonuç verirse §1 ve §3 güncellenir.
