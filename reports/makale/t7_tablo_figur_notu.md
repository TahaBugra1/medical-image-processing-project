# T7 tablo ve figür notu (makale ekibi için, 2026-12-20)

Bu not, makaledeki Deneysel Sonuçlar bölümünde hangi sayının hangi dosyadan alınacağını ve hangi cümlenin kurulabileceğini söyler. Literatürle kıyas cümleleri için ayrıca [literaturle_fark.md](literaturle_fark.md).

## 1. Dosyalar

| Dosya | İçerik | Makalede |
|---|---|---|
| `reports/tables/t7_analysis/main_table.csv` | Aşama başına satır (ön işlem, öznitelik çıkarma, öznitelik seçimi, sınıflandırıcı, segmentasyon, tam otomatik hat). `value` sütunu hazır: "ortalama ± std (%95 GA)". `literature` sütunu kural A'nın sonucu | Ana sonuç tabloları. AUC/Dice dışında duyarlılık, özgüllük, dengeli doğruluk, F1 (sınıflandırma) ve IoU, HD95 (segmentasyon) var |
| `reports/tables/t7_analysis/stat_tests.csv` | 16 önceden sabit karşılaştırma: fark, ham p, Holm p, karar | İstatistik testleri tablosu |
| `reports/tables/t7_analysis/device_metrics.csv` | Cihaz başına duyarlılık, özgüllük, malign kaçırma oranı (Wilson %95 aralığı), AUC; 3 model | Cihaz analizi tablosu (zorunlu) |
| `reports/tables/t7_analysis/seg_device.csv` | Önerilen segmentasyonun cihaz başına Dice | Cihaz analizi |
| `reports/tables/t7_analysis/birads_metrics.csv` | BI-RADS grubuna göre aynı ölçüler | Yalnızca alt grup analizi; BI-RADS modele girdi değil |
| `reports/tables/t7_analysis/threshold_analysis.csv` | Tüm görüntü modeli: sabit 0.5 eşiği ve validation'da seçilen eşik, fold başına | Eşik seçiminin etkisi (kısa paragraf) |
| `reports/figures/t7_roc.png/.pdf` | 4 modelin ROC eğrisi (fold eğrileri + ortalama ± std) | Şekil |
| `reports/figures/t7_confusion_matrix.png/.pdf` | ROI uzman maskesi ve tam otomatik hat, 5 foldun toplamı | Şekil |
| `reports/figures/t7_t6_preprocessing.png/.pdf` | Ön işlem karşılaştırması (ham / CLAHE / SRAD+CLAHE) | Şekil |
| `reports/figures/t7_device.png/.pdf` | Cihaz başına duyarlılık ve özgüllük | Şekil |
| `reports/figures/t7_akis_semasi.png/.pdf` | Yöntemin akış şeması: veri, ön işlem, segmentasyon, iki hat (uçtan uca ve klasik), değerlendirme; notlanan 4 aşama numaralı | Yöntem bölümünün ilk şekli |
| `reports/figures/t7_hata_analizi.png/.pdf` | Hata analizi: en düşük Dice'lı 4 segmentasyon, tam otomatik hattın en emin kaçırdığı 4 malign ve en emin yanlış alarm verdiği 4 benign; uzman (mavi) ve tahmin (turuncu) konturları | Hata analizi paragrafının şekli |

Bütün sayılar resmi 5 test foldu üzerinden. Tablolardaki ana sayılar görüntü düzeyinde, fold ortalaması ± std.

## 2. Testler nasıl okunur (Yöntem bölümüne)

