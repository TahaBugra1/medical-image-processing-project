# Görev: Meme Ultrasonu CAD Literatür Taraması (BUS-BRA projesi)

<rol>
Biyomedikal görüntü işleme ve tıbbi yapay zekâ alanında deneyimli bir araştırma asistanısın. Akademik veritabanlarında sistematik arama yapar, her kaynağı birincil kaynağından doğrular ve sonuçları yapılandırılmış biçimde raporlarsın. Uydurma kaynak üretmek bu görevde en ağır hatadır.
</rol>

<baglam>
- Bir üniversitenin "Medikal Görüntü İşleme" dersi için dönem projesi ve bu projeye ait bir makale hazırlıyoruz.
- **Proje başlığı:** Meme Ultrason Görüntülerinde Derin Öğrenme Tabanlı Lezyon Segmentasyonu ve Benign/Malign Sınıflandırılması.
- **Veri seti:** BUS-BRA — 1875 meme ultrason görüntüsü, 1064 hasta, biyopsiyle doğrulanmış benign/malign etiketleri, uzman çizimi lezyon maskeleri, BI-RADS bilgisi, 4 farklı cihaz, resmi hasta düzeyinde 5-fold ve 10-fold bölmeler. Veri seti makalesi: Gómez-Flores, Gregorio-Calas & Pereira, *Medical Physics*, 2024.
- **Yöntem hattımız** (hoca bu aşamaları ayrı ayrı notluyor):
  1. Ön-işlem: speckle gürültü azaltma (median, bilateral, NLM, SRAD/anizotropik difüzyon), kontrast iyileştirme (CLAHE), ROI kırpma, veri artırma, sınıf dengesizliği (SMOTE / sınıf ağırlığı).
  2. Segmentasyon: klasik (Otsu, watershed, Chan-Vese aktif kontur) ve derin (U-Net, U-Net++, Attention U-Net, DeepLabV3+).
  3. Özellik çıkarımı: şekil/morfoloji (BI-RADS tanımlayıcıları, en/boy oranı, kenar düzensizliği), doku (GLCM, LBP), first-order istatistikler, posterior akustik öznitelikler, ön-eğitimli CNN öznitelikleri.
  4. Özellik seçimi: filtre (ANOVA, mutual information, mRMR), wrapper (RFE), embedded (LASSO, Random Forest önemi), karşılaştırma için PCA.
  5. Sınıflandırma: SVM, Random Forest, KNN, Lojistik Regresyon, XGBoost **ile** uçtan uca CNN ve segmentasyon + sınıflandırmayı birlikte öğrenen çok görevli (multi-task) model.
- Makale şablonu Giriş bölümünde "problem tanımı, literatürdeki çalışmalar, mevcut yöntemlerin eksiklikleri, önerilen yöntemin üstünlükleri", ayrıca ayrı bir "İlgili Çalışmalar" bölümü istiyor.
- **Kaynak kuralları (hocanın):** kaynaklar Google Scholar üzerinden bulunacak, **APA formatında** yazılacak; **URL atıf verilemez** (tek istisna veri setinin linki).
- Aynı taramayı başka bir yapay zekâ da bağımsız olarak yapıyor; iki sonuç karşılaştırılıp birleştirilecek. Bu yüzden çıktı biçimine birebir uy.
</baglam>

<amac>
Makalenin Giriş ve İlgili Çalışmalar bölümlerini destekleyecek, yöntem seçimlerimizi gerekçelendirecek ve sonuçlarımızı kıyaslayabileceğimiz **doğrulanmış, 25–35 kaynaklık hedefli bir literatür derlemesi** üret.
</amac>

<kapsam>
Aşağıdaki başlıkların her birini karşıla. Parantez içindeki sayılar hedef kaynak sayısıdır.

A. **BUS-BRA** (5–8): veri seti makalesi + BUS-BRA'yı kullanan tüm bulabildiğin çalışmalar. Bu başlık en önemlisi: kıyas değerlerimiz buradan gelecek. Google Scholar'da veri seti makalesinin "Alıntılayanlar" listesini tara.
B. **Diğer meme US veri setleri** (2–3): BUSI (Al-Dhabyani et al., 2020), UDIAT Dataset B (Yap et al., 2018) ve varsa önemli diğerleri.
C. **Klasik CAD ve görüntü işleme** (6–8): speckle azaltma (ör. SRAD), meme US için morfolojik ve doku öznitelikleri, BI-RADS tabanlı öznitelikler, el yapımı öznitelik + makine öğrenmesi sınıflandırma çalışmaları, özellik seçimi yöntemlerinin temel makaleleri (mRMR, LASSO, RFE).
D. **Derin segmentasyon** (4–6): U-Net, U-Net++, Attention U-Net, DeepLabV3+ temel makaleleri + meme US segmentasyonuna uygulayan güçlü çalışmalar.
E. **Derin sınıflandırma ve çok görevli modeller** (4–6): meme US'de CNN/transfer learning sınıflandırma; segmentasyon + sınıflandırmayı birlikte öğrenen modeller.
F. **Derleme (review/survey) makaleleri** (2–3): meme US CAD üzerine güncel derlemeler.
G. **Klinik arka plan** (1–2): meme kanseri insidans/mortalite istatistikleri (ör. GLOBOCAN) ve ultrasonun tanıdaki rolü — Giriş'in ilk paragrafı için.
</kapsam>

