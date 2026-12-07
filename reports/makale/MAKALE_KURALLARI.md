# Makale Kuralları ve İskelet

Hocanın belirlediği format (final notunun %10'u). Teslimden önce en alttaki kontrol listesi tamamlanmalı.

## Başlık

- **TR:** Meme Ultrason Görüntülerinde Derin Öğrenme Tabanlı Lezyon Segmentasyonu ve Benign/Malign Sınıflandırılması
- **EN:** Deep Learning-Based Lesion Segmentation and Benign/Malignant Classification in Breast Ultrasound Images
- Yazarlar: Mesut Aslan, Murat Tunç, Rua Melhem, Semih Arda Pirlioğlu, Taha Buğra Ak

## Bölümler (hocanın sırası)

### 1. Özet / Abstract (TR + EN) + Anahtar Kelimeler / Keywords
- İçerik: problem tanımı → yöntem → sonuç (sayısal: en iyi Dice, AUC, F-score).
- **Atıf verilmez.**
- Anahtar kelime önerisi: meme ultrasonu, lezyon segmentasyonu, özellik seçimi, U-Net, makine öğrenmesi, BUS-BRA.

### 2. Giriş
- Problem tanımı (meme kanseri, US'nin rolü, operatör bağımlılığı, speckle gürültü).
- Literatürdeki çalışmalar (kısa), **mevcut yöntemlerin eksiklikleri**, **önerilen yöntemin üstünlükleri**, katkılar maddeler halinde.

### 2.5 İlgili Çalışmalar
- Klasik yöntemler (el yapımı öznitelik + ML), derin segmentasyon (U-Net ve türevleri), derin sınıflandırma, çok görevli yaklaşımlar, BUS-BRA / BUSI üzerindeki çalışmalar.

### 3. Yöntem (adım adım)
- 3.1 Veri seti (BUS-BRA, link olarak: https://zenodo.org/records/8231412)
- 3.2 Ön-işlem
- 3.3 Segmentasyon
- 3.4 Özellik çıkarımı
- 3.5 Özellik seçimi
- 3.6 Sınıflandırma
- 3.7 Değerlendirme protokolü ve metrikler
- **Formüller denklem olarak yazılır** (Word Denklem Düzenleyicisi / LaTeX), resim olarak değil. Örn. Dice, GLCM öznitelikleri, Accuracy/Precision/Recall/F-score, kayıp fonksiyonları.
- Genel akış diyagramı (pipeline şeması) bir şekil olarak eklenir.

### 4. Deneysel Sonuçlar
- **Confusion matrix**, **ROC eğrileri**, ekran görüntüleri (segmentasyon overlay, Grad-CAM), metrik tabloları (**accuracy, precision, recall, F-score**, AUC).
- **Tablolar görsel değil, gerçek tablo** olmalı.
- Her sonucun **yorumu** yapılır; **iki yöntem kıyaslanır** (klasik hat vs derin öğrenme).

### 5. Sonuç Değerlendirme
- Sonuçların değerlendirilmesi, kısıtlar, gelecek çalışmalar. **Atıf verilmez.**

### 6. Kaynaklar
- Metinde ilk geçiş sırasına göre numaralı: `[1]`, `[2]`, ...
- Kaynaklar **Google Scholar**'dan bulunur, **APA formatında**, metindeki sırayla listelenir.
- **URL atıf verilmez**; tek istisna veri setinin linki.

## Teslim öncesi kontrol listesi

- [ ] Başlık TR + EN
- [ ] Özet TR + EN, anahtar kelimeler TR + EN
- [ ] Özet ve Sonuç bölümlerinde hiç `[n]` atıfı yok
- [ ] Tüm formüller denklem nesnesi (resim değil)
- [ ] Tüm tablolar gerçek tablo (resim değil)
- [ ] Confusion matrix ve ROC eğrileri var
- [ ] Accuracy, precision, recall, F-score tablosu var
- [ ] En az iki yöntem karşılaştırılıp yorumlanmış
- [ ] Ön-işlem, özellik çıkarımı, özellik seçimi, sınıflandırma ayrı ayrı açıklanmış ve sonuçlandırılmış
- [ ] Atıflar metinde sıralı (`[1]` ilk geçen), kaynak listesi aynı sırada, APA formatında
- [ ] Veri seti dışında URL kaynak yok
- [ ] Sayılar `reports/tables/` içindeki son sonuçlarla birebir aynı