- Testler **hasta düzeyinde** yapıldı: aynı hastanın görüntüleri ortalandı (1.064 hasta). Bu yüzden `stat_tests.csv`'deki `value_a`/`value_b` ana tablodaki görüntü düzeyi sayılarından biraz farklı; metinde "testler hasta düzeyinde" yazılır.
- AUC farkı: her foldda DeLong testi, 5 fold eşit ağırlıkla birleştirildi. Dice farkı: eşleştirilmiş Wilcoxon. Karar farkı: McNemar (görüntü düzeyi, yalnızca destekleyici).
- Ön işlem testleri (6 test) önceden konan kuralla: ham p < 0.05, düzeltme yok. Diğerleri her aile içinde Holm düzeltmesiyle.
- Karşılaştırmalar p değerlerine bakılmadan önce sabitlendi.
- Kararın dili: "fark var" (yönüyle) ya da "fark gösterilemedi". "Fark yok" ya da "eşit" denmez.

## 3. Sonuçlar ve kurulabilecek cümleler

**Ön işlem.** CLAHE ve SRAD+CLAHE başarıyı artırmadı. SRAD+CLAHE segmentasyonda Dice'ı anlamlı olarak düşürdü (0.8932 ↔ 0.8971 hasta düzeyi, p = 0.004). CLAHE'de (p = 0.996) ve sınıflandırmadaki 4 testte (p = 0.47–0.89) fark gösterilemedi. Tek seed ve tek mimari; "filtreler işe yaramaz" genellemesi yapılmaz.

**Öznitelik çıkarma.** El yapımı öznitelikler (AUC 0.928 ± 0.032) CNN özniteliklerinden (0.874 ± 0.032) anlamlı olarak iyi (p < 0.001). El yapımı ile uçtan uca ROI CNN (0.915 ± 0.016) arasında fark gösterilemedi (p = 0.12).

**Öznitelik seçimi.** Her yöntem için temsilci yapılandırma her foldun kendi validation sonucuyla seçildi. El yapımı özniteliklerde seçim yapmamak en yüksek ortalamayı verdi (0.934); seçim yöntemleri 0.909 (RF önem) ile 0.929 (LASSO) arasında. Yazılacak cümle: "Bu veri setinde öznitelik seçimi başarıyı artırmadı (seçimsiz 0.934; seçim yöntemleri 0.909–0.929)." Hangi yöntemin kaç öznitelik bıraktığı `detail` sütununda fold başına yazıyor; LASSO'nun temsilcisi 5 foldun 3'ünde tüm öznitelikleri kullanıyor, bu yüzden "LASSO öznitelik sayısını azalttı" denmez. Seçim yöntemleri arasında istatistik test yapılmadı; "X yöntemi anlamlı olarak daha iyi" denmez. CNN özniteliklerinde RFE belirgin düşük (0.761).

**Sınıflandırıcı.** El yapımı özniteliklerde lojistik regresyon (0.931) ve SVM (0.928) en yüksek, kNN (0.908) en düşük. Bu satırlar arasında da test yok, betimsel yazılır.

**Segmentasyon.** Ana tek model sonuçları 60 epoch'luk eğitim (önceden sabit, PLAN karar günlüğü 2026-12-19): U-Net Dice 0.8966 ± 0.0075, DeepLabV3+ 0.8954 ± 0.0046; ikisi de [A2]'nin aynı mimarileriyle kural A'ya göre aynı seviye. İlk eğitim (T3: 0.8974 ve 0.8970) tabloda ayrı satırda, "ilk eğitim" diye yazılır. İstatistik testlerindeki S1/S2 ilk eğitimin modellerini kullanır (plan öyle sabitledi). Önerilen segmentasyon (4 model ortalaması + yatay çevirmeli test zamanı artırımı) Dice 0.9047 ± 0.0068, iki tek modelden anlamlı olarak iyi (Holm p < 0.001). U-Net ile DeepLabV3+ arasındaki fark anlamlı çıktı (p = 0.006) ama 0.0007 Dice; "pratikte önemsiz" yazılır.