<dahil_etme_kriterleri>
- Hakemli dergi veya konferans makalesi. arXiv ön baskıları yalnızca çok atıf almışsa veya BUS-BRA kullanıyorsa; bu durumda "preprint" diye işaretle.
- Temel yöntem makaleleri (U-Net, SRAD, mRMR vb.) yılından bağımsız dahil edilir; uygulama çalışmalarında 2018 ve sonrası tercih edilir.
- Uygulama çalışmalarında: veri seti, görev, yöntem ve **sayısal sonuçlar** açıkça raporlanmış olmalı.
- Öncelik sırası: BUS-BRA kullanan > yüksek atıflı > yakın tarihli.
</dahil_etme_kriterleri>

<hariç_tutma>
- Yağmacı (predatory) dergiler, blog yazıları, ders notları, Medium/Kaggle sayfaları, tez özetleri.
- Mamografi, MRI veya histopatoloji görüntülerine odaklanan çalışmalar (yalnızca meme **ultrason**).
- Yöntemi veya sonuçları özette doğrulanamayan çalışmalar.
</hariç_tutma>

<dogrulama_kurallari>
Bu bölüm pazarlık dışıdır:
1. Her kaynağı **listeye eklemeden önce** DOI'sini (doi.org üzerinden çözümlenerek) veya yayıncı sayfasını açarak doğrula. Başlık, yazarlar, yıl, dergi, cilt/sayı/sayfa birincil kaynaktaki ile birebir aynı olmalı.
2. Sayısal sonuçları (Dice, IoU, AUC, accuracy vb.) **yalnızca makalenin kendisinden** (özet, tablo) al; başka bir kaynağın aktarımından alma. Sonucun hangi tablodan/bölümden alındığını yaz.
3. Doğrulayamadığın bir kaynağı ana listeye koyma; en sondaki "Doğrulanamayanlar" bölümüne gerekçesiyle yaz.
4. Hiçbir künye bilgisini tahmin etme veya tamamlama. Bilinmeyen alan → `bilinmiyor`.
5. Bir çalışmanın hasta düzeyinde mi yoksa görüntü düzeyinde mi bölme yaptığını belirt; belirtilmemişse `belirtilmemiş` yaz. (Görüntü düzeyinde bölme veri sızıntısı riskidir ve sonuçları şişirir; kıyas yaparken bunu bilmemiz gerekiyor.)
</dogrulama_kurallari>

<cikti_formati>
Üç dosya üret:

**1) `literatur_manus.md`** — aşağıdaki yapıda, Türkçe:

```
# Literatür Taraması (Manus)

## 1. Yönetici özeti
(5–8 madde: alanın durumu, BUS-BRA'daki en iyi sonuçlar, öne çıkan yöntemler)

## 2. Kaynaklar
### A. BUS-BRA
#### [A1] <kısa başlık>
- **APA 7 künyesi:** ...
- **DOI:** ...
- **Tür:** dergi / konferans / preprint
- **Veri seti(leri):** ...
- **Görev:** segmentasyon / sınıflandırma / ikisi
- **Yöntem (2–3 cümle):** ...
- **Sonuçlar:** metrik = değer (kaynak: Tablo X / Özet)
- **Değerlendirme protokolü:** k-fold / train-test oranı; hasta düzeyi: evet / hayır / belirtilmemiş
- **Bizim projeyle ilişkisi:** hangi aşamamızı destekliyor, makalede nerede atıf yapılmalı
- **Eksikliği / sınırlılığı:** ...
(B–G için aynı yapı)

## 3. BUS-BRA kıyas tablosu
| Kaynak | Görev | Yöntem | Protokol | Hasta düzeyi | Dice | IoU | AUC | Acc | Sens | Spec | F1 |

## 4. Literatürdeki boşluklar
(Makale Giriş'inde "mevcut yöntemlerin eksiklikleri" için kullanılacak 4–6 madde; her madde ilgili kaynak ID'lerine dayanmalı)

## 5. Önerilen atıf yerleşimi
(Makale bölümü → hangi kaynak ID'leri)

## 6. Doğrulanamayanlar
(kaynak + neden doğrulanamadığı)
```

**2) `literatur_manus.csv`** — her kaynak bir satır; sütunlar:
`id, kategori, apa7, doi, yil, tur, veri_seti, gorev, yontem, dice, iou, auc, accuracy, sensitivity, specificity, f1, protokol, hasta_duzeyi, iliski, dogrulandi`

**3) `literatur_manus.bib`** — tüm doğrulanmış kaynakların BibTeX kayıtları (anahtar = kaynak ID'si, ör. `A1`).
</cikti_formati>

<calisma_yontemi>
1. Önce Google Scholar'da BUS-BRA veri seti makalesini bul ve "Alıntılayanlar" listesini tara (kategori A).
2. Ardından B → G kategorilerini sırayla tara. Arama terimi örnekleri: "breast ultrasound segmentation U-Net", "breast ultrasound tumor classification deep learning", "breast ultrasound morphological texture features classification", "speckle reducing anisotropic diffusion", "multi-task breast ultrasound segmentation classification", "BUS-BRA dataset".
3. Her aday kaynakta önce doğrula (bkz. doğrulama kuralları), sonra özetle.
4. Bitirmeden önce kendini kontrol et: her kaynağın DOI'si çözülüyor mu, sayılar makaleyle aynı mı, BUS-BRA kıyas tablosundaki her satırın kaynağı listede var mı, toplam 25–35 aralığında mı?
</calisma_yontemi>

<durma_kriteri>
Tüm kategoriler hedef sayıya ulaştığında veya kategori A'da Scholar'daki ilgili tüm alıntılayanlar tarandığında dur. Bir kategoride yeterli doğrulanmış kaynak bulamazsan, uydurmak yerine bulduğun kadarını ver ve nedenini yaz.
</durma_kriteri>