**Tam otomatik hat.** Testte elle maske kullanılmayan hat (DeepLabV3+ maskesiyle ROI, ResNet-50): AUC 0.904 ± 0.020. Uzman maskesiyle (0.915) arasındaki AUC farkı Holm düzeltmesinden sonra gösterilemedi (p = 0.055; düzeltmesiz 0.018). Karar düzeyinde (McNemar, destekleyici) uzman maskesi daha iyi. Cümle: "Otomatik maskeye geçişte AUC'de küçük bir düşüş görüldü; bu düşüş düzeltilmiş testte anlamlı değildi."

**ROI ↔ tüm görüntü.** ROI CNN ortalamada yüksek (0.915 ↔ 0.898) ama AUC farkı gösterilemedi (Holm p = 0.11); karar düzeyinde ROI daha iyi (McNemar Holm p = 0.004).

**Cihaz analizi (zorunlu).** Tam otomatik hatta duyarlılık GE Logiq 5'te 0.840, GE Logiq 7'de 0.772, Toshiba'da 0.794, U-Systems'te 0.818. Wilson aralıkları örtüşüyor; "cihazlar arasında fark var" denmez. Segmentasyon Toshiba'da belirgin zayıf (Dice 0.845; görüntülerin %6.5'inde 0.5 altı; GE'lerde 0.899–0.921). U-Systems yalnızca 25 görüntü, aralıklar çok geniş; yorum yapılmaz. Wilson aralıkları görüntü düzeyinde, aynı hastanın görüntüleri bağımsız olmadığı için biraz dar; bu not tablonun altına yazılır. Cihaz bazında analiz özgün katkı olarak sunulmaz, [A16]'ya atıf yapılır.

**Eşik.** Tüm görüntü modelinde validation'da seçilen eşik, sabit 0.5'e göre duyarlılığı artırdı (0.797 ↔ 0.766) ve özgüllüğü azalttı (0.825 ↔ 0.848); dengeli doğruluk neredeyse aynı (0.811 ↔ 0.807). Seçilen eşikler foldlar arasında çok değişken (0.002–0.972). Her foldun modeli ayrı ve skorları farklı ölçekte (ör. fold 4'te skorların çoğu 0'a çok yakın), bu yüzden eşik değerleri foldlar arasında doğrudan kıyaslanamaz. "Eşik kararsız" diye genelleme yapılmaz; yalnızca duyarlılık/özgüllük değişimi yazılır.

**Hata analizi (şekil `t7_hata_analizi`).** Örnekler önceden sabit kuralla seçildi (en düşük Dice; eşikten en uzak skor, fold içi sıraya göre; hasta başına bir görüntü), elle seçilmedi.
- Segmentasyon: 1.875 görüntünün 5'inde önerilen segmentasyonun Dice'ı 0; şekildeki 4 örneğin 3'ünde model lezyon yerine yakındaki başka bir yapıyı işaretlemiş, 1'inde neredeyse boş maske vermiş. Bu 5 görüntünün 3'ü GE Logiq 7, 1'i GE Logiq 5, 1'i Toshiba.
- Sınıflandırma: tam otomatik hat 607 malignin 120'sini kaçırdı, 1.268 benignin 227'sine yanlış alarm verdi. Şekildeki en emin hatalarda DeepLabV3+ maskesi uzman maskesiyle neredeyse çakışıyor; yani bu hatalar maskeden değil, sınıflandırıcıdan. Görsel izlenim (ölçülmedi): kaçırılan malignler düzgün sınırlı ve oval, yanlış alarm verilen benignler düzensiz sınırlı. Bu cümle "görsel incelemede" diye yazılır, genelleme yapılmaz (4 + 4 örnek).

## 4. Söylenmeyecekler

- "İstatistiksel olarak anlamlı şekilde literatürü geçtik" (literatürle test yapılamaz; kural A yalnızca betimsel).
- Öznitelik seçimi ve sınıflandırıcı satırları için "anlamlı olarak daha iyi".
- BI-RADS'ı modelin girdisi gibi anlatmak.
- U-Systems sonucu üzerinden cihaz yorumu.
