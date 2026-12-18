# Literatür Taraması (Claude + Manus, birleşik)

## 0. Birleştirme notu (2026-12-08)

Bu dosya iki bağımsız taramanın birleşimidir: Claude taraması (`literatur_claude.md`, 99 kaynak) ve Manus taraması (`literatur_manus.md`, 32 kaynak). Ana gövde Claude taramasıdır. Manus'ta olup bizde olmayan **12 kaynak** ilgili kategorinin sonuna eklendi ve başlıklarında "*Manus taramasından*" yazıyor. Toplam: **111 kaynak**; ikinci kontrol turunda (§0.3) 4 kaynak daha eklendi → **115 kaynak**; PDF turunda (§0.4) A28 eklendi → **116 kaynak**.

- **Örtüşme:** Manus'un 32 kaynağından 20'si bizde zaten vardı (eşleme aşağıda). DOI'ler birebir aynı.
- **Yeni 12 kaynağın künyeleri** Crossref/DataCite üzerinden tek tek doğrulandı (12/12 geçerli). Sayısal değerleri Manus'un okumasıdır; biz tam metinden tekrar kontrol etmedik.
- **Eşleme (Manus → bizim ID):** A1→A1, A2→A14, A3→A13, A6→A2, B1→B1, B3→D11, C1→C1, C2→C6, C4→C24, C6→C14, C7→C15, C8→C16, D1→D1, D2→D2, D3→D4, D4→D6, E3→E6, E4→E5, F1→C26, G1→G1.
- **Yeni ID'ler:** A4→A22 (SAM çok görevli, preprint), A5→A23 (TEBD-Net), B2→B8 (Yap 2019, JMI), C3→C27 (Shen 2007, BI-RADS öznitelikleri), C5→C28 (Nicosia 2023, radyomik + LASSO), D5→D17 (DAU-Net), D6→D18 (DeepLabV3+ + CBAM), E1→E17 (çok görevli, OASBUD/UDIAT), E2→E18 (RKO-UNet), F2→F4 (Wu 2019 mini derleme), F3→F5 (Dan 2024 sistematik derleme), G2→G6 (Youk & Kim 2010).

### 0.1 İki tarama arasındaki farklar ve karar

| Konu | Manus | Claude | Karar |
|---|---|---|---|
| **A1 veri seti makalesinin temel sayıları** | Tablo 2: DeepLabV3+ IoU 0.807 ± 0.130 (R18), 0.812 ± 0.117 (R50). Tablo 3: ResNet18 AUC 0.931, acc 0.865; ResNet50 AUC 0.920 | Okunamadı (paywall) | ✅ **PDF'den teyit edildi (2026-12-08, §0.4).** Önceki not: Manus'un değerleri CSV'ye "teyitsiz" notuyla yazıldı. PubMed özetinde sayı yok, yani **PDF alınmadan makaleye konmamalı**. Doğruysa: IoU 0.81 ≈ Dice 0.89, segmentasyon hedefimizle uyumlu. AUC 0.93 ise A3'teki 0.865'ten belirgin yüksek; sınıflandırma "tavanı" 0.86–0.90 yerine 0.93'e çıkabilir. |
| **A1 sınıf sayıları** | Özet 722/342, metin 725/345 diyor; iç tutarsızlık | 722/342 hasta | Resmi `bus_data.csv` ile kontrol ettik: **722 benign / 342 malign hasta**, 1.268 / 607 görüntü. Özet doğru; makale metni s. 3'te 725/345 yazıyor (PDF ile görüldü) → yazım hatası. |
| **CMT-BUSNet (bizde A2) hasta düzeyi** | "Hayır": yazarlar foldları image-disjoint sayıyor | "Evet (test)" | Resmi CSV kontrolümüz: 1.064 hastanın hiçbiri birden fazla test foldunda değil. **Resmi foldlar hasta ayrık**; yazarların uyarısı fazla temkinli. Bizim kaydımız geçerli. |
| **Wang 2026 (bizde A13) hasta düzeyi** | "Evet" | İddia evet, BUS-BRA için fiilen hayır (1.875 görüntüyü 1.875 ayrı hasta sayıyor) | Bizim kaydımız geçerli; Manus makalenin beyanını aktarmış. |
| **TEBD-Net (A23), BUS-BRA Dice 0.9194** | Yalnızca özetten; protokol belirtilmemiş | Bizde yoktu | Kıyas tablosuna "Kıyaslanabilirlik: Hayır" olarak eklendi. Resmi foldlardaki 0.90–0.91 tavanının üstünde; protokol bilinmeden hedef alınmamalı. |
| **Boşluklar** | El yapımı öznitelik + seçim vs. derin model karşılaştırması açık alan | Aynı tespit + kaliper/anotasyon kestirmesi boşluğu | İki tarama aynı ana boşluğu bağımsız olarak buldu. Bu, makalenin katkı iddiasını güçlendirir. |

### 0.2 Değişmeyen sonuçlar

Manus taraması Claude taramasının hiçbir ana sonucunu çürütmüyor. Segmentasyon hedefi **Dice ≈ 0.89–0.90** (resmi foldlarda U-Net 0.9007, DeepLabV3+ 0.8990) aynı kalıyor. Sınıflandırma hedefi ikinci turda güncellendi (bkz. §0.3).

### 0.3 İkinci kontrol turu (2026-12-08)

BUS-BRA makalesine atıf yapan **265 yayın** OpenAlex'ten çekildi ve taramamızla karşılaştırıldı (ayrıntı §8). Açık erişimli 10 makalenin tam metni okundu: A2, A3, A4, A13, A14, A16, A24, A26, A27, H3. Sonuçlar:

| Konu | Önce | Şimdi |
|---|---|---|
| **Katkı iddiası** | "El yapımı öznitelik + seçim + SVM'yi CNN ile karşılaştıran BUS-BRA çalışması yok" | **Yanlıştı.** İki yakın çalışma var: A24 (Foleis vd., 2025): el yapımı (şekil + doku) + SVM vs CNN, BUS-BRA içinde 3-fold, hasta düzeyi belirtilmemiş, özellik seçimi yok. A27 (Gómez-Flores, 2026): yalnızca GLCM doku öznitelikleri, mRMR/SFS seçimi vs CNN vs GP; BUS-BRA'nın 2.185 görüntülük sürümünde eğitim, başka veri setlerinde dış test. Yeni ifade: *herkese açık BUS-BRA'nın resmi hasta düzeyi foldlarında, şekil + doku öznitelikleriyle, fold içi özellik seçimi dahil dört aşamanın ayrı ayrı karşılaştırması* (bildiğimiz kadarıyla). Üçüncü yakın çalışma A28 (Perales-García & Gómez-Flores, 2024; PDF turunda okundu): şekil + doku + mRMR/SFS vs CNN, ama dört veri seti karışık, görüntüler rastgele bölünmüş, BUS-BRA'ya ayrı sonuç yok → iddia geçerli kalıyor. |
| **Sınıflandırma hedefi** | AUC ≈ 0.86–0.90 | **Girdi türüne bağlı.** Tam görüntü: resmi foldlarda ResNet-50 0.865 ± 0.025 (A3). ROI: veri seti makalesi ResNet18 0.931 ± 0.025 / ResNet50 0.920 ± 0.021 (A1 Tablo 3; **uzman maskesi girdi kanalı**, bkz. §0.4), A24'te ResNet50 0.93 (3-fold), A4'te 0.903 (hasta düzeyi tek bölme). Bizim ana derin modelimiz ROI üzerinde olacağı için hedef **AUC ≈ 0.90–0.92**. |
| **Duyarlılık** | A4: hedeflenen %90'a karşı 0.773 | Ek kanıt: A3'te resmi foldlarda 0.5 eşiğinde ResNet-50 SEN **0.681 ± 0.047**. Eşik validation'da seçilmeli ve SEN/SPEC her zaman raporlanmalı. |
| **Cihaz bulgusu (A16)** | "Toshiba'da malign kaçırma 0.244" | Doğru sayı, eksik bağlam: cihaz-dışarıda-bırak senaryosunda konformal kümenin kaçırma oranı. |
| **Şekil öznitelikleri** | C11, C12, C21 (küçük veri setleri) | **BUS-BRA'da da doğrulandı:** A24 Tablo 2'de SHAPE2D F1 80.50, GLCM 63.70, LBP 40.30. |
| **A2 iç tutarsızlık** | — | CMT-BUSNet Dice'ı Tablo 3'te (s. 8) 0.9037 ± 0.0047, metinde (s. 7) "0.9036". Atıfta tablodaki değer kullanılmalı. |

### 0.4 PDF turu (2026-12-08)

Taha'nın indirdiği 6 PDF okundu (`data/papers/`, git'e girmez): A1, A3, A16, A27 ve iki yeni okuma (C25, A28). Sonuçlar:

| Konu | Önce | Şimdi |
|---|---|---|
| **A1 temel sayıları** | Manus + A24 aktarımı, birincil kaynakla teyitsiz | **Teyit edildi.** Segmentasyon: DeepLabV3+ Jaccard 0.807 ± 0.130 (R18) / 0.812 ± 0.117 (R50) (Tablo 2, s. 8); Dice yok, ± görüntüler arası; ortalama Dice en fazla ≈ 0.89–0.90 → segmentasyon hedefimizle tutarlı. Sınıflandırma: ResNet18 AUC 0.931 ± 0.025, ResNet50 0.920 ± 0.021 (Tablo 3, s. 9). |
| **A1 sınıflandırma düzeni** | "ROI üzerinde" | ROI **uzman maskesinden** kırpılıyor ve maskenin kendisi 3. kanal olarak giriyor; artırmada **dikey yansıtma** var (s. 7–8). Bu yüzden 0.92–0.93 iyimser bir referans; tam otomatik hattımızla kıyasta bu fark yazılmalı. |
| **A1 sınıf sayıları** | 722/342 (CSV) | Metin s. 3'te 725/345 yazım hatası görüldü; 722/342 kullanılmalı. |
| **A1 bölme** | CSV kontrolü | Makale bölmenin vaka (hasta) düzeyinde olduğunu yazıyor (s. 5); iç %80/20 validation için böyle bir ifade yok (CSV: hasta düzeyinde değil). |
| **C25 (Gómez Flores 2015)** | İçerik okunmadı | Okundu: 641 görüntüde 5 morfolojik öznitelik AUC 0.942 > 4 doku özniteliği 0.897; birleşik set morfolojik setten iyi değil. mRMR tüm veride, bootstrap'tan önce yapılmış (iyimser). S2'de şekil önceliğini ikinci kez destekliyor. |
| **A28 (Perales-García 2024)** | §6.1'de, veri seti belirsiz | Okundu: BUS-BRA (2.185 sürümü) + 3 veri seti karışık, görüntüler rastgele 5-fold. mRMR + LDA AUC 0.941 > CNN 0.89–0.90. Katkı iddiamızı çürütmüyor. |

## 1. Yönetici özeti

- **BUS-BRA literatürü genç ve protokol açısından dağınık.** Veri seti makalesi (A1) 1.875 görüntü / 1.064 hasta, biyopsiyle doğrulanmış etiketler, 4 cihaz ve resmi 5/10-fold bölmeler sunuyor. Resmi CSV kontrolümüz test foldlarının hasta ayrık olduğunu, ancak `valid_k` iç validation ayrımının **hasta düzeyinde olmadığını** gösterdi (201–216 hasta/fold iki tarafa bölünmüş). BUS-BRA kullanan 21 çalışmadan (A2–A21) yalnızca ikisi resmi foldlarla mean ± SD raporluyor: segmentasyonda A2, sınıflandırmada A3. Veri seti makalesinin temel sayıları PDF'den okundu (§0.4): DeepLabV3+ Jaccard 0.81; ROI ResNet AUC 0.92–0.93, ama uzman maskesi girdi kanalıyla.
- **Segmentasyonda karşılaştırılabilir tavan Dice ≈ 0.90–0.91.** Resmi 5-fold'da nnU-Net v2 0.9108 ± 0.0031, CMT-BUSNet 0.9037 ± 0.0047, **U-Net 0.9007 ± 0.0060**, **DeepLabV3+ 0.8990 ± 0.0076** (A2, Tablo 3). Protokolü belirsiz çalışmalarda U-Net 0.821–0.870 (A6, A5), en iyi modeller 0.88–0.91 (A6–A9) arasında. İyi ayarlanmış bir U-Net/DeepLabV3+ için gerçekçi hedef Dice ≈ 0.89–0.90; 0.92'nin belirgin üstü sızıntı şüphesi doğurmalı.
- **Sınıflandırmada karşılaştırılabilir tavan AUC ≈ 0.86–0.90.** Resmi foldlarda tam kare ResNet-50 AUROC 0.865 ± 0.025 (A3). Hasta düzeyinde tek bölme ve uzman ROI'si ile AUC 0.903 (A4); aynı modelde otomatik U-Net maskesiyle 0.849. Görüntü düzeyi ya da bilinmeyen protokollerde AUC 0.954–0.994 ve accuracy %98.40 (A14, A17) raporlanıyor; bunlar kıyaslanamaz. Zayıf nokta duyarlılık: validation'da hedeflenen %90 duyarlılık testte 0.773'te kaldı (A4).
- **Klasik CAD'de şekil öznitelikleri en güçlü tekil tanımlayıcılar.** Convexity AUC > 0.81 (C12); margin ve orientation tüm ML yöntemlerinde seçildi (C21). GLCM'de yönlere göre ortalama almak zarar veriyor: AUC 0.81'e karşı 0.87 (C11). Klasik hatlar AUC ≈ 0.84–0.87 ya da accuracy %85–93 aralığında, ama küçük ve tek merkezli setlerde (C11, C21–C24). Derin + el yapımı füzyon tek başına her ikisini de geçiyor (E4: AUC 0.90; E5). **BUS-BRA'nın resmi foldlarında doğrulanmış bir el yapımı öznitelik + seçim + SVM/RF çalışması yok.**
- **Ön-işlem kanıtı ince.** BUS'a özgü tek despeckle karşılaştırmasında SRAD kenar korumada en kötüler arasında: FOM 0.39'a karşı ADLG 0.83 (C6). CLAHE, NLM ve bilateral için meme US doğrulaması yok (C2–C5). ROI kırpma güçlü biçimde destekleniyor (A13: dış AUROC 0.666 → 0.805; A3 ablasyonu). ROI'ye maske kanalı eklemek ise katkı sağlamıyor (A4: ΔAUC −0.004, p = 0.77).
- **Genelleme ve cihaz kayması belirgin.** BUS-BRA → BUSI sıfır-atış testinde DeepLabV3+ Dice 0.0978'e, U-Net 0.5172'ye düşüyor (A2). BUS-BRA içinde Toshiba alt kümesinde malign kaçırma oranı 0.244, GE cihazlarında 0.002–0.004 (A16). Dış merkez testinde SK-U-Net Dice 0.826'dan 0.646–0.780'e iniyor (D11). Meme US'de U-Net ile DeepLabV3+ sıralaması çalışmadan çalışmaya değişiyor (A2, A6, D13).
- **Metodoloji literatürü kurallarımızı doğrudan destekliyor.** Görüntü/kesit düzeyi bölme sonuçları %29–55 şişirebiliyor (H3). Meme US'de de image-level bölmenin performansı şişirdiği bildiriliyor (A19, yalnızca özet). Seçimin ya da oversampling'in tüm veride yapılması sızıntıdır (H2, H4). BUSI'de görüntülerin %19'u kopya, 127 görüntüde kaliper var (B2). Buna karşın **meme US'de kaliper/anotasyon kestirmesini ölçen hakemli bir çalışma bulunamadı** (C8 fetal US'de, H1/H5 başka kiplerde).
- **Yöntem notu.** Bu derleme yalnızca altı araştırma notu dosyasındaki (A1_busbra_dataset_segmentation, A2_busbra_classification_multitask, C_classical_cad, D_deep_segmentation, E_deep_classification_multitask, BFG_datasets_reviews_clinical; 2026-12-07) doğrulanmış kayıtlara dayanır. Yeni kaynak eklenmedi; "yalnızca özet" kayıtlar her yerde işaretlendi. Ana liste 99 kaynak içeriyor (A 21, B 7, C 26, D 16, E 16, F 3, G 5, H 5); bu sayı 25–35 hedefinin üstünde. Makale için önerilen 48 kaynaklık öncelikli çekirdek set Bölüm 5'te; notlarda doğrulanamayan ya da devredilen ~45 aday Bölüm 6'da.

## 2. Kaynaklar

### A. BUS-BRA

#### [A1] BUS-BRA veri seti makalesi (Gómez-Flores vd., 2024)
- **APA 7 künyesi:** Gómez-Flores, W., Gregorio-Calas, M. J., & Coelho de Albuquerque Pereira, W. (2024). BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems. *Medical Physics, 51*(4), 3110–3123. https://doi.org/10.1002/mp.16812
- **DOI:** 10.1002/mp.16812
- **Tür:** dergi (veri seti makalesi; **tam metin okundu**, 2026-12-08; PDF Taha tarafından kurumsal erişimle indirildi). Aşağıdaki sayfa numaraları PDF sayfasıdır; dergi sayfası = PDF sayfası + 3109.
- **Veri seti(leri):** BUS-BRA (1.875 görüntü, 1.064 kadın hasta, 4 cihaz, INCA — Rio de Janeiro)
- **Görev:** ikisi (segmentasyon + benign/malign; ayrıca BI-RADS 2–5 sınıflandırması)
- **Yöntem (2–3 cümle):** Biyopsiyle doğrulanmış etiketler, tek kıdemli ultrasonografistin (20 yıl deneyim) atadığı BI-RADS 2–5 kategorileri ve elle çizdiği lezyon maskeleri; 5-fold ve 10-fold resmi bölmeler. Temel modeller: segmentasyonda DeepLabV3+ (ResNet18/ResNet50; 224'e bikübik yeniden boyutlandırma, maske için en yakın komşu, %5–95 kontrast germe; Dice kaybı), sınıflandırmada ResNet18/ResNet50 (s. 6–8). Sınıflandırma girdisi: **uzman maskesinin** sınırlayıcı kutusundan ROI, kontrast germe, oran koruyarak 224'e ölçek + dairesel dolgu; 3 kanal = gri ROI, lezyon bilgisi ve **elle çizilmiş tümör maskesi** (Moon vd. yöntemi; s. 7). Eğitim: SGD, 100 epoch, lr 0.001, batch 32, en düşük validation kaybı; ağırlıklı çapraz entropi; artırma: ölçek 0.5–1.5, döndürme ±22.5°, öteleme ±30 px, **sağ-sol ve yukarı-aşağı yansıtma** (s. 7–8).
- **Sonuçlar:** Tablo 2 (s. 8), DeepLabV3+ 5-fold: Jaccard **0.807 ± 0.130** (R18), **0.812 ± 0.117** (R50); orantılı mesafe 0.103 ± 0.169 / 0.096 ± 0.116. **Dice raporlanmamış.** Buradaki ± görüntüler arası SD'dir (her fold satırında da ± 0.12–0.13), fold arası değil. Jaccard → Dice dönüşümü içbükey olduğundan ortalama Dice en fazla 2·0.812/1.812 ≈ 0.896 olabilir. Tablo 3 (s. 9), 5-fold, SD fold arası: ResNet18 ACC 0.865 ± 0.020, SEN 0.859 ± 0.075, SPEC 0.868 ± 0.014, **AUC 0.931 ± 0.025**; ResNet50 ACC 0.859 ± 0.016, SEN 0.808 ± 0.077, SPEC 0.883 ± 0.043, **AUC 0.920 ± 0.021**; McNemar p = 0.377. Tablo 4 (s. 9): uzman (BI-RADS 2–3 = benign, 4–5 = malign) ACC 0.827, SEN 0.932, SPEC 0.776. Resmi CSV'den doğrulanan bileşim: görüntü düzeyinde benign 1.268 / malign 607; BI-RADS 2 = 562, 3 = 463, 4 = 693, 5 = 157; cihaz GE Logiq 7 = 902, GE Logiq 5 = 809, Toshiba Aplio 300 = 139, U-Systems = 25 (makale Tablo 1 ile aynı); genişlik 240–579 px, yükseklik 268–478 px; 811 hastanın iki, 253 hastanın tek görüntüsü var; **piksel aralığı (pixel spacing) sütunu yok** (bus_data.csv).
- **PDF teyidi (2026-12-08):** Manus'un aktardığı ve A24'ün s. 5'te alıntıladığı sayılar birincil kaynakla aynı. Üç önemli ayrıntı: (1) Sınıflandırma girdisinin bir kanalı **uzmanın elle çizdiği maske**; 0.92–0.93 AUC bu yüzden iyimser bir düzen, tam otomatik bir hatla doğrudan kıyaslanamaz. (2) Artırmada **dikey yansıtma var**; bizim kural 6 bunu yasaklıyor, fark makalede belirtilmeli. (3) Metin s. 3'te 725 benign / 345 malign hasta yazıyor; özet ve resmi CSV 722 / 342 → yazım hatası, 722 / 342 kullanılmalı. Ayrıca s. 2–3'te C11, C12 ve Gómez-Flores vd. (2019) "BUS-BRA'nın desteklediği" öznitelik çıkarımı/seçimi çalışmaları olarak anılıyor; yani bu çalışmaların görüntüleri BUS-BRA ile örtüşüyor olabilir (veri boyutları farklı: 436 ve 2.054 görüntü).
- **Değerlendirme protokolü:** Resmi 5-fold ve 10-fold bölmeler, patolojiye göre tabakalı; makale bölmenin **vaka (hasta) düzeyinde** yapıldığını açıkça yazıyor (s. 5). 5-fold test boyutları 376/385/366/365/383 görüntü (fold başına benign oranı 0.672–0.684). Her eğitim foldu içinde hold-out %80 öğrenme / %20 validation (s. 5; `valid_k` sütunlarında 1 = öğrenme, 0 = validation, NaN = test, s. 11). **Uyarı:** bu iç validation ayrımı için hasta düzeyi ifadesi yok ve CSV kontrolümüze göre hasta düzeyinde değil (her foldda 201–216 hasta iki tarafa bölünmüş). Hasta düzeyi: evet (test foldları; CSV ile doğrulandı); iç validation: hayır.
- **Bizim projeyle ilişkisi:** Zorunlu atıf (Zenodo lisans koşulu). Giriş ve Yöntem 3.1 (veri seti), Yöntem 3.7 (resmi foldlar), Deneysel Sonuçlar (temel model kıyası: Tablo 2–3, uzman maskesi ve dikey yansıtma farkı belirtilerek). Planlanan DeepLabV3+ kolumuz yazarların segmentasyon temel modeliyle örtüşüyor.
- **Eksikliği / sınırlılığı:** Sınıflandırma temel modeli uzman maskesini girdi olarak kullanıyor; segmentasyonda Dice yok (Jaccard + orantılı mesafe) ve ± görüntüler arası; tek anotatör; iç validation alt kümesi hasta düzeyinde değil (proje kuralı 1 gereği her eğitim foldu içinde hasta bazında yeniden bölünmeli); piksel aralığı yok (HD95 yalnızca piksel cinsinden); metinde 725/345 yazım hatası. Yıl: Crossref 'issued' 2023 (çevrimiçi 08.11.2023), sayı yılı 2024 — APA 7 için 2024.

#### [A2] CMT-BUSNet — resmi 5-fold segmentasyon kıyası (Kutlu & Çolak, 2026)
- **APA 7 künyesi:** Kutlu, H., & Çolak, C. (2026). CMT-BUSNet: Adaptive fusion-based triple-branch hybrid architecture for explainable breast ultrasound tumor segmentation. *Diagnostics, 16*(8), 1203. https://doi.org/10.3390/diagnostics16081203
- **DOI:** 10.3390/diagnostics16081203
- **Tür:** dergi (MDPI, açık erişim; tam metin okundu — Europe PMC XML)
- **Veri seti(leri):** BUS-BRA (eğitim, iç CV); BUSI (yalnızca dış test)
- **Görev:** segmentasyon (+ XAI)
- **Yöntem (2–3 cümle):** CNN tabanlı hiyerarşik enkoderin öznitelikleri paralel Mamba ve Transformer dallarına gider; Adaptive Feature Fusion Module dalları birleştirir, ardından yoğun iç içe dekoder ve sınır duyarlı bileşik kayıp gelir. 256×256 giriş, AdamW (lr 1e-4), batch 16, en çok 100 epoch, erken durdurma (sabır 30), yatay flip/±15° döndürme/afin artırma. Dokuz mimari aynı protokolle eğitildi; nnU-Net v2 kendi otomatik protokolüyle (1000 epoch, SGD, 384×320).
- **Sonuçlar:** BUS-BRA 5-fold, DSC (ort. ± SD) / IoU / HD95 (px) (Tablo 3): CMT-BUSNet 0.9037 ± 0.0047 / 0.8348 / 10.07; nnU-Net v2 0.9108 ± 0.0031 / 0.8462 / 13.54; U-Net++ 0.9030 ± 0.0056 / 0.8335 / 9.64; **U-Net 0.9007 ± 0.0060 / 0.8310 / 10.0**; **DeepLabV3+ 0.8990 ± 0.0076 / 0.8267 / 9.49**; Swin-UNet 0.8983 ± 0.0060 / 0.8271 / 10.04; SegNet 0.8808 ± 0.0054; TransUNet 0.8778 ± 0.0061; VM-UNet 0.8463 ± 0.0068; Attention U-Net 0.8149 ± 0.0103 / 0.7120 / 36.41. BUS-BRA → BUSI sıfır-atış (Bölüm 4.8 / 5.3): CMT-BUSNet DSC 0.6709 ± 0.0227; nnU-Net v2 0.5579; U-Net 0.5172; U-Net++ 0.4818; **DeepLabV3+ 0.0978**.
- **Değerlendirme protokolü:** Veri setinin resmi 5-fold bölmeleri (Bölüm 3.1); mean ± SD; HD95 256×256'ya yeniden boyutlandırma sonrası piksel; iç validation kümesinin nasıl kurulduğu tanımlanmamış; hasta düzeyi: evet (test tarafı). Makale foldları 'image-disjoint' sayıp hasta ayrıklığının garanti edilmediğini yazıyor; resmi CSV kontrolümüz test foldlarının hasta ayrık olduğunu gösteriyor
- **Bizim projeyle ilişkisi:** **Segmentasyon için ana kıyas çapası** (Deneysel Sonuçlar): aynı resmi protokol, mean ± SD, her iki mimarimiz (U-Net, DeepLabV3+) tek protokolde. Ayrıca Yöntem 3.7 (resmi foldlar) ve Tartışma (BUSI'ye alan kayması).
- **Eksikliği / sınırlılığı:** Veri seti tablosunda (Tablo 2) hatalar: BUS-BRA'yı 1.125 benign / 750 malign (gerçek 1.268 / 607), 'birden fazla uzman radyolog' (A1: tek ultrasonografist) ve '~500×500' (gerçek genişlik 240–579 px) olarak veriyor. IoU/HD95 için SD yok (%95 GA verilmiş); nnU-Net karşılaştırması protokol eşleşmemiş.

#### [A3] Resmi foldlarda çapraz veri seti sınıflandırma kıyası (Ramollari vd., 2026)
- **APA 7 künyesi:** Ramollari, E., Vajjhala, N. R., Kumar, R., Ramchandani, K., Mahraj, R., & Hussain, K. (2026). Breast ultrasound classification under cross-dataset shift: A multi-seed benchmark of convolutional networks, a vision transformer, and a self-supervised foundation model. *Algorithms, 19*(11), 1011. https://doi.org/10.3390/a19111011
- **DOI:** 10.3390/a19111011
- **Tür:** dergi (MDPI, açık erişim; tam metin kısmen okundu — Tablo 4 ve Tablo S5 görüntülenemedi)
- **Veri seti(leri):** BUS-BRA (geliştirme, 1.875 görüntü); BUSI (dış test, normal ve iki etiket çakışmalı kopya çıkarıldıktan sonra 645 görüntü)
- **Görev:** sınıflandırma (benign/malign + dış aktarım ve kalibrasyon)
- **Yöntem (2–3 cümle):** ResNet-50, EfficientNet-B0, ViT-B/16 ve öz-denetimli DINOv2 tek bir tarifle ince ayarlandı: tam kare, en-boy oranı korunmadan 224×224, ImageNet normalizasyonu, yatay flip/±10° döndürme/öteleme/ölçek/parlaklık-kontrast, ters frekans sınıf ağırlıkları, AdamW 30 epoch, validation makro-F1 ile checkpoint, validation'da sıcaklık ölçekleme, eşik 0.5. DINOv2 lezyon kırpma ablasyonu tek tohumla (§3.1–3.3).
- **Sonuçlar:** Resmi foldlar, 5 fold ort. ± SD (§4.1, Tablo 3–4): ResNet-50 AUROC 0.865 ± 0.025, AUPRC 0.774 ± 0.043, dengeli doğruluk 0.775 ± 0.024, MCC 0.559 ± 0.044, Brier 0.136 ± 0.012; EfficientNet-B0 AUROC 0.835 ± 0.044; ViT-B/16 0.826 ± 0.031; DINOv2 (tam kare) 0.544 ± 0.024. Dış BUSI AUROC: ResNet-50 0.843 ± 0.015 (sens 0.785, spec 0.731), ViT 0.827 ± 0.011, EfficientNet-B0 0.813 ± 0.010. DINOv2 kırpma ablasyonu (tohum 42, Tablo 10): AUROC 0.498 → 0.855. Resmi foldlardaki accuracy/sens/spec/F1 (Tablo 4, Tablo S5) **çıkarılamadı**.
- **Güncelleme (2026-12-08, tam metin okundu):** Tablo 3 (s. 15): resmi foldlarda ResNet-50 AUROC **0.865 ± 0.025**, EfficientNet-B0 0.835 ± 0.044, ViT-B/16 0.826 ± 0.031. Tablo 4 (s. 15, 0.5 eşiğinde): ResNet-50 ACC 0.808 ± 0.016, balanced ACC 0.775 ± 0.024, macro-F1 0.778 ± 0.021, **SEN 0.681 ± 0.047**, SPEC 0.869 ± 0.012, MCC 0.559 ± 0.044. Girdi **tam görüntü** (ROI değil). Duyarlılık 0.5 eşiğinde düşük → eşiğin validation'da seçilmesi gerekçesi.
- **Değerlendirme protokolü:** Beş resmi BUS-BRA foldu sırayla test; kalan foldlar vaka düzeyinde 85/15 eğitim/validation; fold başına 3 tohum = model başına 15 koşu; ikinci protokol olarak vaka gruplu 70/15/15 tekrarlı hold-out; hasta düzeyi: evet (resmi foldlar üzerinden; makale 'case' = hasta olduğunu açıkça yazmıyor)
- **Bizim projeyle ilişkisi:** **Sınıflandırma için en yakın protokol eşleşmesi ve uçtan uca CNN kolumuzun ana kıyası** (Deneysel Sonuçlar). Yöntem 3.7: resmi foldlar ve yalnızca validation'da eşik/kalibrasyon seçimi için emsal.
- **Eksikliği / sınırlılığı:** Yalnızca tam kare giriş ve en-boy oranını bozan 224×224; tek dış kohort; kırpma ablasyonu tek tohum ve uzman (GT) kırpmalarıyla; makale çok uzun olduğundan yazarların sınırlılıklar bölümü (§5.7) kısmen okundu.

#### [A4] Maske koşullu EfficientNet-B3, hasta düzeyinde bölme (Shawareb & Owda, 2026)
- **APA 7 künyesi:** Shawareb, N. I. A. A.-L., & Owda, A. Y. (2026). A mask-conditioned deep-learning framework with quantitatively evaluated attention for benign–malignant classification of breast ultrasound images. *Diseases, 14*(12), 447. https://doi.org/10.3390/diseases14120447
- **DOI:** 10.3390/diseases14120447
- **Tür:** dergi (MDPI, açık erişim; tam metin okundu)
- **Veri seti(leri):** BUS-BRA (1.875 görüntü, 1.064 hasta); BUSI (dış küme)
- **Görev:** sınıflandırma (segmentasyon yalnızca otomatik maske girdisi olarak)
- **Yöntem (2–3 cümle):** EfficientNet-B3, RGB görüntü + 4. kanal olarak lezyon maskesi alır; giriş BBOX çevresinde 0.3 paylı ROI kırpması, 300×300. Dengesizlik için ağırlıklı örnekleyici, sınıf ağırlıkları, focal loss (γ = 2) ve etiket yumuşatma; çalışma noktası validation'da seçildi. Ablasyonlar: yalnızca ROI (3 tohum), sıfırlanmış maske, bozulmuş maske, EfficientNet-B3 enkoderli U-Net'ten otomatik maske (§3).
- **Sonuçlar:** Ana model (Özet; §4.2, Tablo 6–7): accuracy 0.870 (%95 GA 0.816–0.917), AUC 0.903 (0.844–0.952), sensitivity 0.739, specificity 0.929. Maske vs yalnızca ROI (Tablo 4): AUC 0.900 vs 0.903, ΔAUC −0.004 (GA −0.026 – +0.019), p = 0.77; sıfır maske AUC 0.847. Otomatik maske (Tablo 10): U-Net BUS-BRA Dice 0.912, sınıflandırma AUC 0.849'a düştü (Δ −0.054); uzman + tahmin maskeleriyle ince ayarla 0.877. Validation'da %90/%95 hedeflenen duyarlılık testte 0.773 ve 0.875 kaldı (Tablo 8). BI-RADS hata dökümü (Tartışma, betimsel): BI-RADS 2–3 etiketli 12 malign lezyonun 11'i kaçırıldı; 26 BI-RADS 5 lezyonun hiçbiri kaçırılmadı.
- **Değerlendirme protokolü:** Tek hasta düzeyinde 70/15/15 bölme (tohum 42); resmi foldlar kullanılmadı; BUS-BRA test seti 285 görüntü (197 benign, 88 malign); hasta düzeyi: evet (yazarlar hiçbir hastanın bölmeler arasında geçmediğini kontrol etmiş)
- **Bizim projeyle ilişkisi:** Segmentasyon → sınıflandırma hattımız için en güçlü doğrudan kanıt: ROI kırpmasına maske eklemek katkı sağlamıyor, otomatik segmentasyon hatası AUC'ye yansıyor (~0.05). BI-RADS hata dökümü alt grup analizimiz için şablon (BI-RADS yalnızca analizde, girdi değil — kural 4 ile uyumlu). Yöntem 3.2 (ROI girişi), Deneysel Sonuçlar, İlgili Çalışmalar.
- **Eksikliği / sınırlılığı:** Tek bölme (GA'lar yalnızca test örneklemesini yansıtır, bölme varyansını değil); ana sonuçlar testte uzman maskesi/BBOX kullanıyor (tam otomatik hatla kıyaslanamaz); BI-RADS analizi istatistiksiz.

#### [A5] DDTransUNet — çift dallı Transformer-CNN hibrit (Zhang vd., 2024)
- **APA 7 künyesi:** Zhang, C., Wang, L., Wei, G., Kong, Z., & Qiu, M. (2024). A dual-branch and dual attention transformer and CNN hybrid network for ultrasound image segmentation. *Frontiers in Physiology, 15*, Article 1432987. https://doi.org/10.3389/fphys.2024.1432987
- **DOI:** 10.3389/fphys.2024.1432987
- **Tür:** dergi (açık erişim; tam metin okundu)
- **Veri seti(leri):** TN3K (tiroid), BUS-BRA, CAMUS (eko)
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Swin Transformer (küresel bağlam) ve CNN (yerel ayrıntı) olmak üzere iki enkoder dallı U-biçimli ağ; Global Spatial + Global Channel Attention ve dalları birleştiren Cross Attention Fusion modülü. Sıfırdan eğitim, 256×256, Adam (lr 1e-4, kosinüs), batch 8, 200 epoch, BCE + Dice kaybı (Bölüm 4.3).
- **Sonuçlar:** BUS-BRA (Tablo 2), IoU / Dice / HD95 ('mm'): DDTransUNet 80.75 / 88.23 / 8.12 (ACC %98.00, piksel); U-Net 79.33 / 87.00 / 10.10; UNet++ 79.02 / 86.74 / 11.69; ResUNet++ 79.30 / 86.90; TransUNet (R50-ViT) 79.94 / 87.08; Swin-Unet 63.02 / 73.87; MTUNet 79.74 / 87.53; MISSFormer 75.85 / 84.16.
- **Değerlendirme protokolü:** Tek bölme, 1.500 eğitim / 375 test (80/20); k-fold yok; resmi foldlar belirtilmemiş; tek koşu, SD yok; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar + Deneysel Sonuçlar (Transformer hibrit referans noktası; tek bölmede U-Net Dice 0.870).
- **Eksikliği / sınırlılığı:** Resmi olmayan tek bölme, SD yok; HD95 'mm' verilmiş ama BUS-BRA'da piksel aralığı yok (birim şüpheli); tüm temel modellerin aynı bölmede yeniden eğitildiği açıkça yazılmamış.

#### [A6] Mamba tabanlı meme tümörü segmentasyonu, SAM-VMamba (Wei vd., 2025)
- **APA 7 künyesi:** Wei, W., Wu, J., & Shao, G. (2025). Research on breast tumor segmentation based on the Mamba architecture. *Frontiers in Oncology, 15*, Article 1672274. https://doi.org/10.3389/fonc.2025.1672274
- **DOI:** 10.3389/fonc.2025.1672274
- **Tür:** dergi (açık erişim; tam metin okundu)
- **Veri seti(leri):** BUSI, BUS-BRA
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** VMamba blokları U-Net, U-Net++, DeepLabV3+ ve SAM'e eklenerek VM-UNet, VM-UNet++, Deep-VMamba ve SAM-VMamba (SAM ViT-B ağırlıklarıyla başlatılan) elde edildi. AdamW, kosinüs LR, batch 24, en çok 100 epoch; verimlilik kıyası için 512×512.
- **Sonuçlar:** BUS-BRA (Tablo 4), Dice % / IoU %: U-Net 82.10 / 73.52; U-Net++ 84.88 / 76.28; **DeepLabV3+ 86.43 / 77.98**; VM-UNet 85.69 / 77.19; SAM-Med2D 88.68 / 80.05; VM-UNet++ 86.35 / 78.01; Deep-VMamba 87.16 / 79.01; SAM-VMamba 90.25 / 82.54. HD95 yok.
- **Değerlendirme protokolü:** Bölme oranı belirtilmemiş; resmi foldlar belirtilmemiş; koşu sayısı ve SD yok; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar + Deneysel Sonuçlar: burada DeepLabV3+ U-Net'i 4.3 puan geçiyor — A2'nin tersi; protokol/uygulamanın sıralamayı nasıl değiştirdiğine örnek.
- **Eksikliği / sınırlılığı:** Bölme tanımsız, varyans yok; Sonuç bölümü BUSI ve BUS-BRA Dice değerlerini karıştırıyor (BUS-BRA için 90.62 diyor, Tablo 4'te 90.25) — Tablo 4 değerleri kullanılmalı.

#### [A7] TRAM-UNet (Zhou & Sumi, 2025) — yalnızca özet
- **APA 7 künyesi:** Zhou, J., & Sumi, C. (2025). TRAM-UNet: Transformer and region attention module based U-Net for breast ultrasound image segmentation. In *2025 47th Annual International Conference of the IEEE Engineering in Medicine and Biology Society (EMBC)* (pp. 1–4). IEEE. https://doi.org/10.1109/EMBC58623.2025.11253082
- **DOI:** 10.1109/EMBC58623.2025.11253082
- **Tür:** konferans (**yalnızca özet**)
- **Veri seti(leri):** BUS-BRA, BUSI, BLUI
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Transformer blokları ve sınır iyileştirme için Region Attention Module (RAM) içeren U-Net (özet).
- **Sonuçlar:** Ortalama Dice (Özet): BUS-BRA **%88.56 ± 0.91**; BUSI %84.68 ± 1.20; BLUI %83.96 ± 1.34; U-Net ve U-Net + Transformer'a göre anlamlı kazanç.
- **Değerlendirme protokolü:** '±' tekrarlı koşu ya da fold ima ediyor, ayrıntı özette yok; resmi foldlar belirtilmemiş; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (mean ± std veren karşılaştırıcı).
- **Eksikliği / sınırlılığı:** Yalnızca özet; IoU, HD95 ve protokol bilinmiyor; 4 sayfalık konferans makalesi.

#### [A8] Swin-DeepLabV3 (Cao Minh vd., 2026) — özet + GitHub
- **APA 7 künyesi:** Cao Minh, T., Tan, H. M., Cao-van, K., Thong, N. H., Truong, S. D., Truong, T. N. M., Nguyen, D. T., & Huynh, T. A. (2026). Swin-DeepLabV3: Enhanced semantic segmentation through global-local feature fusion using Swin Transformer and atrous spatial pyramid pooling. *IEEE Access, 14*, 129256–129272. https://doi.org/10.1109/ACCESS.2026.3722618
- **DOI:** 10.1109/ACCESS.2026.3722618
- **Tür:** dergi (açık erişim; **yalnızca özet** + yazarların GitHub README'si — IEEE tam metni alınamadı)
- **Veri seti(leri):** BUSI, BUS-B (Dataset B), BUS-BRA
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Hiyerarşik Swin Transformer enkoder, darboğazda ASPP bağlam modülü ve atlama bağlantılı hafif dekoder; Transformer omurgalı DeepLabV3 tarzı tasarım (özet).
- **Sonuçlar:** En iyi Dice (Özet + README): BUS-BRA **%88.49**; BUS-B %83.54; BUSI %77.13. IoU/HD95 verilmemiş.
- **Değerlendirme protokolü:** '5-fold cross-validation' (özet); resmi foldlar belirtilmemiş; README'deki BUS-BRA ön-işlem betiği tek X_train/X_test bölmesi ve --val-split 0.1 yazıyor → özel bölme (çıkarım); hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar / Tartışma — DeepLabV3+ kolumuz için BUS-BRA'da ASPP tabanlı model.
- **Eksikliği / sınırlılığı:** Tam metin okunamadı; temel model tabloları görülmedi.

#### [A9] LKCAU-Net (Jiang vd., 2026) — yalnızca özet
- **APA 7 künyesi:** Jiang, L., Zheng, Y., & Huang, A. (2026). LKCAU-Net: A large kernel coordinated attention U-Net for breast tumors segmentation in ultrasound images. *Ultrasonic Imaging*. Advance online publication. https://doi.org/10.1177/01617346261463796
- **DOI:** 10.1177/01617346261463796
- **Tür:** dergi (çevrimiçi önyayın 06.07.2026; cilt/sayı/sayfa bilinmiyor; **yalnızca özet**)
- **Veri seti(leri):** BUSI, Dataset B, BUS-BRA, QAMEBI
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Large Kernel Coordinate Attention (LKCA) ve ASPP modüllü derin U-Net; küresel-yerel çok ölçekli füzyon (özet).
- **Sonuçlar:** BUS-BRA (Özet): Dice **0.9085**, Jaccard 0.8402, precision 0.9206, recall 0.9057, specificity 0.9964 (piksel düzeyi). BUSI Dice 0.7973; Dataset B 0.8215; QAMEBI 0.8815.
- **Değerlendirme protokolü:** Özette yok (bölme, fold, SD bilinmiyor); hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar / Deneysel Sonuçlar (nnU-Net dışı en yüksek tekil Dice, ama protokol bilinmiyor).
- **Eksikliği / sınırlılığı:** Yalnızca özet. QAMEBI sonucu iç tutarsız (Dice 0.8815 ile Jaccard 0.8770; tek maske için Jaccard = Dice/(2−Dice) ≈ 0.788) → raporlama tutarsızlığı; sayılara temkinle yaklaşılmalı.

#### [A10] DAUS-Net — tarayıcıdan bağımsız alan genellemesi (Lee vd., 2026) — yalnızca özet
- **APA 7 künyesi:** Lee, S., Jung, D., Guezzi, N., Nam, S., & Yu, J. (2026). DAUS-Net: Toward ultrasound scanner-agnostic domain generalized robust and accurate segmentation. *Ultrasonic Imaging, 48*(3), 201–214. https://doi.org/10.1177/01617346251388454
- **DOI:** 10.1177/01617346251388454
- **Tür:** dergi (çevrimiçi 25.12.2025; **yalnızca özet**)
- **Veri seti(leri):** Farklı tarayıcılardan üç açık veri seti; BUS-BRA görülmemiş test seti (diğer ikisi özette adlandırılmamış)
- **Görev:** segmentasyon (alan genellemesi)
- **Yöntem (2–3 cümle):** Enkoder katmanlarında gizli uzayda Deep Frequency Filtering (DFF) uygulayan U-Net; stil özniteliklerini gidermek için batch normalizasyon yerine instance normalizasyon (özet).
- **Sonuçlar:** Görülmemiş BUS-BRA'da (Özet): DAUS-Net Dice 0.76 vs geleneksel U-Net 0.61.
- **Değerlendirme protokolü:** Çapraz veri seti; BUS-BRA eğitimde hiç görülmüyor; hasta düzeyi: uygulanamaz (tamamen dış test)
- **Bizim projeyle ilişkisi:** Giriş ve Tartışma (cihaz/alan kayması; BUS-BRA'nın kendisi 4 tarayıcı içeriyor); sınırlılıklar/gelecek çalışma: dış doğrulama.
- **Eksikliği / sınırlılığı:** Yalnızca özet (SAGE paywall); kaynak veri setleri ve IoU/HD95 bilinmiyor.

#### [A11] Boundary-Interior Ratio — CNN ve Mamba segmentasyonunun değerlendirmesi (Al-Hejri vd., 2026) — yalnızca özet
- **APA 7 künyesi:** Al-Hejri, A. M., Ghaban, W., Alshamrani, S. S., AlGhamdi, A. S., & Senan, E. M. (2026). Boundary-interior ratio: A spatially decomposed evaluation framework for CNN and mamba-based breast ultrasound segmentation. *Scientific Reports, 16*, Article 33867. https://doi.org/10.1038/s41598-026-68828-5
- **DOI:** 10.1038/s41598-026-68828-5
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** Eğitim havuzu BUSI + BUS-BRA + BUS-UC (3.333 görüntü); dış test BrEaST, BLUI, BUS-UCLM (n = 748)
- **Görev:** segmentasyon + değerlendirme metriği
- **Yöntem (2–3 cümle):** U-Net (ResNet-34 enkoder), Vision Mamba ve VM-UNet kıyaslanıyor; Boundary-Interior Ratio (BIR) ve Grad-CAM tabanlı BIAR öneriliyor; dört varyantlı ablasyon (özet).
- **Sonuçlar:** Havuzlanmış veri, BUS-BRA'ya özgü değil (Özet): U-Net iç Dice 0.874, dış ortalama Dice 0.771; BIR: U-Net 0.683, VM-UNet 0.707, Vision Mamba 0.722; ablasyonda VSS blokları çıkarılınca Dice 0.777 → 0.832, HD95 18.75 → 12.61 px.
- **Değerlendirme protokolü:** Havuzlanmış çok veri setli eğitim + dış test merkezleri; iç bölme özette yok; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Tartışma (sınır vs iç bölge değerlendirmesi; CNN U-Net hâlâ güçlü); Dice yanında HD95 raporlamayı destekliyor.
- **Eksikliği / sınırlılığı:** Yalnızca özet; BUS-BRA'ya özgü sayı yok.

#### [A12] Veri setleri arası genelleme için PCA (Schmidt & Overhoff, 2025) — preprint
- **APA 7 künyesi:** Schmidt, C., & Overhoff, H. M. (2025). *PCA for enhanced cross-dataset generalizability in breast ultrasound tumor segmentation* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2505.23587
- **DOI:** 10.48550/arXiv.2505.23587
- **Tür:** **preprint** (arXiv v1, 29.05.2025; Semantic Scholar 'Computer Science Research Notes' diyor, yayın doğrulanmadı; tam metin HTML okundu)
- **Veri seti(leri):** Ardakani, BrEaST, BUS_UC, BUSI, BUSBRA, BUSI_WHU (toplam 3.983 görüntü)
- **Görev:** segmentasyon (veri setleri arası)
- **Yöntem (2–3 cümle):** Her veri seti PCA ile (~%90 varyans) yeniden kurulup 6 özgün + 6 PCA veri setinde U-Net eğitiliyor; her model diğer beş veri setinde test ediliyor.
- **Sonuçlar:** BUS-BRA ile ilgili recall (Tablo 2): iç BUS-BRA 0.85 (özgün) vs 0.80 (PCA); BUS-BRA → diğerleri 0.67–0.88; diğerleri → BUS-BRA (özgün → PCA): Ardakani 0.63→0.65, BrEaST 0.48→0.66, BUS_UC 0.61→0.68, BUSI 0.54→0.64, BUSI_WHU 0.71→0.74. Veri seti başına Dice yok; yalnızca toplu Dice 0.50 ± 0.06 → 0.58 ± 0.06 (en zor çiftler; Özet).
- **Değerlendirme protokolü:** Rastgele 70/10/20 bölme (random_state 42); Tablo 1 BUSBRA'yı 722 + 342 = 1.064 (hasta sayısı) olarak listeliyor — hasta başına tek görüntü kullanılmış olabilir, belirsiz; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Tartışma (başka yerde eğitilen modeller BUS-BRA'da yalnızca 0.48–0.71 recall'a ulaşıyor).
- **Eksikliği / sınırlılığı:** Preprint; veri seti başına Dice yok; sütun gruplaması düzleştirilmiş HTML tablodan okundu (alıntıdan önce PDF ile kontrol).

#### [A13] Hasta sızıntısına duyarlı çapraz veri seti kıyası (Wang, 2026)
- **APA 7 künyesi:** Wang, L. (2026). Breast ultrasound AI under dataset shift: A patient-leakage-aware benchmark. *Diagnostics, 16*(10), 1537. https://doi.org/10.3390/diagnostics16101537
- **DOI:** 10.3390/diagnostics16101537
- **Tür:** dergi (MDPI; tam metin okundu)
- **Veri seti(leri):** BUSI, BUS-UCLM, BUS-BRA, BrEaST
- **Görev:** sınıflandırma (benign/malign; normal görüntüler ana sonuçtan hariç)
- **Yöntem (2–3 cümle):** ImageNet ön-eğitimli EfficientNet-B0 (224 px) ve ViT-B/16 (384 px); girişler tüm görüntü vs anotasyon BBOX'ından %12 paylı lezyon merkezli ROI. İkili veri setleri arası testler, sıcaklık ölçekleme ve %0/10/12/20 pay duyarlılığı (§2.2).
- **Sonuçlar:** Tüm veri setleri (Özet): iç → dış ortalama AUROC 0.801 → 0.719, dengeli doğruluk 0.723 → 0.635. ROI vs tüm görüntü (Özet): dış ortalama AUROC 0.666 → 0.805, dengeli doğruluk 0.594 → 0.713. En iyi dış ayar (Tablo 4): BUS-BRA'da eğitilip BUSI'de test, ViT-ROI AUROC 0.905 / dengeli doğruluk 0.815; CNN-ROI 0.896 / 0.815. Pay analizinde anlamlı fark yok (Tablo 6). BUS-BRA iç sonuçları okunan metinde görülmedi. Kaliperler tartışılmıyor.
- **Değerlendirme protokolü:** 'Hasta düzeyinde' 70/10/20 iç bölmeler, 5 tohum; çapraz testlerde kaynak 85/15, hedefin tamamında test; resmi foldlar kullanılmadı; hasta düzeyi: iddia: evet; BUS-BRA için fiilen hayır (1.875 görüntü için 1.875 benzersiz hasta kimliği sayıyor, 'near image-level' diyor; gerçekte 1.064 hasta)
- **Bizim projeyle ilişkisi:** ROI kırpmayı (Yöntem 3.2) ve çapraz veri seti genellemesini (Tartışma) destekler; hasta kimliği hatası Yöntem bölümünde uyarıcı örnek.
- **Eksikliği / sınırlılığı:** BUS-BRA hasta kimliği hatası; mimari ve çözünürlük karışık; kopya taraması yok; sens/spec/F1 görünen metinde yok.

#### [A14] Lezyon içi/çevresi doku ve transfer öğrenme (Nastase vd., 2024)
- **APA 7 künyesi:** Nastase, I.-N. A., Moldovanu, S., Biswas, K. C., & Moraru, L. (2024). Role of inter- and extra-lesion tissue, transfer learning, and fine-tuning in the robust classification of breast lesions. *Scientific Reports, 14*(1), 22754. https://doi.org/10.1038/s41598-024-74316-5
- **DOI:** 10.1038/s41598-024-74316-5
- **Tür:** dergi (açık erişim, PMC11448494; tam metin okundu)
- **Veri seti(leri):** BUS-BRA (eğitim/test); BUSI (görülmemiş test)
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Uzman (GT) maskesinden lezyon bölgesi 10 px disk ile aşındırılıyor (yalnızca lezyon içi) ya da genişletiliyor (lezyon + çevre halkası); 160×160. MobileNetV2, VGG16 ve EfficientNet-B7 ile transfer öğrenme ve ince ayar.
- **Sonuçlar:** Dilasyonla BUS-BRA test AUC (metin): VGG16 0.954, EfficientNet-B7 0.994, MobileNetV2 0.8974. BUSI'de VGG16 ve EfficientNet-B7 AUC 1.00 (Özet). Erozyonlu girişle BUSI accuracy (Tablo 3): 0.9406 / 0.9312 / 0.9593. Ort. ± SD yok; tek koşu.
- **Değerlendirme protokolü:** Rastgele 70/30 eğitim/test ('images were randomly assigned'); validation yok, k-fold yok; ince ayar hiperparametreleri bölümler arasında tutarsız; hasta düzeyi: hayır (görüntü düzeyi)
- **Bizim projeyle ilişkisi:** Çevre dokusunun tanısal bilgi taşıdığı fikrini destekler (ROI payı; İlgili Çalışmalar). Görüntü düzeyi bölme + GT-maske ROI ile şişmiş sonuç örneği (Tartışma).
- **Eksikliği / sınırlılığı:** Görüntü düzeyi rastgele bölme; testte uzman maskesinden ROI; validation yok; tek koşu; iç tutarsızlıklar.

#### [A15] NMTNet — ortak segmentasyon + sınıflandırma (Yang vd., 2025)
- **APA 7 künyesi:** Yang, X., Wang, Y., & Sui, L. (2025). NMTNet: A multi-task deep learning network for joint segmentation and classification of breast tumors. *Journal of Imaging Informatics in Medicine, 38*(6), 3548–3567. https://doi.org/10.1007/s10278-025-01440-7
- **DOI:** 10.1007/s10278-025-01440-7
- **Tür:** dergi (PMC12701106; tam metin okundu)
- **Veri seti(leri):** 'BUD' havuzu, 3.593 görüntü: BUSI (647 lezyon görüntüsü), **BUS-BRA (1.875; 1.268 benign / 607 malign)**, BUS_UC (811), BUET_BUSD (260); ayrıca meme MR seti
- **Görev:** ikisi (çok görevli)
- **Yöntem (2–3 cümle):** Paylaşılan ResNet18 enkoder, lezyon bölgesi iyileştirme (LRE) modüllü U-biçimli segmentasyon dalını besliyor; enkoderde çok ölçekli füzyon kanal iyileştirme (MFCR); ince taneli sınıflandırma dalı segmentasyon özniteliklerini yeniden kullanıyor. Kayıp ağırlığı λ = 0.7 elle seçilmiş.
- **Sonuçlar:** Havuzlanmış BUD, tek bölme: segmentasyon Dice %90.30, Jaccard %84.70 (Tablo 2); sınıflandırma accuracy %87.50, precision %87.62, recall %87.01, F1 %87.54 (Tablo 5); specificity ve AUC yok, SD yok. Ablasyon (Tablo 9): omurga %84.44 → + MFCR %85.28 → + MFCR + segmentasyon dalı %85.28 → + MFCR + sınıflandırma dalı %85.83 → tam NMTNet %87.50.
- **Değerlendirme protokolü:** Havuz üzerinde 8:1:1 eğitim/validation/test; beş-fold CV ayrıca raporlanmış; resmi BUS-BRA foldları yok; BUS-BRA'ya özgü sonuç yok; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** BUS-BRA verisi içeren bulunabilen tek hakemli çok görevli çalışma; segmentasyon özniteliklerini yeniden kullanmanın küçük kazancı (+1.67 puan). İlgili Çalışmalar (çok görevli modeller).
- **Eksikliği / sınırlılığı:** Havuzlanmış veri, BUS-BRA'ya özgü sonuç yok; bölme düzeyi belirtilmemiş; SD/AUC/specificity yok; λ test sonuçlarıyla (Tablo 10) eşleşiyor → test setinde seçim dışlanamıyor.

#### [A16] Cihaza özgü konformal güvenilirlik (Kinalioglu, 2026)
- **APA 7 künyesi:** Kinalioglu, I. H. (2026). Device-specific conformal reliability under scanner-level acquisition shift in breast ultrasound CAD. *Medical Engineering & Physics, 147*(10), 105009. https://doi.org/10.1088/1873-4030/aeb029
- **DOI:** 10.1088/1873-4030/aeb029
- **Tür:** dergi (Crossref yayıncı: IOP Publishing; ilk taramada yalnızca özet, 2026-12-08'de tam metin okundu, PDF `data/papers/`)
- **Veri seti(leri):** BUS-BRA
- **Görev:** sınıflandırma (tarayıcı kaymasında konformal tahmin)
- **Yöntem (2–3 cümle):** Üç konformal yöntem ve bir çekimser (abstention) temel model, EfficientNet-B0, ResNet-50 ve ConvNeXt-Tiny ile BUS-BRA'nın bir-cihazı-dışarıda-bırak bölmelerinde test edildi; hasta kümeli bootstrap ve hasta toplu analizlerle sağlamlık kontrolü (özet).
- **Sonuçlar:** EfficientNet-B0, Mondrian konformal, α = 0.05 (Özet): malign küme kaçırma oranı GE Logiq 7'de 0.004, GE Logiq 5'te 0.002, **Toshiba'da 0.244** (hasta kümeli %95 GA 0.140–0.359); 10 Toshiba hedef örneğiyle yeniden kalibrasyon kaçırmayı 0.057'ye indirdi ama çekimserlik 0.603'e çıktı. AUC/accuracy özette yok.
- **Güncelleme (2026-12-08, tam metin okundu):** Sayılar Özet'te (s. 1) doğru. **Bağlam önemli:** 0.244, normal eğitilmiş bir modelin hata oranı değil; *cihaz-dışarıda-bırak* (LODO: model diğer cihazlarla eğitilip Toshiba'da test edilir) senaryosunda **konformal tahmin kümesinin** malign kaçırma oranı. Makalede "Toshiba'da model malignlerin %24'ünü kaçırıyor" diye yazılmamalı.
- **Değerlendirme protokolü:** Bir-cihazı-dışarıda-bırak; kaynak bölmeler ve hedef kalibrasyon/test bölmeleri hasta ayrık; hasta düzeyi: evet
- **Bizim projeyle ilişkisi:** BUS-BRA içinde **cihaz bazında** analiz yapan bulunabilen tek çalışma; Toshiba alt kümesi farklı davranıyor. Tartışma (cihaz alt grubu) ve cihaza göre tabakalama yaparsak Yöntem.
- **Eksikliği / sınırlılığı:** Odak ayırt edicilik değil kapsama/güvenilirlik.

#### [A17] SLIC süperpiksel + düğüm tabanlı GCN (Trang vd., 2024) — yalnızca özet
- **APA 7 künyesi:** Trang, K., Ting, F. F., Vuong, B. Q., & Ting, C.-M. (2024). Node-based graph convolutional network with SLIC method for breast cancer ultrasound images classification. *IEEE Access, 12*, 171036–171054. https://doi.org/10.1109/ACCESS.2024.3488188
- **DOI:** 10.1109/ACCESS.2024.3488188
- **Tür:** dergi (**yalnızca özet**; IEEE Xplore boş sayfa döndürdü)
- **Veri seti(leri):** BUSI, BUS-BRA
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** SLIC süperpikselleri renk benzerliği ve uzamsal yakınlıkla bağlanan graf düğümlerine dönüştürülüyor; çok katmanlı GCN düğümleri sınıflandırıyor, düğümler üzerinde oylama görüntü etiketini veriyor (özet).
- **Sonuçlar:** Accuracy (Özet): **BUS-BRA %98.40**, BUSI %98.73.
- **Değerlendirme protokolü:** bilinmiyor; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** BUS-BRA'da çok yüksek rapor edilmiş değer örneği; İlgili Çalışmalar'da temkinle.
- **Eksikliği / sınırlılığı:** Protokol kontrol edilemedi; değer hasta düzeyi temel modellerin (A3) çok üstünde → görüntü düzeyi bölme/sızıntı düşündürür (doğrulanmadı).

#### [A18] ViT + DeiT topluluğu, BUS-BRA'da BI-RADS sınıflandırması dahil (Al-Tam vd., 2026)
- **APA 7 künyesi:** Al-Tam, R. M., Al-Hejri, A. M., Hashim, F. A., Narangale, S. M., Al-Antari, M. A., & Alzakari, S. A. (2026). An interpretable ensemble transformer framework for breast cancer detection in ultrasound images. *Diagnostics, 16*(4), 622. https://doi.org/10.3390/diagnostics16040622
- **DOI:** 10.3390/diagnostics16040622
- **Tür:** dergi (MDPI; tam metin okundu)
- **Veri seti(leri):** BUSI (geliştirme); BrEaST, **BUS-BRA**, BUSI_WHU
- **Görev:** sınıflandırma (ikili, 3 sınıf; BUS-BRA'da BI-RADS 2–5 — **BI-RADS hedef olarak**)
- **Yöntem (2–3 cümle):** DeiT ve ViT öznitelikleri birleştirme (concatenation) ile kaynaştırılıyor; ön-işlem, artırma ve Grad-CAM; VGG16, ResNet50, DenseNet201, Swin ve BEiT ile kıyas.
- **Sonuçlar:** Özet; Tablo 6–7: BUS-BRA ikili accuracy %86.77, AUC %85.90; BUS-BRA BI-RADS 2–5 accuracy %76.68, AUC %84.59. BUS-BRA sens/spec/F1 okunan metinde yok.
- **Değerlendirme protokolü:** §4.5 her veri setinin 80/20 bölündüğünü söylüyor, özet ise 'dış doğrulama' diyor; BUSI protokolü de çelişkili (80/20 vs 5-fold); hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (Transformer temel modeli); görüntüden BI-RADS tahmininin patolojiden zor olduğunu gösterir. **BI-RADS'ı eğitim hedefi olarak kullanır** — girdi değil; bizim kural 4'ümüzle çelişmez ama ayrım açıkça yazılmalı.
- **Eksikliği / sınırlılığı:** Çelişkili protokol tanımları; BUS-BRA sınıf sayıları tutarsız (1.286 + 607 = 1.893 ≠ 1.875); SD yok.

#### [A19] Çok merkezli genelleme ve hasta düzeyi sızıntı (Hebboul vd., 2026) — yalnızca özet
- **APA 7 künyesi:** Hebboul, A., Maalem, S., Kahil, M. S., & Derdour, M. (2026). Multi-center generalization in breast ultrasound deep learning: Patient-level data leakage and cross-dataset evaluation. In *2026 8th International Conference on Pattern Analysis and Intelligent Systems (PAIS)* (pp. 1–8). IEEE. https://doi.org/10.1109/PAIS69842.2026.11605242
- **DOI:** 10.1109/PAIS69842.2026.11605242
- **Tür:** konferans (**yalnızca özet**)
- **Veri seti(leri):** Dokuz açık meme US veri seti (BUS-BRA özette adlandırılmış)
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Dokuz mimari (ViT, DINO, Swin, MaxViT, CoAtNet, ConvNeXt, EfficientNetV2, FastViT vb.); görüntü düzeyi ve hasta düzeyi bölme doğrudan kıyaslanıyor (özet).
- **Sonuçlar:** Özet: 'Image-level splitting inflates performance relative to patient-level splitting'; çok merkezli eğitim çapraz veri seti sağlamlığını +%24.11 artırıyor ama dış sonuçlar yalnızca %75–78; 'tek iyi tasarlanmış çok tarayıcılı veri seti (BUS-BRA) çoklu veri seti havuzuyla yarışabilir'. BUS-BRA'ya özgü sayı ve şişme miktarı özette yok.
- **Değerlendirme protokolü:** Görüntü düzeyi ve hasta düzeyi bölme kıyaslanmış; hasta düzeyi: her ikisi (kıyaslanmış)
- **Bizim projeyle ilişkisi:** Hasta düzeyi bölme kuralımıza doğrudan meme US desteği (Yöntem 3.7, Giriş — eksiklikler).
- **Eksikliği / sınırlılığı:** Yalnızca özet; sızıntı farkı özette sayısallaştırılmamış.

#### [A20] B3CD — BI-RADS ve patolojinin ortak tahmini (Pang vd., 2025) — yalnızca özet
- **APA 7 künyesi:** Pang, X., Li, Z., Lv, J., Ge, R., Wu, Z., & Gao, F. (2025). BI-RADS boosted breast cancer diagnosis with masked pretraining on imbalanced ultrasound data. In *2025 IEEE International Conference on Multimedia and Expo (ICME)* (pp. 1–6). IEEE. https://doi.org/10.1109/ICME59968.2025.11208978
- **DOI:** 10.1109/ICME59968.2025.11208978
- **Tür:** konferans (**yalnızca özet**)
- **Veri seti(leri):** GDPH&SYSUCC, BUSBRA, Breast-Lesions-USG
- **Görev:** sınıflandırma (patoloji + BI-RADS)
- **Yöntem (2–3 cümle):** BI-RADS ve patoloji için iki göreve özgü ağ çift uzamsal dikkatle kaynaştırılıyor; omurgalar maskeli ön-eğitimle başlatılıyor, BI-RADS dalında dengeli çapraz entropi (özet).
- **Sonuçlar:** Özette sayı yok; GitHub sayfası protokol belirtmiyor — **sayısal sonuç doğrulanamadı**.
- **Değerlendirme protokolü:** özette yok; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** **BI-RADS'ı eğitim etiketi olarak kullanır** (girdi değil); kural 4 ile karşıtlık — Tartışma'da BI-RADS'ın alternatif kullanımı olarak.
- **Eksikliği / sınırlılığı:** Hiçbir sayı veya protokol doğrulanamadı; yalnızca bağlam atfı için.

#### [A21] Heterojen edinim ortamlarında genellenebilir temsiller (Wang vd., 2026) — yalnızca özet
- **APA 7 künyesi:** Wang, H., Zhang, S., Kong, W., Shao, W., Zhang, D., & Wan, P. (2026). Learning generalizable representations across heterogeneous acquisition environments for breast ultrasound diagnosis. *Computerized Medical Imaging and Graphics, 134*, 102799. https://doi.org/10.1016/j.compmedimag.2026.102799
- **DOI:** 10.1016/j.compmedimag.2026.102799
- **Tür:** dergi (**yalnızca özet**; ScienceDirect alınamadı)
- **Veri seti(leri):** Açık BUSBRA veri seti + özel veri seti
- **Görev:** sınıflandırma (cihazlar arası)
- **Yöntem (2–3 cümle):** Çok kipli büyük dil modelleri gizli 'edinim stili' ortamlarını çıkarıyor; bu ortamlar stil kestirmelerini bastırmak için kullanılıyor (özet).
- **Sonuçlar:** Özet karşılaştırılan yöntemlerden yüksek AUC/accuracy iddia ediyor ama **sayı vermiyor**.
- **Değerlendirme protokolü:** özette yok; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Tartışma — cihazlar arası etkiler ve stil kestirmesi (olası atıf).
- **Eksikliği / sınırlılığı:** Sonuçlar çıkarılamadı; yalnızca bibliyografik doğrulama.

#### [A22] BUS-BRA içeren SAM tabanlı çok görevli ön baskı — *Manus taramasından*
- **APA 7 künyesi:** Johnny, S. E., Atabonfack, B. L., Alagbe, I., & Gueye, A. (2026). Prompt-free SAM-based multi-task framework for breast ultrasound lesion segmentation and classification [Preprint]. *arXiv*.
- **DOI:** 10.48550/arXiv.2601.05498
- **Tür:** arXiv ön baskısı; BUS-BRA kullandığı için dahil edildi.
- **Veri seti(leri):** BUSI, BrEAST ve BUS-BRA; makale bunları PRECISE 2025 bileşik veri kümesi olarak ele alıyor.
- **Görev:** Ortak lezyon segmentasyonu ve benign/malign/normal sınıflandırma.
- **Yöntem (2–3 cümle):** Segment Anything Model görüntü kodlayıcısı, prompt-free segmentasyon çözücüsü ve maske-güdümlü sınıflandırma dikkat kolu; çok görevli kayıp kullanılmış.
- **Sonuçlar:** Abstract’ta bileşik PRECISE 2025 deneyi için Dice 0,887 ve doğruluk %92,3. BUS-BRA’ya özel sonuç ayrıştırılmamış; bu nedenle bu değer BUS-BRA kıyaslaması olarak okunamaz.
- **Değerlendirme protokolü:** Makale sınıf başına %80 eğitim/%20 test ve 60 epoch bildiriyor; hasta kimliğine göre gruplama belirtilmemiş.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** Birlikte segmentasyon-sınıflandırma için yakın tarihli mimari örneği; ancak ön baskı ve bileşik veri kümesi sonuçları olarak açıkça işaretlenmeli.
- **Eksikliği / sınırlılığı:** BUS-BRA için tekil metrik yok; tabloda BUS-BRA görüntü sayıları/orijinal veri kümesi bileşimiyle uyumsuz görünüyor (makale 1.267 görüntü bildiriyor). Sonuçlar bağımsız hakemli yayında değil.

#### [A23] TEBD-Net: BUS-BRA segmentasyonunda doku-eko-sınır ayrıştırma — *Manus taramasından*
- **APA 7 künyesi:** Qiang, Y., Yuan, R., Li, Q., & Che, Z. (2026). TEBD-Net: Texture-echo-boundary decoupling network for breast ultrasound lesion segmentation. *International Journal of Imaging Systems and Technology, 36*(6), e70492.
- **DOI:** 10.1002/ima.70492
- **Tür:** Hakemli dergi araştırma makalesi; ilk yayın 23 Kasım 2026.
- **Veri seti(leri):** BUSI, BUET-BUSD ve BUS-BRA.
- **Görev:** Meme ultrasonu lezyon segmentasyonu.
- **Yöntem (2–3 cümle):** Encoder-decoder üzerinde texture-echo-boundary semantic decoupling, boundary-guided skip fusion ve hafif özellik iyileştirme modülleri. Doku, eko yanıtı ve sınır bilgisi ayrı alt uzaylarda işleniyor.
- **Sonuçlar:** Yayıncı Abstract’ında veri kümesi sırasıyla BUSI, BUET-BUSD, BUS-BRA için Dice %83,24, %88,67, %91,94. BUS-BRA sonucu %91,94; ayrıntılı tablo/protokol bu taramada erişilen yayıncı özetinde doğrulanamadı.
- **Değerlendirme protokolü:** Abstract’ta ayrıntı belirtilmemiş; ana kıyas tablosunda split için “belirtilmemiş” olarak işaretlendi.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** BUS-BRA üzerinde doğrudan segmentasyon kıyasına güncel bir yöntem ekler; lezyon sınırı ve eko/doku özelliklerinin önemi için Giriş ve İlgili Çalışmalar’da atıf.
- **Eksikliği / sınırlılığı:** Bu incelemede protokolün ve diğer sonuç tablolarının tam metin ayrıntısı doğrulanamadı; özet metriği tablodan bağımsız yeniden kontrol edilemedi.

#### [A24] Transfer öğrenme ve el yapımı öznitelik toplulukları — BUS-BRA (Foleis vd., 2025)
- **APA 7 künyesi:** Foleis, V. K., Andrade, B. A., Shigihara, H. B., Lemes, D. A. M., Picolo, J. G., Junqueira, B. F., Sales, G. R., Corso, V., & Bezerra, C. S. (2025). Transfer learning and handcrafted features ensembles for ultrasound breast cancer image classification. *Revista de Informática Teórica e Aplicada, 32*(1), 11–17. https://doi.org/10.22456/2175-2745.143357
- **DOI:** 10.22456/2175-2745.143357
- **Tür:** dergi (açık erişim; **tam metin okundu**, 2026-12-08). Yazar adlarının sırası/biçimi Crossref'ten; Google Scholar künyesiyle karşılaştırılmalı.
- **Veri seti(leri):** BUS-BRA (geliştirme, 1.875 görüntü); BUSI ve BUID (dış test)
- **Görev:** benign/malign sınıflandırma
- **Yöntem (2–3 cümle):** Dört ön-eğitimli CNN (InceptionV3, EfficientNetB4, ResNet50, VGG16) öznitelik çıkarıcı + MLP; el yapımı öznitelikler (GLCM, LBP, LPQ ve PyRadiomics FO, GLDM, GLRLM, GLSZM, NGTDM, SHAPE2D) + RBF-SVM. Olasılıklar toplam kuralıyla geç füzyonda birleştirilmiş (8.191 kombinasyon). **Özellik seçimi yok.**
- **Sonuçlar:** Tablo 1 (s. 5): ROI kırpılmış girişte (Input C) ResNet50 ACC 88.64 ± 0.59, F1 81.97 ± 0.58, AUC 0.93 ± 0.006. Tablo 2 (s. 6), SVM F1: **SHAPE2D 80.50**, GLCM 63.70, GLRLM 60.20, GLDM 57.00, LBP 40.30. Tablo 3 (s. 6): en iyi geç füzyon ACC 89.90, SEN 82.20, SPEC 93.50, F1 83.90; dış F1 BUSI 88.70, BUID 78.20. s. 5'te veri seti makalesinin [A1] ROI + ResNet50 sonucunu aktarıyor: ACC 85.9, SEN 80.8, SPEC 88.3, AUC 0.92.
- **Değerlendirme protokolü:** 3-fold CV (her foldda eğitimin %10'u validation); hasta düzeyi: **belirtilmemiş** (metinde hasta gruplamasından söz edilmiyor; resmi foldlar kullanılmamış)
- **Bizim projeyle ilişkisi:** **Katkı iddiamızı doğrudan etkiliyor:** BUS-BRA'da el yapımı öznitelik + SVM ile CNN'i karşılaştıran bir çalışma var. Bizim farkımız: resmi hasta düzeyi foldlar, fold içi özellik seçimi karşılaştırması ve 4 aşamanın ayrı ayrı ölçülmesi. Ayrıca şekil özniteliklerinin dokudan çok daha güçlü olduğunu BUS-BRA üzerinde gösteriyor (S2 önceliğinin gerekçesi).
- **Eksikliği / sınırlılığı:** Hasta düzeyinde bölme belirtilmemiş; 3-fold; özellik seçimi yok; füzyon kombinasyonu aynı CV sonuçlarına bakılarak seçilmiş (iyimser yanlılık riski).

#### [A25] BoostCNN: kolay ve zor nodül sınıflandırması (Motta vd., 2026) — yalnızca özet
- **APA 7 künyesi:** Motta, P. C., Silva, B. R. S., Merino-Muñoz, P., & Pereira, W. C. A. (2026). BoostCNN: Deep learning AdaBoost-based method for easy and difficult nodule classification in ultrasound images. *Ultrasound in Medicine & Biology, 52*(11), 2409–2423. https://doi.org/10.1016/j.ultrasmedbio.2026.07.004
- **DOI:** 10.1016/j.ultrasmedbio.2026.07.004
- **Tür:** dergi (**yalnızca özet**; ScienceDirect 403). Son yazar BUS-BRA'nın ortak yazarı.
- **Veri seti(leri):** BUS-BRA (eğitim/test); BUSI ve BrEaST (dış test)
- **Görev:** benign/malign sınıflandırma
- **Yöntem (2–3 cümle):** CNN'lerden oluşan AdaBoost tabanlı topluluk (dokuz model); dört güncel derin modelle kıyas; ultrasonografist değerlendirmesiyle birleşik performans.
- **Sonuçlar:** Özet, BUS-BRA: ACC 88.38 (%95 GA 86.93–89.81), SEN 82.90, SPEC 91.00, F1 82.18; ultrasonografist + BoostCNN: ACC 88.21, SEN 84.21, SPEC 90.13, F1 82.21.
- **Değerlendirme protokolü:** özette bölme türü yok; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** BUS-BRA yazar grubundan güncel sınıflandırma kıyası (accuracy/F1 + güven aralığı). Protokolü tam metinden kontrol edilmeden ana çapa yapılmamalı.
- **Eksikliği / sınırlılığı:** Tam metin okunmadı; AUC özette yok.

#### [A26] Hibrit derin öznitelik + klasik sınıflandırıcı — BUS-BRA (Sarmad, 2026)
- **APA 7 künyesi:** Sarmad, M. N. (2026). Hybrid deep feature learning for benign–malignant breast lesion classification in ultrasound images. *International Journal of Recent Trends in Multidisciplinary Research*, 66–76. https://doi.org/10.59256/ijrtmr.20260606009
- **DOI:** 10.59256/ijrtmr.20260606009
- **Tür:** dergi (açık erişim; **tam metin okundu**). Düşük profilli dergi, tek yazar; künye ayrıntıları (cilt/sayı/sayfa) Crossref'te eksik.
- **Veri seti(leri):** BUS-BRA
- **Görev:** benign/malign sınıflandırma
- **Yöntem (2–3 cümle):** VGG16, ResNet50V2, DenseNet121, ConvNeXt-Tiny ve Swin-Tiny uçtan uca ince ayar; ardından 256 boyutlu derin öznitelikler SVM, RF, KNN, LR ve gradient boosting ile sınıflandırılmış.
- **Sonuçlar:** Özet: uçtan uca en iyi ConvNeXt-Tiny ACC 91.47, AUC 0.953; ConvNeXt-Tiny + RF ACC 94.93, SEN 92.56, SPEC 96.06, AUC 0.982. RF hibritleri tüm omurgalarda +3.46–5.06 puan.
- **Değerlendirme protokolü:** hasta düzeyinde tek bölme 70/10/20 (745/106/213 hasta; test 375 görüntü, Tablo 2); resmi foldlar yok, tek koşu; hasta düzeyi: **evet**
- **Bizim projeyle ilişkisi:** Hasta düzeyinde bölmeyle bile AUC 0.95+ raporlanabildiğini gösteriyor; sınıflandırma "tavanı" tartışmasında belirsizlik kaynağı. Tablo 1'i BUS-BRA sınıflandırma literatürünün kullanışlı bir özeti (A24'ü buradan bulduk).
- **Eksikliği / sınırlılığı:** Tek bölme, mean ± std yok; hibrit sınıflandırıcıların eğitimde ince ayar yapılmış ağın kendi eğitim görüntülerinden çıkan öznitelikleri kullanması iyimser yanlılık yaratabilir; düşük profilli yayın.

#### [A27] GLCM doku ifadelerinin genetik programlamayla inşası (Gómez-Flores, 2026)
- **APA 7 künyesi:** Gómez-Flores, W. (2026). Constructing GLCM-based texture feature expressions using genetic programming for breast tumor classification. *Applied Soft Computing, 203*, 116027. https://doi.org/10.1016/j.asoc.2026.116027
- **DOI:** 10.1016/j.asoc.2026.116027
- **Tür:** dergi (açık erişim; **tam metin okundu**, 2026-12-08; PDF Taha tarafından indirildi). Yazar BUS-BRA'nın ilk yazarı.
- **Veri seti(leri):** Eğitim: BUS-BRA, ama **2.185 görüntülük bir sürüm** (Tablo 1, s. 5: Siemens Sonoline 135 ve GE U-Systems 34 görüntü dahil; herkese açık sürüm 1.875 görüntü). Test: UDIAT 163, Thammasat 244, BUSI 495 (Tablo 3, s. 8)
- **Görev:** benign/malign sınıflandırma
- **Yöntem (2–3 cümle):** GLCM tabanlı 21 Haralick özniteliğinden genetik programlamayla 3 yeni doku ifadesi üretiliyor; lojistik regresyonla sınıflandırma. Kıyas: özellik seçimi (336 GLCM özniteliğinden mRMR ve SFS, validation'da MCC ile), 4 CNN (ResNet-50, DenseNet-121, Inception-V3, Inception-ResNet-V2) ve 5 GP yöntemi.
- **Sonuçlar:** Tablo 11 (s. 12), dış test: önerilen yöntem MCC 0.687, F1 0.821, SEN 0.861, SPE 0.834 (3 öznitelik); mRMR MCC 0.571 (203 öznitelik); SFS 0.575 (9); ResNet-50 0.630; DenseNet-121 0.678. s. 12 metin: CNN'lerin AUC'si 0.88'in üstünde, önerilen yöntem ve IR-V2 0.90'ın üstünde; mRMR ve SFS daha düşük (kesin AUC'ler Şekil 13'te).
- **Değerlendirme protokolü:** BUS-BRA'nın tamamında eğitim → üç başka veri setinde dış test; BUS-BRA içi fold değerlendirmesi yok; hasta düzeyi: uygulanamaz (test başka veri setleri)
- **Bizim projeyle ilişkisi:** Katkı iddiamızı netleştiriyor: özellik seçimi vs CNN karşılaştırması BUS-BRA ile yapılmış, ama **yalnızca doku (GLCM)** öznitelikleriyle, **dış test** düzeninde ve 2.185 görüntülük sürümle. Bizim çalışmamız şekil + doku öznitelikleri, resmi hasta düzeyi foldlarda iç değerlendirme ve fold içi seçim karşılaştırması yapıyor. Ayrıca ResNet-50'nin dış testte düşük duyarlılığı (0.697) bizim eşik seçimi gerekçemizi destekliyor.
- **Eksikliği / sınırlılığı:** Kullanılan BUS-BRA sürümü herkese açık sürümden farklı; şekil öznitelikleri kapsam dışı; AUC değerleri yalnızca şekilde.

#### [A28] Genetik programlamayla öznitelik inşası — BUS-BRA dahil dört veri seti (Perales-García & Gómez-Flores, 2024)
- **APA 7 künyesi:** Perales-García, M. A., & Gómez-Flores, W. (2024). Genetic programming for feature construction in breast ultrasound tumor classification. In *2024 Global Medical Engineering Physics Exchanges/Pan American Health Care Exchanges (GMEPE/PAHCE)* (pp. 1–6). IEEE. https://doi.org/10.1109/GMEPE/PAHCE62423.2024.10534649
- **DOI:** 10.1109/GMEPE/PAHCE62423.2024.10534649
- **Tür:** konferans bildirisi (**tam metin okundu**, 2026-12-08; PDF Taha tarafından indirildi; künye Crossref ile doğrulandı)
- **Veri seti(leri):** BUS-BRA'nın **2.185 görüntülük sürümü** (1.421 benign / 764 malign) + BUSI 495 + Dataset B 163 + OASBUD 200 → toplam 3.043 görüntü, **tek havuzda karıştırılmış** (Tablo II, s. 3)
- **Görev:** benign/malign sınıflandırma
- **Yöntem (2–3 cümle):** Uzman maskesinden 39 morfolojik ve gri ROI'den 63 doku özniteliği (BUSAT araç kutusu); çok ağaçlı genetik programlamayla 2–5 yeni öznitelik inşası; LDA sınıflandırıcı (s. 3). Kıyas: mRMR ve SFS (LDA ile) ve iki CNN (VGG19 tabanlı; 4 katmanlı özel ağ) (s. 4).
- **Sonuçlar:** Tablo IV (s. 5): GP (4 öznitelik) ACC 0.872, SEN 0.820, SPE 0.898; **mRMR** (ort. 86 öznitelik) ACC 0.882, SEN 0.833, SPE 0.910; SFS (13) 0.872 / 0.785 / 0.921; CNN1 (VGG19) 0.828 / 0.723 / 0.887; CNN2 0.842 / 0.752 / 0.893. Şekil 6 (s. 5) AUC: mRMR 0.941, GP 0.933, SFS 0.927, CNN2 0.900, CNN1 0.893. McNemar (Tablo V): seçim/GP ile CNN'ler arasındaki fark anlamlı, mRMR/SFS/GP kendi aralarında anlamlı değil.
- **Değerlendirme protokolü:** öznitelik çıkarımından sonra **tüm görüntüler rastgele** 5 gruba bölünmüş; her eğitim foldunda %80 öğrenme / %20 validation (s. 4). Hasta düzeyi: belirtilmemiş; görüntüler rastgele bölündüğü için büyük olasılıkla hayır. mean ± SD yok; BUS-BRA'ya ayrı sonuç yok.
- **Bizim projeyle ilişkisi:** Katkı iddiamız için üçüncü yakın çalışma: şekil + doku öznitelikleri, mRMR/SFS seçimi ve CNN kıyası bu grupta da var, ama dört veri seti karışık, görüntü düzeyi rastgele bölme ve BUS-BRA'ya özgü sonuç yok → iddiamız geçerli kalıyor. Ayrıca "iyi seçilmiş el yapımı öznitelik ≥ CNN" bulgusu S3/S4 hipotezimizi destekliyor.
- **Eksikliği / sınırlılığı:** Konferans bildirisi (6 sayfa); veri setleri havuzlanmış; öznitelikler uzman maskesinden; ± std ve güven aralığı yok; CNN'ler zayıf ayarlanmış olabilir.

### B. Diğer meme US veri setleri

#### [B1] BUSI veri seti (Al-Dhabyani vd., 2020)
- **APA 7 künyesi:** Al-Dhabyani, W., Gomaa, M., Khaled, H., & Fahmy, A. (2020). Dataset of breast ultrasound images. *Data in Brief, 28*, Article 104863. https://doi.org/10.1016/j.dib.2019.104863
- **DOI:** 10.1016/j.dib.2019.104863
- **Tür:** dergi (veri makalesi; tam metin okundu — PMC6906728)
- **Veri seti(leri):** BUSI
- **Görev:** ikisi (sınıflandırma, tespit, segmentasyon için yayınlanmış)
- **Yöntem (2–3 cümle):** 2018'de Baheya Hastanesi'nde (Kahire) LOGIQ E9 / LOGIQ E9 Agile ile 25–75 yaş 600 kadından toplanan 1.100 DICOM görüntü, fotoğraf kırpma aracıyla kırpılmış 780 PNG'ye (ort. ~500×500) indirgenmiş; maskeler MATLAB'da serbest elle çizilmiş; etiketler 'Baheya'daki uzman radyologlarca gözden geçirilmiş' (§2.2).
- **Sonuçlar:** '600 kadın hasta … 780 görüntü' (§1). Tablo 1: benign 487, malign 210, normal 133, toplam 780 — iç tutarsız (487 + 210 + 133 = 830); B2 benign'i 437 sayıyor (437 + 210 + 133 = 780). Biyopsi/histopatoloji doğrulaması hiçbir yerde geçmiyor; hasta kimliği yayınlanmıyor, dosyalar sınıf + numara ile adlandırılmış (§2.3).
- **Değerlendirme protokolü:** uygulanamaz (deney yok); hasta düzeyi: n/a (hasta kimliği yok → hasta düzeyi bölme mümkün değil)
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (veri seti tablosu); Giriş (önceki setlerde hasta kimliği ve biyopsi etiketi eksikliği); BUSI sonuçlarını alıntılarken veri seti atfı.
- **Eksikliği / sınırlılığı:** Hasta kimliği yok; etiket kaynağı belirtilmemiş; Tablo 1 sayıları tutarsız; kusurlar için bkz. B2.

#### [B2] BUSI kusurlarını belgeleyen editöre mektup (Pawłowska vd., 2023)
- **APA 7 künyesi:** Pawłowska, A., Karwat, P., & Żołek, N. (2023). Letter to the Editor. Re: "[Dataset of breast ultrasound images by W. Al-Dhabyani, M. Gomaa, H. Khaled & A. Fahmy, Data in Brief, 2020, 28, 104863]". *Data in Brief, 48*, Article 109247. https://doi.org/10.1016/j.dib.2023.109247
- **DOI:** 10.1016/j.dib.2023.109247
- **Tür:** mektup (editöre mektup, Data in Brief; tam metin okundu — PMC10293973)
- **Veri seti(leri):** BUSI
- **Görev:** veri kalitesi denetimi
- **Yöntem (2–3 cümle):** Tüm görüntü çiftleri Mathematica'da afin eşleştirme fonksiyonuyla karşılaştırılmış, ardından her görüntü görsel olarak kontrol edilmiş; her kopya, aksilla, iğne ve anotasyonlu görüntü Ek B'de ve ek CSV'de listelenmiş.
- **Sonuçlar:** §2, Tablo 2–3: **155 görüntü (%19) kopya** (Tablo B1'de toplam 235 kopyalanmış öğe); kopyaların maskeleri çoğu kez belirgin farklı; **8 lezyon hem benign hem malign** kümede (Tablo B2), 2 görüntü benign–normal arasında kopya; en az 19 görüntü (%2'den fazla) şüpheli sınıf; **70 görüntü (%8'den fazla) aksilla**; en az 7 görüntüde biyopsi iğnesi; gömülü anotasyonlar: metin 126, tümör üstünde metin 16, **ölçüm (kaliper) 127**, Doppler 11, piktogram 15 — 'ölçümler doğrudan tümörü gösterdiğinde makine öğrenmesinde ciddi bozulma'. Temizlik sonrası en çok 529 görüntü (anotasyonsuz 399). §3: rastgele bölmede aynı görüntü eğitim ve testte → 'bilgi sızıntısı nedeniyle performans şişebilir'.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş / İlgili Çalışmalar: neden BUSI yerine BUS-BRA; Yöntem: hasta düzeyi bölme ve kaliper/metin işleme gerekçesi; Deneysel Sonuçlar: BUSI tabanlı sonuçlarla kıyas uyarısı.
- **Eksikliği / sınırlılığı:** Tam makale değil mektup; kusurların yayımlanmış sonuçları ne kadar şişirdiğini ölçmüyor.

#### [B3] UDIAT Dataset B (Yap vd., 2018)
- **APA 7 künyesi:** Yap, M. H., Pons, G., Martí, J., Ganau, S., Sentís, M., Zwiggelaar, R., Davison, A. K., & Martí, R. (2018). Automated breast ultrasound lesions detection using convolutional neural networks. *IEEE Journal of Biomedical and Health Informatics, 22*(4), 1218–1226. https://doi.org/10.1109/JBHI.2017.2731873
- **DOI:** 10.1109/JBHI.2017.2731873
- **Tür:** dergi (**yalnızca özet**; aksanlar Crossref'te bozuk — 'Martí', 'Sentís' D notlarındaki atıf listelerinden)
- **Veri seti(leri):** Özel Dataset A (306 görüntü) ve açık Dataset B (163 görüntü)
- **Görev:** lezyon tespiti (segmentasyon değil)
- **Yöntem (2–3 cümle):** Patch tabanlı LeNet, U-Net ve transfer öğrenmeli FCN-AlexNet; dört klasik dedektörle (Radial Gradient Index, Multifractal Filtering, Rule-based Region Ranking, Deformable Part Models) kıyas. Dataset B 'araştırma amaçlı erişime açılacak'.
- **Sonuçlar:** Özet: Dataset A 306 (60 malign, 246 benign), **Dataset B 163 (53 malign, 110 benign)**, iki farklı US sisteminden. Sonuçlar TPF, görüntü başına FP ve F-ölçüsü olarak raporlanmış; sayılar kaydedilmedi. İkincil hakemli kaynak (B4, Tablo 1): 163 vakalık set histopatolojik doğrulamalı, tek cihaz.
- **Değerlendirme protokolü:** özette belirtilmemiş; hasta düzeyi: belirtilmemiş (hasta sayısı bilinmiyor)
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (veri seti tablosu); Dataset B sonuçları (D10, D11, D12, E2, E5) alıntılanırken veri seti atfı; Giriş: önceki setler küçük ve tek cihazlı.
- **Eksikliği / sınırlılığı:** Küçük, tek cihaz, tespit için yayınlanmış; hasta sayısı bilinmiyor; cihaz adı (Siemens ACUSON Sequoia C512) yalnızca ikincil arXiv kaynaklarında — doğrulanmadı.

#### [B4] BrEaST — küratörlü kıyas veri seti (Pawłowska vd., 2024)
- **APA 7 künyesi:** Pawłowska, A., Ćwierz-Pieńkowska, A., Domalik, A., Jaguś, D., Kasprzak, P., Matkowski, R., Fura, Ł., Nowicki, A., & Żołek, N. (2024). Curated benchmark dataset for ultrasound based breast lesion analysis. *Scientific Data, 11*(1), Article 148. https://doi.org/10.1038/s41597-024-02984-z
- **DOI:** 10.1038/s41597-024-02984-z
- **Tür:** dergi (veri tanımlayıcı; tam metin okundu — PMC10830496)
- **Veri seti(leri):** BrEaST
- **Görev:** ikisi (tespit, segmentasyon, sınıflandırma)
- **Yöntem (2–3 cümle):** Polonya'da 2019–2022 arasında beş radyolog tarafından 256 hastadan toplanmış; dört cihaz ailesi (Hitachi, Esaote 6150, Samsung RS85, Philips Affiniti 70 G / EPIQ 5 G); serbest elle lezyon anotasyonu, BI-RADS kategorisi ve BI-RADS tanımlayıcıları; malignite şüphesinde kalın iğne biyopsisi; metinsel hasta kimliği görüntülerden kalıcı olarak silinmiş.
- **Sonuçlar:** 256 hastadan 256 tarama (Özet); 154 benign, 98 malign, 4 normal (Background); tüm vakalar takip ya da biyopsiyle doğrulanmış. Tablo 1: BUSI'nin 780 görüntüsünün '%40'tan fazlasında ciddi kusur' (kopya, aksilla, ölçüm işaretleri, renkli Doppler); 163 vakalık UDIAT setinde kopya (Case-177 = Case-210), eksik anotasyon ve ölçüm işaretleri (Case-1), eksik B-mod (Case-170), görünür iğne (Case-227); OASBUD'da kopya (30NH = 31NH); histopatoloji BUSI için 'belirtilmemiş', UDIAT için 'evet'. BI-RADS gözlemciler arası uyumu 'zayıf ya da en çok orta'.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a (hasta başına tek tarama)
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (veri seti tablosu); Giriş (önceki setlerin kusurları); olası dış doğrulama seti (Tartışma / gelecek çalışma).
- **Eksikliği / sınırlılığı:** Küçük (256 görüntü), yalnızca 4 normal; B2 ile aynı yazar grubu (olası yanlılık). BI-RADS tanımlayıcıları içerir — bizim projede girdi olarak kullanılmamalı.

#### [B5] OASBUD — ham RF sinyal veri tabanı (Piotrzkowska-Wróblewska vd., 2017)
- **APA 7 künyesi:** Piotrzkowska-Wróblewska, H., Dobruch-Sobczak, K., Byra, M., & Nowicki, A. (2017). Open access database of raw ultrasonic signals acquired from malignant and benign breast lesions. *Medical Physics, 44*(11), 6105–6109. https://doi.org/10.1002/mp.12538
- **DOI:** 10.1002/mp.12538
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** OASBUD
- **Görev:** sınıflandırma / nicel US (ham RF veri)
- **Yöntem (2–3 cümle):** Varşova Onkoloji Enstitüsü'nde 11/2013–10/2015 arasında Ultrasonix SonixTouch Research (L14-5/38) ile kaydedilmiş RF ekoları; lezyon başına iki dik tarama, ROI, BI-RADS kategorisi ve sınıf.
- **Sonuçlar:** Özet: 78 kadında 52 malign ve 48 benign lezyon; malignlerin tümü kalın iğne biyopsisiyle, benignlerin bir kısmı histolojik, bir kısmı 2 yıllık takiple doğrulanmış. Piksel düzeyinde uzman maske değil ROI var.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (RF alanında veri seti; E2 ve D11'in dış test seti).
- **Eksikliği / sınırlılığı:** B-mod değil ham RF; çok küçük; tek cihaz.

#### [B6] BUSIS — meme US segmentasyon kıyası (Zhang vd., 2022)
- **APA 7 künyesi:** Zhang, Y., Xian, M., Cheng, H.-D., Shareef, B., Ding, J., Xu, F., Huang, K., Zhang, B., Ning, C., & Wang, Y. (2022). BUSIS: A benchmark for breast ultrasound image segmentation. *Healthcare, 10*(4), 729. https://doi.org/10.3390/healthcare10040729
- **DOI:** 10.3390/healthcare10040729
- **Tür:** dergi (MDPI; PMC XML 'Review' diyor ama kıyas çalışması; tam metin okundu — PMC9025635)
- **Veri seti(leri):** BUSIS (562 görüntü)
- **Görev:** segmentasyon (kıyas)
- **Yöntem (2–3 cümle):** 3 Çin hastanesinden 5 cihaz tipiyle (GE VIVID 7 ve LOGIQ E9, Hitachi EUB-6500, Philips iU22, Siemens ACUSON S2000) 26–78 yaş kadınlardan 562 B-mod görüntü; her tümörü üç radyolog çiziyor, çoğunluk oyu, dördüncü kıdemli radyolog düzeltiyor (§3.2); 16 segmentasyon yöntemi 7 metrikle kıyaslanıyor.
- **Sonuçlar:** Özet: 'çoğu derin öğrenme yöntemi yüksek Dice'a (DSC ≥ 0.90) ulaştı'. Motivasyon: önceki yöntemler 'görece küçük özel veri setlerinde farklı nicel metriklerle' değerlendirilmiş.
- **Değerlendirme protokolü:** eğitim/test protokolü kontrol edilmedi (okunan bölümde belirtilmemiş); hasta düzeyi: belirtilmemiş (hasta sayısı ve etiket kaynağı belirtilmemiş)
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (segmentasyon kıyasları, tutarsız değerlendirme pratiği); F kategorisi için de destekleyici.
- **Eksikliği / sınırlılığı:** Yalnızca segmentasyon; etiket kaynağı ve hasta sayısı bilinmiyor.

#### [B7] Açık US kaynakları kataloğu (Alsharid vd., 2025) — destekleyici
- **APA 7 künyesi:** Alsharid, M., Guo, X., Men, Q., Saha, P., Mishra, D., Ahuja, R., Ouyang, C., & Noble, J. A. (2025). On the public dissemination and open sourcing of ultrasound resources, datasets and deep learning models. *npj Digital Medicine, 8*(1), Article 777. https://doi.org/10.1038/s41746-025-02162-4
- **DOI:** 10.1038/s41746-025-02162-4
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 72 açık US veri seti (katalog)
- **Görev:** veri seti / model kataloğu
- **Yöntem (2–3 cümle):** Açık ultrason veri setlerini (SonoDQS) ve modellerini (SonoMQS) katalogluyor ve puanlıyor.
- **Sonuçlar:** Özet: 72 açık US veri seti; 56 açık kaynak model; veri setlerinin çoğulu benzer kalitede, 'bronz (beşinci kademe)'.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş (açık US verisinin azlığı ve düzensiz kalitesi).
- **Eksikliği / sınırlılığı:** Memeye özgü değil; meme setlerinin puanları kontrol edilmedi (yalnızca özet).

#### [B8] UDIAT ve uçtan uca segmentasyon çalışması — *Manus taramasından*
- **APA 7 künyesi:** Yap, M. H., Goyal, M., Osman, F. M., Martí, R., Denton, E., Juette, A., & Zwiggelaar, R. (2019). Breast ultrasound lesions recognition: End-to-end deep learning approaches. *Journal of Medical Imaging, 6*(1), 011007.
- **DOI:** 10.1117/1.JMI.6.1.011007
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** Dataset A ve UDIAT Dataset B; Dataset B 163 görüntü (53 malign, 110 benign). Performanslar birleşik veri üzerinde raporlanmış.
- **Görev:** Lezyon segmentasyonu ve tanınması.
- **Yöntem (2–3 cümle):** ImageNet ön-eğitimli FCN-AlexNet, FCN-32s, FCN-16s ve FCN-8s karşılaştırılmış.
- **Sonuçlar:** Tablo 1’de benign Dice en yüksek FCN-16s için 0,7626 ± 0,2095; malign Dice en yüksek FCN-8s için 0,5484 ± 0,2785. UDIAT’a özel sonuç yok.
- **Değerlendirme protokolü:** 5-fold; her turda %70 eğitim, %10 doğrulama, %20 test.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** UDIAT’ı açıkça tanımlayan ve birleştirilmiş veri üzerinde segmentasyon sonuçları veren kıyas kaynağı.
- **Eksikliği / sınırlılığı:** UDIAT sonuçları diğer veri kümesinden ayrı verilmediğinden UDIAT’a özgü kıyas yapılamaz; malign örnek sayısı görece azdır.

### C. Klasik CAD ve görüntü işleme

#### [C1] SRAD — speckle azaltan anizotropik difüzyon (Yu & Acton, 2002)
- **APA 7 künyesi:** Yu, Y., & Acton, S. T. (2002). Speckle reducing anisotropic diffusion. *IEEE Transactions on Image Processing, 11*(11), 1260–1270. https://doi.org/10.1109/TIP.2002.804276
- **DOI:** 10.1109/TIP.2002.804276
- **Tür:** dergi (temel yöntem; denklemler PDF ile kontrol edilmedi)
- **Veri seti(leri):** n/a
- **Görev:** speckle azaltma
- **Yöntem (2–3 cümle):** ∂I/∂t = div[c(q)∇I] biçiminde PDE difüzyonu; c, çarpımsal speckle'a uygun kenar dedektörü olan anlık varyasyon katsayısı q'ya bağlı (Lee/Frost filtresi bağlantısı). Kesin c(q) biçimi ve q₀ kestirimi dizgiden önce PDF ile doğrulanmalı.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.2 — despeckle filtresi A (US'ye özgü).
- **Eksikliği / sınırlılığı:** Homojen bölge / q₀ kestirimi ve iterasyon sayısı gerekir; zayıf kenarları bulanıklaştırabilir — BUS karşılaştırmasında kenar korumada zayıf (C6).

#### [C2] Non-local means (Buades vd., 2005)
- **APA 7 künyesi:** Buades, A., Coll, B., & Morel, J.-M. (2005). A non-local algorithm for image denoising. In *2005 IEEE Computer Society Conference on Computer Vision and Pattern Recognition (CVPR'05)* (Vol. 2, pp. 60–65). IEEE. https://doi.org/10.1109/CVPR.2005.38
- **DOI:** 10.1109/CVPR.2005.38
- **Tür:** konferans (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** genel gürültü giderme
- **Yöntem (2–3 cümle):** NL(v)(i) = Σⱼ w(i,j) v(j); ağırlıklar Gauss ağırlıklı yama benzerliğine bağlı, w(i,j) ∝ exp(−‖v(Nᵢ) − v(Nⱼ)‖²₂,ₐ / h²). Gösterim PDF ile doğrulanmalı.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.2 — despeckle filtresi B (genel kenar koruyucu).
- **Eksikliği / sınırlılığı:** Toplamsal Gauss gürültüsü için tasarlanmış, çarpımsal speckle için değil; hesaplama maliyetli; meme US doğrulaması bulunamadı.

#### [C3] Bilateral filtre (Tomasi & Manduchi, 1998)
- **APA 7 künyesi:** Tomasi, C., & Manduchi, R. (1998). Bilateral filtering for gray and color images. In *Sixth International Conference on Computer Vision* (pp. 839–846). IEEE. https://doi.org/10.1109/ICCV.1998.710815
- **DOI:** 10.1109/ICCV.1998.710815
- **Tür:** konferans (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** kenar koruyucu yumuşatma
- **Yöntem (2–3 cümle):** Her çıktı pikseli, uzamsal (domain) Gauss ile yoğunluk (range) Gauss çarpımı ağırlıklı normalize ortalamadır.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.2 — alternatif despeckle filtresi.
- **Eksikliği / sınırlılığı:** Speckle'a özgü değil; range parametresine duyarlı; meme US doğrulaması bulunamadı.

#### [C4] Adaptif histogram eşitleme ve türevleri (Pizer vd., 1987)
- **APA 7 künyesi:** Pizer, S. M., Amburn, E. P., Austin, J. D., Cromartie, R., Geselowitz, A., Greer, T., ter Haar Romeny, B., Zimmerman, J. B., & Zuiderveld, K. (1987). Adaptive histogram equalization and its variations. *Computer Vision, Graphics, and Image Processing, 39*(3), 355–368. https://doi.org/10.1016/S0734-189X(87)80186-X
- **DOI:** 10.1016/S0734-189X(87)80186-X
- **Tür:** dergi (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** kontrast iyileştirme
- **Yöntem (2–3 cümle):** AHE her pikseli yerel bağlamsal histogramına göre eşitler; kontrast sınırlama (CDF'den önce histogramı kırpma) gürültü yükseltmesini sınırlar; karo eşlemeleri arasında interpolasyon verimlilik sağlar.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.2 — kontrast iyileştirme (C5 ile birlikte).
- **Eksikliği / sınırlılığı:** US'ye özgü değil; speckle'ı yükseltebilir.

#### [C5] CLAHE (Zuiderveld, 1994)
- **APA 7 künyesi:** Zuiderveld, K. (1994). Contrast limited adaptive histogram equalization. In *Graphics gems IV* (pp. 474–485). [Editör/yayıncı Crossref kaydında yok — bilinmiyor; kitabın ön sayfalarından doğrulanmalı]. https://doi.org/10.1016/B978-0-12-336156-1.50061-6
- **DOI:** 10.1016/B978-0-12-336156-1.50061-6
- **Tür:** kitap bölümü (temel yöntem; Crossref türü book-chapter, kap başlığı 'Graphics Gems')
- **Veri seti(leri):** n/a
- **Görev:** kontrast iyileştirme
- **Yöntem (2–3 cümle):** Karo bazlı histogramlar bir kırpma sınırında kesilir, fazlalık yeniden dağıtılır, karo eşlemeleri bilineer interpolasyonla birleştirilir; OpenCV/skimage CLAHE'nin referans uygulaması.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.2 — CLAHE.
- **Eksikliği / sınırlılığı:** Meme US doğrulaması bulunamadı; editör/yayıncı bilgisi doğrulanmadı.

#### [C6] Doku tanımlayıcılarıyla yönlendirilen anizotropik difüzyonla meme US despeckle (Gómez Flores vd., 2014)
- **APA 7 künyesi:** Gómez Flores, W., Pereira, W. C. A., & Infantosi, A. F. C. (2014). Breast ultrasound despeckling using anisotropic diffusion guided by texture descriptors. *Ultrasound in Medicine & Biology, 40*(11), 2609–2621. https://doi.org/10.1016/j.ultrasmedbio.2014.06.005
- **DOI:** 10.1016/j.ultrasmedbio.2014.06.005
- **Tür:** dergi (**yalnızca özet**; ilk yazar BUS-BRA'nın Gómez-Flores'u)
- **Veri seti(leri):** 900 sentetik + 50 gerçek BUS görüntüsü
- **Görev:** despeckle karşılaştırması
- **Yöntem (2–3 cümle):** İletim katsayısı yoğunluk yerine Log-Gabor çok kanallı doku yanıtlarından hesaplanan anizotropik difüzyon (ADLG); CADF, SRAD, TOAD ve ISFAD ile kıyas. Despeckle 'yumuşatma düzeyi ile lezyon kontur ayrıntısının korunması' arasında denge kurmalı.
- **Sonuçlar:** Özet, medyanlar — Pratt FOM (sentetik, 1'e yakın iyi): ADLG 0.83, CADF 0.40, **SRAD 0.39**, TOAD 0.51, ISFAD 0.59; ortalama radyal mesafe (gerçek, px, 0'a yakın iyi): ADLG 4.19, CADF 6.29, **SRAD 6.39**, TOAD 6.43, ISFAD 5.88.
- **Değerlendirme protokolü:** uygulanamaz (filtre değerlendirmesi); hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.2 ve Tartışma: BUS'ta filtreler kontur korumada belirgin farklı; SRAD kendiliğinden en iyi değil → en az iki filtreyi aşağı akış (Dice/AUC) etkisiyle kıyaslama gerekçesi.
- **Eksikliği / sınırlılığı:** Yalnızca 50 gerçek görüntü; metrikler kenar korumayı ölçüyor, sınıflandırmayı değil; NLM ve bilateral kıyaslanmamış.

#### [C7] BUSClean — meme US ön-işlem ve bilgi çıkarımı yazılımı (Bunnell vd., 2024)
- **APA 7 künyesi:** Bunnell, A., Hung, K., Shepherd, J. A., & Sadowski, P. (2024). BUSClean: Open-source software for breast ultrasound image pre-processing and knowledge extraction for medical AI. *PLOS ONE, 19*(12), e0315434. https://doi.org/10.1371/journal.pone.0315434
- **DOI:** 10.1371/journal.pone.0315434
- **Tür:** dergi (açık erişim; **yalnızca özet** okundu)
- **Veri seti(leri):** 430 iç klinik BUS görüntüsü + adı özette verilmeyen bir dış açık BUS veri seti
- **Görev:** tarama filtreleme, kırpma, kaliper/metin tespiti
- **Yöntem (2–3 cümle):** Geçersiz tarama işaretleme, çift görünüm tespiti, kırpma, kaliper tespiti ve BI-RADS/ölçüm alanlarının OCR benzeri çıkarımı için kural ve model tabanlı modüller.
- **Sonuçlar:** Özet: metin anotasyonları iç sette > %95 sensitivity / > %98 specificity, dış sette %88.6 / %98.3; dış sette lezyon kaliperi tespiti kutudan çıktığı gibi **%43.3 / %93.3**, veri setine özgü kaliper tipine uyarlamayla **%92.1 / %92.3**.
- **Değerlendirme protokolü:** tespit değerlendirmesi; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.2 (kaliper/anotasyon işleme) ve Sınırlılıklar: klinik BUS'ta kaliper var ve tespit edilebilir; dedektörler uyarlamasız aktarılamıyor.
- **Eksikliği / sınırlılığı:** Kaliperleri tespit ediyor, inpainting yapmıyor; kaliper tespiti veri setine özgü; dış veri setinin BUS-BRA olup olmadığı bilinmiyor.

#### [C8] Tıbbi görüntü segmentasyonunda kestirme öğrenme (Lin vd., 2024)
- **APA 7 künyesi:** Lin, M., Weng, N., Mikolaj, K., Bashir, Z., Svendsen, M. B. S., Tolsgaard, M. G., Christensen, A. N., & Feragen, A. (2024). Shortcut learning in medical image segmentation. In *Medical Image Computing and Computer Assisted Intervention – MICCAI 2024* (Lecture Notes in Computer Science, pp. 623–633). Springer Nature Switzerland. https://doi.org/10.1007/978-3-031-72111-3_59
- **DOI:** 10.1007/978-3-031-72111-3_59
- **Tür:** konferans (LNCS bölümü; LNCS cilt numarası Crossref'te yok — bilinmiyor; sayılar arXiv v2 HTML'den okundu)
- **Veri seti(leri):** 3.775 fetal US görüntüsü + 110 canlı tarama videosu; ayrıca deri lezyonu görevi
- **Görev:** segmentasyon (kestirme analizi)
- **Yöntem (2–3 cümle):** Modeller anotasyonlu ve anotasyonsuz test görüntülerinde karşılaştırılıyor; azaltma için inpainting ile anotasyonu silinmiş görüntülerde eğitim (Mikolaj vd. izlenerek).
- **Sonuçlar:** Anotasyonlar silinince test Dice düşüyor (Tablo 1): baş 76.97 ± 5.10 → 70.85 ± 8.24; karın 82.06 ± 6.60 → 78.85 ± 7.72; femur 93.82 ± 1.79 → 91.84 ± 4.87; serviks 76.29 ± 4.05 → 71.81 ± 4.86. Inpainting'li eğitim, donmuş kare anotasyonu sırasında Dice'ı stabilize ediyor, ör. serviks 82.42 ± 10.1 → 97.00 ± 1.2 (Tablo 2). Kaliper silmenin standart ön-işlem olmadığı belirtiliyor.
- **Değerlendirme protokolü:** 80/10/10 bölme; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Yöntem 3.2 (kaliper işleme gerekçesi) ve Tartışma/Sınırlılıklar; H kategorisindeki kestirme literatürüyle birlikte.
- **Eksikliği / sınırlılığı:** Fetal US ve segmentasyon; meme sınıflandırması değil — mekanizmanın US'de var olduğuna kanıt olarak atfedilmeli. Sayılar LNCS PDF'i ile teyit edilmeli.

#### [C9] GLCM doku öznitelikleri (Haralick vd., 1973)
- **APA 7 künyesi:** Haralick, R. M., Shanmugam, K., & Dinstein, I. (1973). Textural features for image classification. *IEEE Transactions on Systems, Man, and Cybernetics, SMC-3*(6), 610–621. https://doi.org/10.1109/TSMC.1973.4309314
- **DOI:** 10.1109/TSMC.1973.4309314
- **Tür:** dergi (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** doku öznitelikleri
- **Yöntem (2–3 cümle):** Gri düzey eş-oluşum matrisi P(i,j | d, θ): (d, θ) ofsetindeki gri düzey çiftlerinin normalize sayımları; 14 istatistik tanımlanır (ör. kontrast Σᵢⱼ (i−j)² p(i,j), açısal ikinci moment Σ p², korelasyon, entropi).
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.4 — GLCM denklemleri.
- **Eksikliği / sınırlılığı:** Niceleme, mesafe ve yön seçimine bağlı (bkz. C11).

#### [C10] Yerel ikili örüntüler — LBP (Ojala vd., 2002)
- **APA 7 künyesi:** Ojala, T., Pietikäinen, M., & Mäenpää, T. (2002). Multiresolution gray-scale and rotation invariant texture classification with local binary patterns. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 24*(7), 971–987. https://doi.org/10.1109/TPAMI.2002.1017623
- **DOI:** 10.1109/TPAMI.2002.1017623
- **Tür:** dergi (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** doku öznitelikleri
- **Yöntem (2–3 cümle):** LBP_{P,R} = Σ_{p=0}^{P−1} s(g_p − g_c) 2^p, x ≥ 0 ise s(x) = 1; döndürmeden bağımsız 'uniform' örüntüler LBP^{riu2}_{P,R}; örüntü histogramı öznitelik vektörüdür.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.4 — ikinci doku ailesi.
- **Eksikliği / sınırlılığı:** Doğrulanmış BUS'a özgü değerlendirme bulunamadı; LBP–GLCM doğrudan kıyası yok.

#### [C11] Gri düzey nicelemesine göre eş-oluşum doku istatistikleri (Gómez vd., 2012)
- **APA 7 künyesi:** Gómez, W., Pereira, W. C. A., & Infantosi, A. F. C. (2012). Analysis of co-occurrence texture statistics as a function of gray-level quantization for classifying breast ultrasound. *IEEE Transactions on Medical Imaging, 31*(10), 1889–1899. https://doi.org/10.1109/TMI.2012.2206398
- **DOI:** 10.1109/TMI.2012.2206398
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 436 BUS görüntüsü (217 karsinom, 219 benign; tek merkez)
- **Görev:** sınıflandırma (benign/malign)
- **Yöntem (2–3 cümle):** Lezyonun en küçük sınırlayıcı dikdörtgeninde 22 GLCM istatistiği (6 niceleme düzeyi × 4 yön × 10 mesafe); mRMR sıralaması; artımlı öznitelik eklemeli Fisher LDA; AUC.
- **Sonuçlar:** Özet: yönlere göre ortalanmış tanımlayıcılarla en iyi AUC yalnızca 0.81 (32 gri düzey, 109 öznitelik); ortalanmamış özniteliklerle her niceleme düzeyinde **AUC 0.87** (17–24 öznitelik); en katkılı olanlar 90° yönde ve 5 pikselden uzun mesafede hesaplanan kontrast ve korelasyon.
- **Değerlendirme protokolü:** özette belirtilmemiş (mRMR'nin CV'ye göre iç içeliği belirtilmemiş); hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Yöntem 3.4–3.5 (GLCM parametre seçimi: yön ortalaması alma, 90° ve d > 5 tut; BUS'ta mRMR kullanımı) ve Tartışma. Dikey (aksiyel) yönün tanısal olması dikey flip yasağımızla tutarlı.
- **Eksikliği / sınırlılığı:** Tek merkez; yalnızca özet.

#### [C12] Morfolojik özniteliklerin değişmezliği ve ayırt ediciliği (Gómez-Flores & Hernández-López, 2020)
- **APA 7 künyesi:** Gómez-Flores, W., & Hernández-López, J. (2020). Assessment of the invariance and discriminant power of morphological features under geometric transformations for breast tumor classification. *Computer Methods and Programs in Biomedicine, 185*, Article 105173. https://doi.org/10.1016/j.cmpb.2019.105173
- **DOI:** 10.1016/j.cmpb.2019.105173
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 2.054 BUS görüntüsü + 892 mamogram
- **Görev:** sınıflandırma (benign/malign)
- **Yöntem (2–3 cümle):** 39 morfolojik öznitelik (bölge ve sınır tabanlı); değişmezliği test etmek için döndürme/ölçek artırma; LDA; AUC ve göreli fark (RD).
- **Sonuçlar:** Özet: **convexity** hem BUS hem mamografide en ayırt edici (AUC > 0.81, RD < 1×10⁻²); roundness en değişmez (RD < 1×10⁻³) ama daha zayıf (AUC < 0.72); 'bölge tabanlı öznitelikler sınır tabanlılardan daha ayırt edici ve değişmez'; 'değişmez bir öznitelik ayırt edici olmak zorunda değil'. BUS'ta en ayırt edici + değişmez öznitelikler birlikte LDA ile ACC 0.88, SEN 0.81, SPE 0.91.
- **Değerlendirme protokolü:** özette belirtilmemiş; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Yöntem 3.4 (hangi şekil özniteliklerinin çekirdek set olacağı) ve Tartışma.
- **Eksikliği / sınırlılığı:** Yalnızca özet; yalnızca LDA; convexity tanımı (alan / dışbükey zarf alanı = solidity mi) doğrulanmadı.

#### [C13] Doku ve morfolojik parametrelerin birleşik performansı (Alvarenga vd., 2012)
- **APA 7 künyesi:** Alvarenga, A. V., Infantosi, A. F. C., Pereira, W. C. A., & Azevedo, C. M. (2012). Assessing the combined performance of texture and morphological parameters in distinguishing breast tumors in ultrasound images. *Medical Physics, 39*(12), 7350–7358. https://doi.org/10.1118/1.4766268
- **DOI:** 10.1118/1.4766268
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** özette veri seti boyutu yok
- **Görev:** sınıflandırma (benign/malign)
- **Yöntem (2–3 cümle):** En çok 5 morfolojik + doku parametresi kombinasyonları üzerinde LDA; dışbükey çokgen tekniğinden normalize artık değeri (nrv).
- **Sonuçlar:** Özet: nrv en anlamlı tekil parametre; en iyi kombinasyon 2 morfolojik + 3 doku parametresi (nrv, con, std, R, asm(i)) tümörlerin 'yaklaşık %85'ini' doğru ayırdı (LDA).
- **Değerlendirme protokolü:** özette belirtilmemiş; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Yöntem 3.4 (dışbükey zarf tabanlı şekil + GLCM).
- **Eksikliği / sınırlılığı:** Kapsamlı küçük alt küme araması → iyimser yanlılık riski; veri seti boyutu bilinmiyor.

#### [C14] mRMR öznitelik seçimi (Peng vd., 2005)
- **APA 7 künyesi:** Peng, H., Long, F., & Ding, C. (2005). Feature selection based on mutual information criteria of max-dependency, max-relevance, and min-redundancy. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 27*(8), 1226–1238. https://doi.org/10.1109/TPAMI.2005.159
- **DOI:** 10.1109/TPAMI.2005.159
- **Tür:** dergi (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** öznitelik seçimi (filtre)
- **Yöntem (2–3 cümle):** Artımlı seçim max_{x_j ∈ X∖S} [ I(x_j; c) − (1/|S|) Σ_{x_i∈S} I(x_j; x_i) ] (MID biçimi); maksimum bağımlılığa yaklaştığı gösterilir.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.5 — seçim yöntemi 1 (filtre).
- **Eksikliği / sınırlılığı:** Sürekli özniteliklerde karşılıklı bilgi kestirimi ayrıklaştırma ya da yoğunluk kestirimi gerektirir.

#### [C15] LASSO (Tibshirani, 1996)
- **APA 7 künyesi:** Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. *Journal of the Royal Statistical Society Series B: Statistical Methodology, 58*(1), 267–288. https://doi.org/10.1111/j.2517-6161.1996.tb02080.x
- **DOI:** 10.1111/j.2517-6161.1996.tb02080.x
- **Tür:** dergi (temel yöntem; Crossref kap adı verildi — 1996 basılı adı 'Journal of the Royal Statistical Society: Series B (Methodological)', APA'da biri tutarlı seçilmeli)
- **Veri seti(leri):** n/a
- **Görev:** öznitelik seçimi (gömülü)
- **Yöntem (2–3 cümle):** Σ|βⱼ| ≤ t kısıtı altında Σ(yᵢ − Σⱼ βⱼxᵢⱼ)² minimize edilir (eşdeğer olarak λ‖β‖₁ cezası); bazı katsayılar tam sıfıra iner. Sınıflandırma için L1 cezalı lojistik varyant kullanılıp ilke için C15 atfedilir.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.5 — seçim yöntemi 2 (gömülü).
- **Eksikliği / sınırlılığı:** İlişkili bir gruptan tek öznitelik seçme eğilimi.

#### [C16] SVM-RFE (Guyon vd., 2002)
- **APA 7 künyesi:** Guyon, I., Weston, J., Barnhill, S., & Vapnik, V. (2002). Gene selection for cancer classification using support vector machines. *Machine Learning, 46*(1–3), 389–422. https://doi.org/10.1023/A:1012487302797
- **DOI:** 10.1023/A:1012487302797
- **Tür:** dergi (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** öznitelik seçimi (wrapper)
- **Yöntem (2–3 cümle):** Doğrusal SVM eğitilir, öznitelikler wᵢ² ile sıralanır, en düşük sıralı öznitelik(ler) çıkarılır ve tekrarlanır.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.5 — seçim yöntemi 3 (wrapper, RFE).
- **Eksikliği / sınırlılığı:** Doğrusal çekirdek sıralaması; hesaplama maliyeti.

#### [C17] SMOTE (Chawla vd., 2002)
- **APA 7 künyesi:** Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. *Journal of Artificial Intelligence Research, 16*, 321–357. https://doi.org/10.1613/jair.953
- **DOI:** 10.1613/jair.953
- **Tür:** dergi (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** sınıf dengesizliği
- **Yöntem (2–3 cümle):** Sentetik azınlık örneği x_new = xᵢ + λ(x_{nn} − xᵢ), λ ~ U(0,1), x_{nn} k en yakın azınlık komşusundan biri.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.6 — dengesizlik; proje kuralı 2 gereği yalnızca eğitim foldu içindeki pipeline'da (bkz. H4 [L1.2]).
- **Eksikliği / sınırlılığı:** Sınıf sınırı yakınında örtüşen örnekler üretebilir.

#### [C18] Destek vektör ağları — SVM (Cortes & Vapnik, 1995)
- **APA 7 künyesi:** Cortes, C., & Vapnik, V. (1995). Support-vector networks. *Machine Learning, 20*(3), 273–297. https://doi.org/10.1007/BF00994018
- **DOI:** 10.1007/BF00994018
- **Tür:** dergi (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Yumuşak marjinli SVM: yᵢ(w·xᵢ + b) ≥ 1 − ξᵢ, ξᵢ ≥ 0 kısıtları altında min ½‖w‖² + C Σξᵢ; çekirdeklerle doğrusal olmayan sınırlar.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.6 — sınıflandırıcı 1.
- **Eksikliği / sınırlılığı:** Ölçekleme ve C/γ ayarı gerekir.

#### [C19] Random Forest (Breiman, 2001)
- **APA 7 künyesi:** Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324
- **DOI:** 10.1023/A:1010933404324
- **Tür:** dergi (temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Bootstrap örneklerinde, her bölünmede rastgele öznitelik alt kümeleriyle büyütülmüş ağaç topluluğu; çoğunluk oyu; torba dışı (OOB) hata kestirimi.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.6 — sınıflandırıcı 2 (ve RF önemiyle gömülü seçim).
- **Eksikliği / sınırlılığı:** Saflık tabanlı önem ölçüleri yanlı.

#### [C20] XGBoost (Chen & Guestrin, 2016)
- **APA 7 künyesi:** Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785–794). ACM. https://doi.org/10.1145/2939672.2939785
- **DOI:** 10.1145/2939672.2939785
- **Tür:** konferans (temel yöntem; Crossref çıktısında yalnızca ana başlık 'XGBoost' göründü — alt başlık ACM DL'de teyit edilmeli)
- **Veri seti(leri):** n/a
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Düzenlileştirilmiş amaç Σ l(yᵢ, ŷᵢ) + Σ_k Ω(f_k), Ω(f) = γT + ½λ‖w‖²; ikinci derece (gradyan/Hessian) toplamsal ağaç boosting ile optimize edilir.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.6 — sınıflandırıcı 3.
- **Eksikliği / sınırlılığı:** Çok hiperparametre; ~1,9 bin örnekte validation ile ayarlanmazsa aşırı uyum riski.

#### [C21] Bilgisayarlı BI-RADS öznitelikleri ve ML ile BUS CAD (Shan vd., 2016)
- **APA 7 künyesi:** Shan, J., Alam, S. K., Garra, B., Zhang, Y., & Ahmed, T. (2016). Computer-aided diagnosis for breast ultrasound using computerized BI-RADS features and machine learning methods. *Ultrasound in Medicine & Biology, 42*(4), 980–988. https://doi.org/10.1016/j.ultrasmedbio.2015.11.016
- **DOI:** 10.1016/j.ultrasmedbio.2015.11.016
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 283 patolojiyle doğrulanmış lezyon
- **Görev:** sınıflandırma (benign/malign)
- **Yöntem (2–3 cümle):** Görüntüden bilgisayarla hesaplanan BI-RADS sözlük öznitelikleri; sınıflandırma performansıyla yönlendirilen 'aşağıdan yukarı' wrapper seçim; karar ağacı, YSA, RF ve SVM.
- **Sonuçlar:** Özet: en iyi AUC 0.84 (SVM, accuracy %77.7); en iyi accuracy %78.5 (RF, AUC 0.83); 'lezyon kenarı (margin) ve yönelimi (orientation) tüm ML yöntemlerinde ortak optimum öznitelikler'.
- **Değerlendirme protokolü:** 10-fold CV; seçimin CV'ye göre iç içeliği belirtilmemiş; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Hattımızın en yakın analoğu (öznitelik çıkarımı + seçim + klasik sınıflandırıcı): İlgili Çalışmalar + Tartışma. 'Orientation' derinlik/genişlik oranı olarak uygulanabilir (tanım eşlemesi doğrulanmadı). Not: 'BI-RADS öznitelikleri' radyoloğun BI-RADS kategorisi değil, görüntüden hesaplanan tanımlayıcılar — kural 4 ile çelişmez, makalede ayrım açık yazılmalı.
- **Eksikliği / sınırlılığı:** Küçük veri seti; seçim iç içeliği belirtilmemiş; posterior akustik özniteliklerin aday sette olup olmadığı tam metin gerektirir.

#### [C22] Ağırlıklı BI-RADS sınıflarına dayalı BUS CAD (Rodríguez-Cristerna vd., 2018)
- **APA 7 künyesi:** Rodríguez-Cristerna, A., Gómez-Flores, W., & de Albuquerque Pereira, W. C. (2018). A computer-aided diagnosis system for breast ultrasound based on weighted BI-RADS classes. *Computer Methods and Programs in Biomedicine, 153*, 33–40. https://doi.org/10.1016/j.cmpb.2017.10.004
- **DOI:** 10.1016/j.cmpb.2017.10.004
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 1.128 biyopsiyle doğrulanmış lezyon (781 benign, 347 malign), BI-RADS 2–5
- **Görev:** sınıflandırma (benign/malign + 3 sınıflı ağırlıklı BI-RADS)
- **Yöntem (2–3 cümle):** Üç 'ağırlıklı BI-RADS' sınıfında eğitilen random forest (RFw) ile patolojik sınıflarda eğitilen RF (RFp) karşılaştırılıyor; öznitelik seti özette tanımlanmamış.
- **Sonuçlar:** Özet: RFw AUC 0.872, SEN 0.826, SPE 0.919; RFp AUC 0.868, SEN 0.808, SPE 0.929; RFw AUC ve SEN'de anlamlı daha iyi (tek yönlü ANOVA, p < 0.001); RFw 3 sınıflı MCC 0.614.
- **Değerlendirme protokolü:** yeniden örnekleme protokolü özette belirtilmemiş; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (BUS'ta RF; dengesizlik yönetimi). **BI-RADS'ı hedef tanımında kullanır** (girdi değil) — radyolog yargısı enjekte eder; kural 4 nedeniyle yinelenecek yöntem olarak değil, ilgili çalışma olarak çerçevelenmeli.
- **Eksikliği / sınırlılığı:** BI-RADS hedef tanımında; öznitelik seti özette yok; protokol bilinmiyor.

#### [C23] Doku ve morfolojik özniteliklerle BUS CAD (Wu & Moon, 2008)
- **APA 7 künyesi:** Wu, W.-J., & Moon, W. K. (2008). Ultrasound breast tumor image computer-aided diagnosis with texture and morphological features. *Academic Radiology, 15*(7), 873–880. https://doi.org/10.1016/j.acra.2008.01.010
- **DOI:** 10.1016/j.acra.2008.01.010
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 210 görüntü (120 benign, 90 malign)
- **Görev:** sınıflandırma (benign/malign)
- **Yöntem (2–3 cümle):** Level-set segmentasyon; otokovaryans doku öznitelikleri + solidity; SVM.
- **Sonuçlar:** Özet: accuracy %92.86, sensitivity %94.44, specificity %91.67, PPV %89.47, NPV %95.65; kombinasyon yalnızca morfolojili sistemlere göre eğitim süresini kısalttı.
- **Değerlendirme protokolü:** özette belirtilmemiş; hasta düzeyi: belirtilmemiş (muhtemelen C24 ile aynı hasta başına tek görüntülü veri tabanı — çıkarım)
- **Bizim projeyle ilişkisi:** Yöntem 3.4 (solidity + doku) ve 3.6 (SVM).
- **Eksikliği / sınırlılığı:** Küçük, eski, tek sistem; C24 ile aynı sınıf sayıları ve ortak yazarlar → bağımsız kanıt sayılmamalı (doğrulanmadı).

#### [C24] Otomatik segmentasyon ve morfolojiye dayalı tanı (Chang vd., 2005)
- **APA 7 künyesi:** Chang, R.-F., Wu, W.-J., Moon, W. K., & Chen, D.-R. (2005). Automatic ultrasound segmentation and morphology based diagnosis of solid breast tumors. *Breast Cancer Research and Treatment, 89*(2), 179–185. https://doi.org/10.1007/s10549-004-2043-z
- **DOI:** 10.1007/s10549-004-2043-z
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 210 görüntü, hasta başına bir (120 benign / 90 karsinom; ATL HDI 3000)
- **Görev:** ikisi (segmentasyon + sınıflandırma)
- **Yöntem (2–3 cümle):** Level-set segmentasyon; 6 morfolojik öznitelik; SVM.
- **Sonuçlar:** Özet: accuracy %90.95 (191/210), sensitivity %88.89 (80/90), specificity %92.5 (111/120), PPV %89.89, NPV %91.74. Yazarlar dokunun 'sisteme bağımlı', morfolojinin US sistem ayarları ve cihazlarından 'neredeyse bağımsız' olduğunu savunuyor.
- **Değerlendirme protokolü:** CV şeması özette belirtilmemiş; hasta düzeyi: evet (yapı gereği — hasta başına tek görüntü)
- **Bizim projeyle ilişkisi:** Yöntem 3.4 (morfoloji gerekçesi: tarayıcı bağımsızlığı) — çok cihazlı BUS-BRA'da şekil-only / doku-only / birleşik kolları ayrı raporlama gerekçesi.
- **Eksikliği / sınırlılığı:** Tek tarayıcı; öncü ama eski.

#### [C25] Ultrasonografide meme lezyonu sınıflandırma performansının iyileştirilmesi (Gómez Flores vd., 2015)
- **APA 7 künyesi:** Gómez Flores, W., Pereira, W. C. A., & Infantosi, A. F. C. (2015). Improving classification performance of breast lesions on ultrasonography. *Pattern Recognition, 48*(4), 1125–1136. https://doi.org/10.1016/j.patcog.2014.06.006
- **DOI:** 10.1016/j.patcog.2014.06.006
- **Tür:** dergi (**tam metin okundu**, 2026-12-08; PDF Taha tarafından indirildi). Sayfalar PDF sayfasıdır; dergi sayfası = PDF sayfası + 1124.
- **Veri seti(leri):** 641 BUS görüntüsü, hasta başına bir görüntü (413 benign / 228 malign, biyopsiyle doğrulanmış); INCa Rio de Janeiro, tek cihaz (Siemens Sonoline Sienna) (s. 2). BUS-BRA ile aynı kurum, ama herkese açık BUS-BRA'da Siemens cihazı yok.
- **Görev:** sınıflandırma (benign/malign)
- **Yöntem (2–3 cümle):** Lezyonlar grubun otomatik watershed tabanlı yöntemiyle segmentlenmiş (s. 2). Maskeden 26 morfolojik, sınırlayıcı kutudan 1.465 doku özniteliği; mutual information tabanlı mRMR sıralaması + artımlı alt küme; sınıflandırıcı LFDA (doğrusal); performans .632+ bootstrap (500 örnek) ile AUC; ANOVA + Scheffé ile en iyi sonuca istatistiksel olarak denk en küçük alt küme seçilmiş.
- **Sonuçlar:** 5 morfolojik öznitelik **AUC 0.942** (elliptic-normalized skeleton, orientation, number of substantial protuberances and depressions, depth-to-width ratio, overlap ratio); en iyi doku seti 4 öznitelik **AUC 0.897** (otokorelasyon, GLCM difference entropy d = 1 θ = 90°, fraktal katsayı, otokovaryans) (özet; s. 7). Birleşik setin en iyi küçük alt kümesi morfolojik setle **aynı** çıkmış; en iyi birleşik set 57 öznitelikle AUC 0.950, ama 5'li morfolojik setten istatistiksel olarak farklı değil (s. 7). Yazarlar "morfoloji dokudan daha ayırt edici; birleştirmek gereksiz" sonucuna varıyor (s. 10). Literatürdeki 11 öznitelik setini geçiyor.
- **Değerlendirme protokolü:** .632+ bootstrap; **mRMR sıralaması tüm veri seti üzerinde, bootstrap'tan önce yapılmış** (s. 6) → seçim yeniden örneklemenin dışında kaldığı için sonuçlar iyimser olabilir (H2/H4'teki uyarı). Hasta düzeyi: sorun yok (hasta başına tek görüntü).
- **Bizim projeyle ilişkisi:** Yöntem 3.4 (şekil özniteliklerinin önceliği; depth-to-width ratio, orientation ve dışbükey zarf/elips tabanlı ölçüler aday listemizde olmalı), Yöntem 3.5 (BUS'ta mRMR emsali ve fold içi seçim kuralımızın neden gerekli olduğuna örnek), Tartışma (morfoloji > doku; birleştirmenin sınırlı katkısı — A24'ün BUS-BRA bulgusuyla tutarlı).
- **Eksikliği / sınırlılığı:** Tek merkez, tek cihaz, 641 görüntü; otomatik segmentasyon maskesi; öznitelik seçimi değerlendirme döngüsünün dışında; yalnızca LFDA.

#### [C26] Ultrason görüntüleriyle otomatik meme kanseri tespiti ve sınıflandırması: bir derleme (Cheng vd., 2010) — içerik okunmadı
- **APA 7 künyesi:** Cheng, H. D., Shan, J., Ju, W., Guo, Y., & Zhang, L. (2010). Automated breast cancer detection and classification using ultrasound images: A survey. *Pattern Recognition, 43*(1), 299–317. https://doi.org/10.1016/j.patcog.2009.05.012
- **DOI:** 10.1016/j.patcog.2009.05.012
- **Tür:** dergi (derleme; **künye doğrulandı, içerik okunmadı**)
- **Veri seti(leri):** n/a
- **Görev:** derleme (klasik BUS CAD)
- **Yöntem (2–3 cümle):** Klasik BUS CAD hattı (ön-işlem → segmentasyon → öznitelik → seçim → sınıflandırma) üzerine derleme (başlık/kapsam; içerik okunmadı).
- **Sonuçlar:** n/a
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş — klasik CAD hattı için genel arka plan atfı (belirli bir iddia için değil).
- **Eksikliği / sınırlılığı:** İçerik okunmadı; eski (2010).

#### [C27] BI-RADS tabanlı klasik CAD — *Manus taramasından*
- **APA 7 künyesi:** Shen, W.-C., Chang, R.-F., Moon, W. K., Chou, Y.-H., & Huang, C.-S. (2007). Breast ultrasound computer-aided diagnosis using BI-RADS features. *Academic Radiology, 14*(8), 928–939.
- **DOI:** 10.1016/j.acra.2007.04.016
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** 265 patolojiyle doğrulanmış kitle (180 benign, 85 malign).
- **Görev:** BI-RADS ultrason özelliklerinden benign/malign CAD.
- **Yöntem (2–3 cümle):** Sekiz nicel BI-RADS özelliği lojistik regresyonla birleştirilmiş; ileriye ekleme/geriye çıkarma ve ROC analizi uygulanmış.
- **Sonuçlar:** Abstract: doğruluk %91,70; duyarlılık %90,59; özgüllük %92,22; AUC 0,97.
- **Değerlendirme protokolü:** 10-fold çapraz doğrulama; makale rastgele olgu katları bildiriyor.
- **Hasta düzeyi:** Belirtilmemiş; olgu katlarının hasta kimliğiyle gruplanıp gruplanmadığı açıklanmamış.
- **Bizim projeyle ilişkisi:** BI-RADS morfoloji tanımlayıcılarını el yapımı özelliklere çevirmek ve yorumlanabilir sınıflandırıcı kurmak için doğrudan dayanak.
- **Eksikliği / sınırlılığı:** Tek merkezli eski kohort; harici doğrulama yok.

#### [C28] LASSO radyomik özellikleriyle malignite tahmini — *Manus taramasından*
- **APA 7 künyesi:** Nicosia, L., Pesapane, F., Bozzini, A. C., Latronico, A., Rotili, A., Ferrari, F., Signorelli, G., Raimondi, S., Vignati, S., Gaeta, A., Bellerba, F., Origgi, D., De Marco, P., Castiglione Minischetti, G., Sangalli, C., Montesano, M., Palma, S., & Cassano, E. (2023). Prediction of the malignancy of a breast lesion detected on breast ultrasound: Radiomics applied to clinical practice. *Cancers, 15*(3), 964.
- **DOI:** 10.3390/cancers15030964
- **Tür:** Hakemli dergi araştırma makalesi.
- **Veri seti(leri):** Tek merkezli, biyopsili 365 lezyon/362 hasta; BI-RADS > 3.
- **Görev:** Benign/malign sınıflandırma; radyomik, klinik, BI-RADS ve S-Detect değerlerini birleştirme.
- **Yöntem (2–3 cümle):** Manuel lezyon maskelerinden 7 US radyomik özelliği LASSO lojistik regresyonla seçilmiş; 10-fold CV ile lambda belirlenmiş. Lojistik modeller klinik ve BI-RADS ile genişletilmiş.
- **Sonuçlar:** Tablo 3: radyomik model AUC eğitim 0,773, test 0,640; klinik değişkenlerle düzeltilmiş AUC eğitim 0,842, test 0,781. Tablo 4/Abstract: radyomik + klinik + BI-RADS + S-Detect birleşik model AUC 0,914; bu analiz 209 olguda eğitim/test ayrımı olmadan yapılmış.
- **Değerlendirme protokolü:** 255 eğitim/110 test (%70/%30); LASSO lambda seçimi 10-fold CV; S-Detect alt grup test ayrımı yok.
- **Hasta düzeyi:** Belirtilmemiş; atama lezyon düzeyinde tarif edilmiş.
- **Bizim projeyle ilişkisi:** LASSO, radyomik ve klinik BI-RADS birleşimini tartışmak için; özellik seçimi/sınıflandırma yöntemleri bölümüne atıf.
- **Eksikliği / sınırlılığı:** Retrospektif tek merkez; alt grup birleşik modelinin bağımsız test sonucu yok.

### D. Derin segmentasyon

#### [D1] U-Net (Ronneberger vd., 2015)
- **APA 7 künyesi:** Ronneberger, O., Fischer, P., & Brox, T. (2015). U-Net: Convolutional networks for biomedical image segmentation. In *Medical Image Computing and Computer-Assisted Intervention – MICCAI 2015* (Lecture Notes in Computer Science, pp. 234–241). Springer International Publishing. https://doi.org/10.1007/978-3-319-24574-4_28
- **DOI:** 10.1007/978-3-319-24574-4_28
- **Tür:** konferans (LNCS bölümü; LNCS cilt numarası Crossref'te yok — bilinmiyor)
- **Veri seti(leri):** biyomedikal (mikroskopi) — sonuç değil mimari atfı
- **Görev:** segmentasyon (mimari)
- **Yöntem (2–3 cümle):** Simetrik enkoder–dekoder tam evrişimli ağ; atlama bağlantıları aynı çözünürlükteki enkoder özniteliklerini dekodere birleştirir.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş ve Yöntem 3.3 — karşılaştırdığımız iki mimariden biri.
- **Eksikliği / sınırlılığı:** Mikroskopi için tasarlanmış, sıfırdan eğitim; düz atlama bağlantıları yalnızca aynı ölçekteki öznitelikleri birleştirir (D3 bu noktaya itiraz eder).

#### [D2] UNet++ — DLMIA 2018 çalıştay sürümü (Zhou vd., 2018)
- **APA 7 künyesi:** Zhou, Z., Rahman Siddiquee, M. M., Tajbakhsh, N., & Liang, J. (2018). UNet++: A nested U-Net architecture for medical image segmentation. In *Deep Learning in Medical Image Analysis and Multimodal Learning for Clinical Decision Support* (Lecture Notes in Computer Science, pp. 3–11). Springer International Publishing. https://doi.org/10.1007/978-3-030-00889-5_1
- **DOI:** 10.1007/978-3-030-00889-5_1
- **Tür:** konferans/çalıştay (LNCS bölümü; cilt bilinmiyor)
- **Veri seti(leri):** n/a
- **Görev:** segmentasyon (mimari)
- **Yöntem (2–3 cümle):** Enkoder ile dekoder arasında iç içe, yoğun atlama yolları; derin denetim.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (D3 tercih edilen atıftır).
- **Eksikliği / sınırlılığı:** Ultrason değerlendirmesi yok.

#### [D3] UNet++ — IEEE TMI 2020 genişletilmiş sürüm (Zhou vd., 2020)
- **APA 7 künyesi:** Zhou, Z., Siddiquee, M. M. R., Tajbakhsh, N., & Liang, J. (2020). UNet++: Redesigning skip connections to exploit multiscale features in image segmentation. *IEEE Transactions on Medical Imaging, 39*(6), 1856–1867. https://doi.org/10.1109/TMI.2019.2959609
- **DOI:** 10.1109/TMI.2019.2959609
- **Tür:** dergi (özet okundu; mimari atfı)
- **Veri seti(leri):** altı tıbbi segmentasyon veri seti (BT, MR, EM; ultrason yok)
- **Görev:** segmentasyon (mimari)
- **Yöntem (2–3 cümle):** Tek enkoderi paylaşan, derin denetimle eğitilen farklı derinlikte U-Net'lerin verimli topluluğu; atlama bağlantıları farklı anlamsal ölçekleri toplayacak şekilde yeniden tasarlanmış; hızlı çıkarım için budanabilir.
- **Sonuçlar:** Özet: UNet++ veri setleri ve omurgalar boyunca temel modelleri 'tutarlı biçimde geçiyor' ve farklı boyuttaki nesnelerde segmentasyon kalitesini artırıyor.
- **Değerlendirme protokolü:** uygulanamaz (bu projede mimari atfı); hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar — çalıştırmadığımız U-Net varyantı.
- **Eksikliği / sınırlılığı:** Ultrason değerlendirmesi yok; meme US'de GG-Net (D13, Tablo 5) BUSI'de UNet++'ı U-Net'in altında buldu.

#### [D4] Attention U-Net (Oktay vd., 2018) — preprint
- **APA 7 künyesi:** Oktay, O., Schlemper, J., Le Folgoc, L., Lee, M., Heinrich, M., Misawa, K., Mori, K., McDonagh, S., Hammerla, N. Y., Kainz, B., Glocker, B., & Rueckert, D. (2018). *Attention U-Net: Learning where to look for the pancreas* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1804.03999
- **DOI:** 10.48550/arXiv.1804.03999
- **Tür:** **preprint** (arXiv:1804.03999; yorum alanı MIDL'18 kabulü diyor, MIDL DOI'si çözülmedi; arXiv özet sayfası doğrulandı, DataCite DOI'sinin kendisi değil)
- **Veri seti(leri):** pankreas BT
- **Görev:** segmentasyon (mimari)
- **Yöntem (2–3 cümle):** U-Net atlama bağlantılarına dikkat kapıları ekleyen mimari (pankreas BT).
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar — yalnızca 'Attention U-Net' adının kaynağı gerekiyorsa; hakemli atıf için D5 tercih edilmeli.
- **Eksikliği / sınırlılığı:** Preprint; atıf sayısı alınmadı.

#### [D5] Dikkat kapılı ağlar (Schlemper vd., 2019)
- **APA 7 künyesi:** Schlemper, J., Oktay, O., Schaap, M., Heinrich, M., Kainz, B., Glocker, B., & Rueckert, D. (2019). Attention gated networks: Learning to leverage salient regions in medical images. *Medical Image Analysis, 53*, 197–207. https://doi.org/10.1016/j.media.2019.01.012
- **DOI:** 10.1016/j.media.2019.01.012
- **Tür:** dergi (özet okundu)
- **Veri seti(leri):** fetal US tarama düzlemi sınıflandırması; iki 3B abdominal BT veri setinde segmentasyon
- **Görev:** ikisi (mimari bileşen)
- **Yöntem (2–3 cümle):** U-Net ya da VGG'ye eklenebilen dikkat kapıları (AG): ilgisiz bölgeleri bastırıp belirgin öznitelikleri öne çıkarmayı az ek hesapla öğrenir.
- **Sonuçlar:** Özet: AG'ler temel mimarilerin tahmin performansını farklı veri setleri ve eğitim boyutlarında 'tutarlı biçimde iyileştiriyor', hesaplama verimliliğini koruyarak.
- **Değerlendirme protokolü:** uygulanamaz (bu projede mimari atfı); hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar — meme US'de kullanılan dikkat varyantları (D10, D12, D15) için hakemli Attention U-Net atfı.
- **Eksikliği / sınırlılığı:** Meme US segmentasyonu yok; segmentasyon sonuçları BT'de.

#### [D6] DeepLabV3+ (Chen vd., 2018)
- **APA 7 künyesi:** Chen, L.-C., Zhu, Y., Papandreou, G., Schroff, F., & Adam, H. (2018). Encoder-decoder with atrous separable convolution for semantic image segmentation. In *Computer Vision – ECCV 2018* (Lecture Notes in Computer Science, pp. 833–851). Springer International Publishing. https://doi.org/10.1007/978-3-030-01234-2_49
- **DOI:** 10.1007/978-3-030-01234-2_49
- **Tür:** konferans (LNCS bölümü; cilt bilinmiyor)
- **Veri seti(leri):** doğal görüntü anlamsal segmentasyonu — mimari atfı
- **Görev:** segmentasyon (mimari)
- **Yöntem (2–3 cümle):** DeepLabV3 enkoderi (atrous evrişim + çok ölçekli bağlam için atrous uzamsal piramit havuzlama, ASPP) ve nesne sınırlarını iyileştiren basit dekoder; atrous derinlemesine ayrılabilir evrişimler.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.3 — karşılaştırdığımız ikinci mimari (BUS-BRA yazarlarının temel modeli de DeepLabV3+, A1).
- **Eksikliği / sınırlılığı:** Doğal görüntülerde tasarlanıp kıyaslanmış.

#### [D7] ResNet — enkoder omurgası (He vd., 2016)
- **APA 7 künyesi:** He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. In *2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR)* (pp. 770–778). IEEE. https://doi.org/10.1109/CVPR.2016.90
- **DOI:** 10.1109/CVPR.2016.90
- **Tür:** konferans (özet okundu; temel yöntem)
- **Veri seti(leri):** ImageNet, COCO
- **Görev:** sınıflandırma (omurga)
- **Yöntem (2–3 cümle):** Artık öğrenme: katmanlar girişlerine göre artık fonksiyonlar öğrenir; çok derin ağların (ImageNet'te 152 katmana kadar) optimizasyonunu kolaylaştırır.
- **Sonuçlar:** Özet: topluluk ImageNet testinde %3.57 top-5 hata (ILSVRC 2015 sınıflandırma birincisi); COCO tespitinde %28 göreli iyileşme.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.3 ve 3.6 — U-Net ve DeepLabV3+ için ImageNet ön-eğitimli enkoder, uçtan uca sınıflandırıcı omurgası.
- **Eksikliği / sınırlılığı:** Doğal görüntü; tıbbi değil.

#### [D8] Dice katsayısı (Dice, 1945)
- **APA 7 künyesi:** Dice, L. R. (1945). Measures of the amount of ecologic association between species. *Ecology, 26*(3), 297–302. https://doi.org/10.2307/1932409
- **DOI:** 10.2307/1932409
- **Tür:** dergi (yalnızca künye doğrulandı; metin okunmadı)
- **Veri seti(leri):** n/a
- **Görev:** metrik
- **Yöntem (2–3 cümle):** Dice örtüşme katsayısının özgün kaynağı.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.7 — metrik denklemi.
- **Eksikliği / sınırlılığı:** Metin okunmadı.

#### [D9] Tıbbi segmentasyon metrikleri: analiz, seçim ve araç (Taha & Hanbury, 2015)
- **APA 7 künyesi:** Taha, A. A., & Hanbury, A. (2015). Metrics for evaluating 3D medical image segmentation: Analysis, selection, and tool. *BMC Medical Imaging, 15*(1), Article 29. https://doi.org/10.1186/s12880-015-0068-x
- **DOI:** 10.1186/s12880-015-0068-x
- **Tür:** dergi (açık erişim; tam metin okundu — PMC4533825)
- **Veri seti(leri):** n/a (metrik derlemesi)
- **Görev:** metrik
- **Yöntem (2–3 cümle):** 20 değerlendirme metriğinin özellikleri, seçim protokolü ve açık kaynak araç (EvaluateSegmentation).
- **Sonuçlar:** Tam metin: 'Dice katsayısı tıbbi hacim segmentasyonlarını doğrulamada en çok kullanılan metrik'; Jaccard ve F-ölçüsü Dice ile 'aynı sıralamayı verir'; 'HD genellikle aykırı değerlere duyarlı… doğrudan kullanılması önerilmez' — maksimum yerine q'uncu yüzdelik (Huttenlocher vd.); araç ör. HD@0.9 kabul eder; sınır doğruluğu önemliyse mesafe tabanlı metrikler önerilir.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.7 (Dice + IoU + HD95 gerekçesi); Deneysel Sonuçlar (Dice ve IoU monoton ilişkili → aynı sıralama).
- **Eksikliği / sınırlılığı:** 3B hacimler için yazılmış; 'HD95' (95. yüzdelik) bu makalenin öngördüğü özel q seçimi değil.

#### [D10] Focal Tversky kaybı + geliştirilmiş Attention U-Net (Abraham & Khan, 2019)
- **APA 7 künyesi:** Abraham, N., & Khan, N. M. (2019). A novel focal Tversky loss function with improved attention U-Net for lesion segmentation. In *2019 IEEE 16th International Symposium on Biomedical Imaging (ISBI 2019)* (pp. 683–687). IEEE. https://doi.org/10.1109/ISBI.2019.8759329
- **DOI:** 10.1109/ISBI.2019.8759329
- **Tür:** konferans (tam metin arXiv v1 1810.07842'den okundu; ISBI sürümü farklı olabilir)
- **Veri seti(leri):** BUS 2017 Dataset B (UDIAT, 163 görüntü, 'farklı kadınlardan', ort. 760×570) + ISIC 2018
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Küçük, dengesiz lezyonlar için precision–recall dengesini kuran focal Tversky kaybı (α = 0.7, β = 0.3, γ = 4/3); çok ölçekli giriş piramidi ve derin denetimli Attention U-Net ile birleştirilmiş.
- **Sonuçlar:** Tablo 1 (40 test görüntüsü, ort. ± sd): U-Net + Dice kaybı DSC **0.547 ± 0.04**; Attention U-Net + Dice 0.615 ± 0.020; Attention U-Net + çoklu giriş + Tversky 0.751 ± 0.042; + focal Tversky **0.804 ± 0.024** (precision 0.829, recall 0.817). Özet: lezyonlar BUS 2017'de görüntü alanının **%4.84**'ü; standart U-Net'e göre +%25.7.
- **Değerlendirme protokolü:** 128×128; 75/25 eğitim–test; ablasyon 5-fold CV ile; augmentasyon ve transfer öğrenme yok; hasta düzeyi: belirtilmemiş (her görüntü farklı kadından → fiilen hasta ayrık; çıkarım)
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar + Deneysel Sonuçlar (Dataset B temel değeri; küçük lezyon ve sınıf dengesizliği; kayıp seçiminin önemi).
- **Eksikliği / sınırlılığı:** Çok küçük veri (~120 eğitim / 40 test); sıfırdan, augmentasyonsuz U-Net zayıf temel model; bu örneklem boyutunda sıralama kararsız.

#### [D11] Seçici çekirdekli U-Net ve çok merkezli dış test (Byra vd., 2020)
- **APA 7 künyesi:** Byra, M., Jarosik, P., Szubert, A., Galperin, M., Ojeda-Fournier, H., Olson, L., O'Boyle, M., Comstock, C., & Andre, M. (2020). Breast mass segmentation in ultrasound with selective kernel U-Net convolutional neural network. *Biomedical Signal Processing and Control, 61*, Article 102027. https://doi.org/10.1016/j.bspc.2020.102027
- **DOI:** 10.1016/j.bspc.2020.102027
- **Tür:** dergi (yazar el yazması PMC8545275'ten tam metin okundu)
- **Veri seti(leri):** Geliştirme: UCSD'den 882 kitle (Siemens Acuson %59, GE L9 %21, ATL HDI %20); dış test: UDIAT/Dataset B (163), OASBUD (100), BUSI (630, çok kitleli görüntüler çıkarılmış)
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Blokları seçici çekirdek kullanan U-Net: dikkat mekanizması genişletilmiş ve olağan evrişimleri birleştirerek alıcı alanı kitle boyutuna uyarlar.
- **Sonuçlar:** İç test (Özet/Tablo 1; 150 görüntü): SK-U-Net ort. Dice **0.826** vs U-Net **0.778**. Dış, ince ayarsız (Tablo 2): UDIAT 0.780, OASBUD 0.676, BUSI 0.646; ince ayarla 0.791 / 0.726 / 0.709 (Özet: ~%6 iyileşme). IoU yok.
- **Değerlendirme protokolü:** 632/100/150 eğitim/validation/test, sınıf oranı korunarak; 224×224, 3×3 medyan filtre; sıfırdan eğitim; hasta düzeyi: belirtilmemiş (iç bölme); dış testler doğası gereği hasta ve merkez ayrık
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar + Deneysel Sonuçlar: veri setleri/cihazlar arası düşüşün en güçlü kanıtı. Tartışma: düşük kontrast, speckle, boyut değişkenliği; başarısızlıklar 'belirsiz kenarlar ve posterior akustik gölgelenme'de (Şekil 6) — dikey flip yasağımız için dolaylı gerekçe (çıkarım).
- **Eksikliği / sınırlılığı:** Tek eğitim/test bölmesi (CV yok, fold SD'si yok); U-Net yalnızca iç kıyasta; ön-eğitim yok.

#### [D12] STAN — küçük tümöre duyarlı ağ (Shareef vd., 2020)
- **APA 7 künyesi:** Shareef, B., Xian, M., & Vakanski, A. (2020). STAN: Small tumor-aware network for breast ultrasound image segmentation. In *2020 IEEE 17th International Symposium on Biomedical Imaging (ISBI)* (pp. 1–5). IEEE. https://doi.org/10.1109/ISBI45749.2020.9098691
- **DOI:** 10.1109/ISBI45749.2020.9098691
- **Tür:** konferans (Crossref başlığı 'Stan: Small Tumor-Aware Network…' yazıyor; tam metin arXiv 2002.01034'ten okundu)
- **Veri seti(leri):** BUSIS (562 görüntü, 3 hastane, 5 tarayıcı) ve UDIAT Dataset B (163)
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Blok başına 1×1, 3×3 ve 5×5 çekirdekli iki enkoder dalı; küçük tümörleri korumak için çok ölçekli bağlamı yüksek çözünürlüklü özniteliklerle birleştirir; Dice kaybı.
- **Sonuçlar:** Tablo 1, JI / DSC — BUSIS: U-Net 0.825 / **0.897**, SegNet 0.820 / 0.895, FCN-AlexNet 0.736 / 0.841, STAN 0.847 / **0.912**; Dataset B: U-Net 0.653 / **0.745**, SegNet 0.595 / 0.708, FCN-AlexNet 0.469 / 0.610, STAN 0.695 / **0.782**. Küçük tümörler (Tablo 2; en uzun eksen < 120 px): Dataset B U-Net DSC 0.681 (FPR 0.682) vs STAN 0.759 (FPR 0.400); BUSIS U-Net 0.843 vs STAN 0.870.
- **Değerlendirme protokolü:** 256×256 giriş, kaydırma augmentasyonu, 5-fold CV; FCN-AlexNet ImageNet ön-eğitimli, diğerleri sıfırdan; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar + Deneysel Sonuçlar: projemizle aynı 256×256 giriş; U-Net'in boyuta bağlı başarısızlığı; Dataset B ile çok tarayıcılı BUSIS arasındaki fark.
- **Eksikliği / sınırlılığı:** DeepLabV3+ temel modeli yok; SD yok; kısa ISBI makalesi; IEEE sürümü arXiv'den farklı olabilir.

#### [D13] GG-Net — küresel yönlendirme ağı; U-Net vs DeepLabV3+ doğrudan kıyası (Xue vd., 2021)
- **APA 7 künyesi:** Xue, C., Zhu, L., Fu, H., Hu, X., Li, X., Zhang, H., & Heng, P.-A. (2021). Global guidance network for breast lesion segmentation in ultrasound images. *Medical Image Analysis, 70*, Article 101989. https://doi.org/10.1016/j.media.2021.101989
- **DOI:** 10.1016/j.media.2021.101989
- **Tür:** dergi (tam metin arXiv 2104.01896 v1 + ar5iv HTML tablolarından okundu; MedIA sürümü farklı olabilir)
- **Veri seti(leri):** BUSI (normal görüntüler çıkarılmış, 3-fold CV); özel veri seti (2 Çin hastanesi, 200 hastadan 632 görüntü, 3 radyolog + kıdemli radyolog düzeltmesi, 7-fold CV)
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** ImageNet ön-eğitimli ResNeXt omurga + küresel yönlendirme bloğu (birleşik çok katmanlı özniteliklerle yönlendirilen uzamsal ve kanal yerel olmayan dikkat); sınır tespit modülleriyle derin denetim; CRF son-işlemi tüm kıyaslanan yöntemlere aynen uygulanmış; yöntemler açık kodlarından yeniden eğitilmiş.
- **Sonuçlar:** BUSI, normalsiz (Tablo 5; ort. ± sd, %; Jaccard / Dice / HD): U-Net 64.1 ± 1.8 / **73.3 ± 1.7** / 65.2; UNet++ 56.2 / 66.0 / 78.6; FPN 72.2 / 80.4 / 47.6; **DeepLabV3+ 68.2 ± 1.8 / 77.2 ± 1.6 / 54.4**; DAF 68.4 / 77.1; GG-Net 73.8 ± 1.1 / **82.1 ± 1.1** / 43.9. Özel veri (Tablo 4; Jaccard / Dice): U-Net 69.3 / 78.0; UNet++ 73.3 / 82.1; DeepLabV3+ 73.4 / 81.5; AG-UNet 74.1 / 82.8; GG-Net 79.1 / 87.1; HD U-Net 25.1, DeepLabV3+ 22.3, GG-Net 16.2. BUSI normaller dahil (Tablo 6) Dice: U-Net 58.8, UNet++ 52.1, DeepLabV3+ 62.1, GG-Net 64.1.
- **Değerlendirme protokolü:** 3-fold (BUSI) / 7-fold (özel) CV; augmentasyon döndürme + yatay flip; ± muhtemelen foldlar arası (doğrulanmadı); hasta düzeyi: belirtilmemiş (özel veride hasta başına ~3 görüntü → görüntü düzeyi CV'de sızıntı riski; gösterilmedi)
- **Bizim projeyle ilişkisi:** Deneysel Sonuçlar: meme US'de en net U-Net vs DeepLabV3+ kıyası (DeepLabV3+ +3.9 / +3.5 Dice) — BUS-BRA için test edilebilir hipotez; BUSI normal görüntülerinin rolü; Giriş: speckle, bulanık sınır, homojen olmayan yoğunluk, gölgeler.
- **Eksikliği / sınırlılığı:** Tablolarda PDF düzeninde yöntem adları bir satır kaymış (ar5iv ile kontrol edildi); HD birimi belirtilmemiş (muhtemelen piksel); DeepLabV3+ omurgası belirtilmemiş → mimari dışı karıştırıcılar.

#### [D14] SMU-Net — belirginlik yönlendirmeli, morfolojiye duyarlı U-Net (Ning vd., 2022) — yalnızca özet
- **APA 7 künyesi:** Ning, Z., Zhong, S., Feng, Q., Chen, W., & Zhang, Y. (2022). SMU-Net: Saliency-guided morphology-aware U-Net for breast lesion segmentation in ultrasound image. *IEEE Transactions on Medical Imaging, 41*(2), 476–490. https://doi.org/10.1109/TMI.2021.3116087
- **DOI:** 10.1109/TMI.2021.3116087
- **Tür:** dergi (**yalnızca özet**; paywall)
- **Veri seti(leri):** beş veri seti (özette adlandırılmamış)
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Ön plan ve arka plan belirginlik haritaları ana ve yardımcı ağı yönlendirir; arka plan destekli füzyon, şekil, kenar ve konum duyarlı birimler içeren orta akış (özet).
- **Sonuçlar:** Özet: 'beş veri setinde' birçok güncel yöntemden yüksek performans ve sağlamlık; **sayı yok**. Adlandırılan zorluklar: çevre doku ile lezyon arasında yoğunluk benzerliği, düşük kontrast ve bulanık sınır, belirgin şekil ve konum değişkenliği.
- **Değerlendirme protokolü:** bilinmiyor; hasta düzeyi: bilinmiyor
- **Bizim projeyle ilişkisi:** Giriş (zorluklar) ve İlgili Çalışmalar (morfolojiye duyarlı U-Net varyantları) — yalnızca nitel ifadeler için.
- **Eksikliği / sınırlılığı:** Doğrulanmış sayı yok.

#### [D15] AAU-Net — adaptif dikkatli U-Net (Chen vd., 2023) — yalnızca özet
- **APA 7 künyesi:** Chen, G., Li, L., Dai, Y., Zhang, J., & Yap, M. H. (2023). AAU-Net: An adaptive attention U-Net for breast lesions segmentation in ultrasound images. *IEEE Transactions on Medical Imaging, 42*(5), 1289–1300. https://doi.org/10.1109/TMI.2022.3226268
- **DOI:** 10.1109/TMI.2022.3226268
- **Tür:** dergi (**yalnızca özet**; arXiv sürümü yok)
- **Veri seti(leri):** üç açık meme US veri seti (özette adlandırılmamış)
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** U-Net'teki standart evrişimlerin yerine hibrit adaptif dikkat modülü (kanal ve uzamsal öz-dikkat) (özet).
- **Sonuçlar:** Özet: üç açık veri setinde birçok güncel yöntemden iyi, sağlamlık ve dış doğrulama analizleri; **sayı yok**. Zorluklar: 'benzer yoğunluk dağılımları, değişken tümör morfolojileri ve bulanık sınırlar… özellikle düzensiz şekilli malign tümörlerde'.
- **Değerlendirme protokolü:** bilinmiyor; hasta düzeyi: bilinmiyor
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (güncel dikkat U-Net'i); Giriş (zorluklar).
- **Eksikliği / sınırlılığı:** Doğrulanmış sayı yok.

#### [D16] RDAU-NET (Zhuang vd., 2019) — destekleyici, sayı çıkarılamadı
- **APA 7 künyesi:** Zhuang, Z., Li, N., Joseph Raj, A. N., Mahesh, V. G. V., & Qiu, S. (2019). An RDAU-NET model for lesion segmentation in breast ultrasound images. *PLOS ONE, 14*(8), Article e0221535. https://doi.org/10.1371/journal.pone.0221535
- **DOI:** 10.1371/journal.pone.0221535
- **Tür:** dergi (açık erişim; tam metin okundu, tablo değerleri çıkarılamadı)
- **Veri seti(leri):** Gelderse Vallei (NL), Shantou Üniversitesi ve UDIAT Dataset B'den 1.062 görüntü; 205 test görüntüsü (163 Dataset B + 42 Shantou)
- **Görev:** segmentasyon
- **Yöntem (2–3 cümle):** Artık birimli, enkoder sonrası genişletilmiş evrişimli ve düz atlama bağlantıları yerine dikkat kapılı U-Net.
- **Sonuçlar:** Özet: tüm metrikler (accuracy, Dice, AUC, precision, sensitivity, specificity, recall, F1, M-IOU) '%80'in üstünde'; Tablo 3–4 değerleri HTML'den çıkarılamadı → **kesin Dice/IoU yok**. Metin: U-Net, FCN8s/16s, SegNet, Residual U-Net vb.'yi 'çoğu parametrede' geçiyor.
- **Değerlendirme protokolü:** Tek sabit bölme 730 eğitim / 127 validation / 205 test; 128×128; augmentasyonda yatay flip; hasta düzeyi: hayır (görüntü düzeyi; hasta sayısı raporlanmamış)
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (artık + dikkat U-Net ailesi); Giriş ('yüksek gürültü, düşük kontrast ve zayıf sınır').
- **Eksikliği / sınırlılığı:** Çıkarılabilir sayı yok; tek bölme; test görüntüleri eğitimden farklı kaynaktan.

#### [D17] BUSI ve UDIAT üzerinde dikkatli U-Net segmentasyonu — *Manus taramasından*
- **APA 7 künyesi:** Pramanik, P., Roy, A., Cuevas, E., Perez-Cisneros, M., & Sarkar, R. (2024). DAU-Net: Dual attention-aided U-Net for segmenting tumor in breast ultrasound images. *PLOS ONE, 19*(5), e0303670.
- **DOI:** 10.1371/journal.pone.0303670
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** BUSI ve UDIAT (163 görüntü; makale 109 benign/54 malign sayıyor).
- **Görev:** Meme US tümör segmentasyonu.
- **Yöntem (2–3 cümle):** Residual U-Net’e konumsal CBAM ve bottleneck’te shifted-window attention ekleniyor; Dice+BCE+Focal loss.
- **Sonuçlar:** Abstract: BUSI Dice %74,23, UDIAT %78,58. BUSI Tablo 1: Dice 74,23 ± 0,67, IoU 65,32 ± 0,56; UDIAT Tablo 7: Dice 78,58, IoU 64,71.
- **Değerlendirme protokolü:** %70/%10/%20 train/test/validation; BUSI için ayrıca 5-fold sonuçlar.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** Dikkatli U-Net ve iki halka açık veri kümesi için segmentasyon kıyaslaması.
- **Eksikliği / sınırlılığı:** BUSI sayılarında metin içinde 780 toplamı ile 730 ifadesi tutarsız; bölme hasta bazında açıklanmıyor.

#### [D18] BUSI üzerinde dikkatli DeepLabV3+ — *Manus taramasından*
- **APA 7 künyesi:** Aggarwal, S., Garg, M., Kumar, A., & Kapila, R. (2024). Breast lesions segmentation from ultrasound images using DeepLabV3 + model with channel and spatial attention mechanism. *Discover Sustainability, 5*, Article 217.
- **DOI:** 10.1007/s43621-024-00424-x
- **Tür:** Hakemli araştırma makalesi.
- **Veri seti(leri):** BUSI; benign/malign iki sınıf için 647 görüntü.
- **Görev:** Benign/malign lezyon maskesi segmentasyonu.
- **Yöntem (2–3 cümle):** DeepLabV3+ encoder ve decoder’a CBAM dikkat bileşenleri eklenmiş; 256×256 yeniden boyutlandırma ve görüntü artırma.
- **Sonuçlar:** Abstract önerilen model için precision 0,974, recall 0,933, specificity 0,997, Dice 0,951, IoU 0,933. Tablo 3’te sınıfa özgü değerler farklı verildiğinden Abstract sonucu ayrı gösterilmeli.
- **Değerlendirme protokolü:** %80 eğitim/%20 test; eğitim kısmının %10’u validation.
- **Hasta düzeyi:** Belirtilmemiş; örnek/görüntü split’i tarif edilmiş.
- **Bizim projeyle ilişkisi:** DeepLabV3+ ve kanal/uzamsal dikkat tabanlı meme-US segmentasyon karşılaştırıcısı.
- **Eksikliği / sınırlılığı:** Dış test kümesi yok; özet ve sınıf bazlı tablo değerleri toplulaştırma yöntemi açıklanmadan uyuşmuyor.

### E. Derin sınıflandırma ve çok görevli modeller

#### [E1] Meme US lezyon sınıflandırması için derin öğrenme çerçevesi (Han vd., 2017)
- **APA 7 künyesi:** Han, S., Kang, H.-K., Jeong, J.-Y., Park, M.-H., Kim, W., Bang, W.-C., & Seong, Y.-K. (2017). A deep learning framework for supporting the classification of breast lesions in ultrasound images. *Physics in Medicine & Biology, 62*(19), 7714–7728. https://doi.org/10.1088/1361-6560/aa82ec
- **DOI:** 10.1088/1361-6560/aa82ec
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** Özel (Samsung / Kore), 7.408 görüntü, 5.151 hasta, 4.254 benign / 3.154 malign, biyopsi doğrulamalı
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Radyologların seçtiği yarı otomatik segmente lezyon ROI'leri üzerinde GoogLeNet; histogram eşitleme, kırpma ve pay artırma; augmentasyonlu ve augmentasyonsuz eğitim.
- **Sonuçlar:** Özet: her iki varyant için AUC > 0.9; accuracy ≈ 0.90, sensitivity 0.86, specificity 0.96.
- **Değerlendirme protokolü:** özette bölme tanımlanmamış; hasta düzeyi: belirtilmemiş (hasta başına birden çok görüntü → hasta bazında bölünmezse sızıntı olası)
- **Bizim projeyle ilişkisi:** Giriş / İlgili Çalışmalar: erken büyük ölçekli CNN çalışması.
- **Eksikliği / sınırlılığı:** ROI'ler radyolog lokalizasyonu gerektiriyor (yazarlar sınırlılık olarak listeliyor); bölme protokolü görünmüyor.

#### [E2] Transfer öğrenme ve renk dönüşümüyle meme kitlesi sınıflandırması (Byra vd., 2019)
- **APA 7 künyesi:** Byra, M., Galperin, M., Ojeda-Fournier, H., Olson, L., O'Boyle, M., Comstock, C., & Andre, M. (2019). Breast mass classification in sonography with transfer learning using a deep convolutional neural network and color conversion. *Medical Physics, 46*(2), 746–755. https://doi.org/10.1002/mp.13361
- **DOI:** 10.1002/mp.13361
- **Tür:** dergi (tam metin okundu — PMC8544811)
- **Veri seti(leri):** Özel UCSD (882 kitle) + UDIAT Dataset B (163) + OASBUD (100 kitle)
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** ImageNet ön-eğitimli VGG19 ile transfer öğrenme; derin öznitelik + sınıflandırıcı ile ince ayar kıyası; gri US'yi RGB'ye çeviren eğitilebilir 'eşleştirme katmanı'. Görüntüler radyoloğun ROI'si etrafında sabit 30 piksel dış payla kırpılmış; 4 radyologun BI-RADS değerlendirmesiyle kıyas (okuyucu, girdi değil).
- **Sonuçlar:** Ana test (150 vaka, Tablo 1), ince ayar + eşleştirme katmanı: AUC 0.936 ± 0.019, acc 0.887 ± 0.028, sens 0.848 ± 0.039, spec 0.897 ± 0.035; radyolog AUC 0.806–0.882 (Özet). UDIAT (FC öznitelik + ML, Tablo 2): AUC 0.893 / acc 0.840 / sens 0.851 / spec 0.834; OASBUD AUC 0.881. Renk dönüşümü her transfer yönteminde AUC'yi artırdı (Özet).
- **Değerlendirme protokolü:** Ana sette tek 582/150/150 bölme; UDIAT/OASBUD 10-fold vaka tabanlı CV, SVM hiperparametreleri iç 5-fold CV ile; hasta düzeyi: evet (yapı gereği — hasta başına bir kitle)
- **Bizim projeyle ilişkisi:** Yöntem 3.2/3.6 (ImageNet enkoderleri için gri → 3 kanal; ROI + 30 px pay); İlgili Çalışmalar; Deneysel Sonuçlar (UDIAT kıyası).
- **Eksikliği / sınırlılığı:** Küçük test seti (150); radyolog ROI'si gerekli; ana sette tek bölme.

#### [E3] Meme US yorumlamasında yanlış pozitifleri azaltan YZ sistemi (Shen vd., 2021)
- **APA 7 künyesi:** Shen, Y., Shamout, F. E., Oliver, J. R., Witowski, J., Kannan, K., Park, J., Wu, N., Huddleston, C., Wolfson, S., Millet, A., Ehrenpreis, R., Awal, D., Tyma, C., Samreen, N., Gao, Y., Chhor, C., Gandhi, S., Lee, C., Kumari-Subaiya, S., . . . Geras, K. J. (2021). Artificial intelligence system reduces false-positive findings in the interpretation of breast ultrasound exams. *Nature Communications, 12*(1), Article 5645. https://doi.org/10.1038/s41467-021-26023-2
- **DOI:** 10.1038/s41467-021-26023-2
- **Tür:** dergi (tam metin okundu — PMC8463596)
- **Veri seti(leri):** NYU Breast Ultrasound Dataset (288.767 muayene, 5.442.907 B-mod + Doppler görüntü, 143.203 hasta); dış BUSI
- **Görev:** sınıflandırma (meme/muayene düzeyinde malignite)
- **Yöntem (2–3 cümle):** Tüm US görüntüleri üzerinde zayıf denetimli derin ağ, patolojiden türetilmiş etiketlerle meme/muayene düzeyine toplanıyor; 10 radyologla geriye dönük okuyucu çalışması; BUSI'de dış doğrulama.
- **Sonuçlar:** Özet/Sonuçlar: 44.755 muayenede test AUROC 0.976 (%95 GA 0.972–0.980); okuyucu çalışmasında YZ AUROC 0.962 vs radyologlar 0.924 ± 0.02; YZ desteğiyle aynı duyarlılıkta yanlış pozitif oranı %37.3, istenen biyopsiler %27.8 azaldı.
- **Değerlendirme protokolü:** Eğitim/validation/test; iç test 44.755 muayene / 25.003 hasta; hasta düzeyi: **evet, açık** ('Each patient was included in only one of the three sets')
- **Bizim projeyle ilişkisi:** Giriş (klinik motivasyon: US yanlış pozitifleri); İlgili Çalışmalar (ölçek açısından güncel durum); Tartışma (hasta ayrık en iyi uygulama).
- **Eksikliği / sınırlılığı:** Geliştirme tek kurum; tüm görüntü ve muayene düzeyi etiketler → lezyon ROI çalışmalarıyla doğrudan kıyaslanamaz; özel veri.

#### [E4] Üç görüntüleme kipinde derin öznitelik füzyonu (Antropova vd., 2017)
- **APA 7 künyesi:** Antropova, N., Huynh, B. Q., & Giger, M. L. (2017). A deep feature fusion methodology for breast cancer diagnosis demonstrated on three imaging modality datasets. *Medical Physics, 44*(10), 5162–5171. https://doi.org/10.1002/mp.12453
- **DOI:** 10.1002/mp.12453
- **Tür:** dergi (tam metin okundu — PMC5646225)
- **Veri seti(leri):** Özel US (1.125 lezyon/hasta; 967 benign / 158 malign; 2.393 ROI) + DCE-MRI + FFDM
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Ön-eğitimli VGG19'dan düşük–orta düzey öznitelikler havuzlanıp el yapımı radyomik CADx öznitelikleriyle kaynaştırılıyor; SVM (hiperparametreler iç 5-fold ızgara aramasıyla); DeLong testleri + Bonferroni-Holm düzeltmesi.
- **Sonuçlar:** US füzyon AUC 0.90 (se 0.01) (Özet); yalnızca CNN (max-pool) öznitelikleri AUC 0.87 (se 0.01) (Tablo 2); füzyon önceki CADx'ten anlamlı iyi (Özet). Yalnızca el yapımı US AUC'si yalnızca grafikte (Şekil 5/6), sayı yok.
- **Değerlendirme protokolü:** 5-fold CV, hasta bazında değerlendirme; hasta düzeyi: fiilen evet (lezyon başına bir hasta; fold-hasta ilişkisi açıkça yazılmamış)
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar + Deneysel Sonuçlar (el yapımı vs derin vs füzyon: füzyon > derin > el yapımı); Yöntem 3.7 (DeLong kullanımı emsali).
- **Eksikliği / sınırlılığı:** Güçlü sınıf dengesizliği (158 malign); el yapımı AUC yalnızca şekilde; tek kurum.

#### [E5] Birleşik derin ve el yapımı özniteliklerle meme tümörü sınıflandırması (Daoud vd., 2020)
- **APA 7 künyesi:** Daoud, M. I., Abdel-Rahman, S., Bdair, T. M., Al-Najar, M. S., Al-Hawari, F. H., & Alazrai, R. (2020). Breast tumor classification in ultrasound images using combined deep and handcrafted features. *Sensors, 20*(23), Article 6838. https://doi.org/10.3390/s20236838
- **DOI:** 10.3390/s20236838
- **Tür:** dergi (MDPI, açık erişim; tam metin okundu — Tablo 5 görüntü olduğundan çıkarılamadı)
- **Veri seti(leri):** Özel Ürdün Üniversitesi Hastanesi (380 görüntü / 380 hasta; 217 benign / 163 malign, biyopsi) + dış UDIAT Dataset B (163)
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Ön-eğitimli VGG19'un altı düzeyinden derin öznitelikler ('CONV'); iki aşamalı seçim (mRMR sıralaması + geriye eleme) ve RBF-SVM; derin öznitelikler el yapımı doku ve morfolojik özniteliklerle birleştiriliyor; temel model: ince ayarlı VGG19. ROI = tümörü içeren en küçük kutu + her yanda 30 px.
- **Sonuçlar:** Özet: CONV acc %94.2, sens %93.3, spec %94.9; CONV + morfolojik %96.1 / %95.7 / %96.3; ikisi de yalnızca el yapımı öznitelikleri ve ince ayarlı VGG19'u geçiyor (yalnızca sıralama doğrulandı; yöntem başına sayılar Tablo 5'te). Seçim uygulanmazsa CONV performansı 'belirgin biçimde düşüyor'. Dış UDIAT (§3.4): CONV 93.3 / 90.7 / 94.5; CONV + morfolojik 95.1 / 94.4 / 95.4.
- **Değerlendirme protokolü:** 10-fold CV; seçim CV içinde (iç içe olup olmadığı özette belirtilmemiş); hasta düzeyi: fiilen evet (hasta başına bir görüntü)
- **Bizim projeyle ilişkisi:** **Klasik hattımızın en doğrudan analoğu** (derin + el yapımı → seçim → SVM): İlgili Çalışmalar, Yöntem 3.4–3.6, Deneysel Sonuçlar.
- **Eksikliği / sınırlılığı:** Küçük veri seti; metinde AUC yok; manuel ROI gerekli.

#### [E6] CNN topluluğuyla BUS CAD (Moon vd., 2020) — yalnızca özet
- **APA 7 künyesi:** Moon, W. K., Lee, Y.-W., Ke, H.-H., Lee, S. H., Huang, C.-S., & Chang, R.-F. (2020). Computer-aided diagnosis of breast ultrasound images using ensemble learning from convolutional neural networks. *Computer Methods and Programs in Biomedicine, 190*, Article 105361. https://doi.org/10.1016/j.cmpb.2020.105361
- **DOI:** 10.1016/j.cmpb.2020.105361
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** Özel SNUH (1.687 tümör: 953 benign / 734 malign) + BUSI
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Farklı görüntü içerik temsillerini (ör. tümör şekli ve çevre bilgisi) birleştiren kaynaştırılmış görüntülerde eğitilmiş VGGNet, ResNet ve DenseNet topluluğu.
- **Sonuçlar:** Özet — özel: acc %91.10, sens %85.14, spec %95.77, precision %94.03, F1 %89.36, AUC 0.9697; BUSI: acc %94.62, sens %92.31, spec %95.60, precision %90, F1 %91.14, AUC 0.9711. 'Daha fazla görüntü bilgisi tahmin performansını iyileştirir'; 'tümör şekli özniteliği tanısal etkiyi artırabilir'. Not: özet '437 benign, 210 malign ve 133 normal içeren 697 tümör' diyor ama toplam 780 — tutarsızlık özetin kendisinde.
- **Değerlendirme protokolü:** özette belirtilmemiş; hasta düzeyi: belirtilmemiş (BUSI'de hasta kimliği yok)
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (topluluklar, BUSI kıyası) — yüksek BUSI değerleri temkinle sunulmalı.
- **Eksikliği / sınırlılığı:** Yalnızca özet; BUSI kopyaları / hasta kimliği yokluğu (B2, E10).

#### [E7] Derin öğrenmeyle meme US CAD sistemi (Tanaka vd., 2019) — yalnızca özet
- **APA 7 künyesi:** Tanaka, H., Chiu, S.-W., Watanabe, T., Kaoku, S., & Yamaguchi, T. (2019). Computer-aided diagnosis system for breast ultrasound images using deep learning. *Physics in Medicine & Biology, 64*(23), 235013. https://doi.org/10.1088/1361-6560/ab5093
- **DOI:** 10.1088/1361-6560/ab5093
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** Özel çok merkezli (JABTS çalışması), 1.536 kitle (897 malign / 639 benign), patoloji doğrulamalı
- **Görev:** sınıflandırma
- **Yöntem (2–3 cümle):** Dengelenmiş, artırılmış veride ince ayarlı VGG19 ve ResNet152 topluluğu; kitle düzeyi sınıflandırma bir kitlenin tüm görünümlerini topluyor; yorumlanabilirlik için ısı haritaları.
- **Sonuçlar:** Özet — bağımsız test (154 kitle, 77/77): sensitivity %90.9 (%95 GA 84.5–97.3), specificity %87.0 (79.5–94.5), AUC 0.951 (0.916–0.987). Isı haritaları 'meme kitlelerinin kendisinin doğru sınıflandırma için CNN tarafından önemli bölge olarak saptanmadığını' gösterdi.
- **Değerlendirme protokolü:** Kitle düzeyinde bağımsız test seti; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar; Tartışma — CNN'ler kitle dışına odaklanabilir → ROI payı ve Grad-CAM kontrolü (E12) gerekçesi.
- **Eksikliği / sınırlılığı:** Dengeli test seti prevalansı yansıtmıyor; yalnızca özet.

#### [E8] 3B otomatik meme US'de tümör segmentasyonu ve sınıflandırması için çok görevli öğrenme (Zhou vd., 2021) — yalnızca özet
- **APA 7 künyesi:** Zhou, Y., Chen, H., Li, Y., Liu, Q., Xu, X., Wang, S., Yap, P.-T., & Shen, D. (2021). Multi-task learning for segmentation and classification of tumors in 3D automated breast ultrasound images. *Medical Image Analysis, 70*, Article 101918. https://doi.org/10.1016/j.media.2020.101918
- **DOI:** 10.1016/j.media.2020.101918
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** Özel 3B ABUS, 107 hastadan 170 hacim
- **Görev:** ikisi (ortak segmentasyon + sınıflandırma)
- **Yöntem (2–3 cümle):** Enkoder-dekoder segmentasyon alt ağı ile hafif çok ölçekli sınıflandırma alt ağını paylaşan çerçeve; bulanık sınırlar için önceki iterasyonların olasılık haritalarıyla öznitelik haritalarını iyileştiren iteratif eğitim.
- **Sonuçlar:** Özet: çok görevli çerçeve tek görevli karşılıklarına göre segmentasyonu ve sınıflandırmayı 'iyileştiriyor'; **özette sayı yok**.
- **Değerlendirme protokolü:** özette belirtilmemiş; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (çok görevli gerekçe), Tartışma.
- **Eksikliği / sınırlılığı:** 3B ABUS, 2B el probu US değil; küçük kohort; sayı yok.

#### [E9] SHA-MTL — yumuşak ve sert dikkatli çok görevli öğrenme (Zhang vd., 2021) — yalnızca özet
- **APA 7 künyesi:** Zhang, G., Zhao, K., Hong, Y., Qiu, X., Zhang, K., & Wei, B. (2021). SHA-MTL: Soft and hard attention multi-task learning for automated breast cancer ultrasound image segmentation and classification. *International Journal of Computer Assisted Radiology and Surgery, 16*(10), 1719–1725. https://doi.org/10.1007/s11548-021-02445-7
- **DOI:** 10.1007/s11548-021-02445-7
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 'Açık bir BUS görüntü veri seti' (özette adı verilmemiş)
- **Görev:** ikisi (ortak segmentasyon + ikili sınıflandırma)
- **Yöntem (2–3 cümle):** Yoğun CNN enkoder ve yukarı örnekleme dekoderi dikkat kapılı (yumuşak dikkat) birimlerle bağlanıyor, lezyona sert dikkat; sınıflandırma başı enkoderi paylaşıyor.
- **Sonuçlar:** Özet — tek göreve göre: sınıflandırma accuracy +%2.45, F1 +%3.82; segmentasyon sensitivity +%2.27, Dice +%1.19 (yalnızca göreli kazançlar).
- **Değerlendirme protokolü:** 'çapraz doğrulama deneyleri'; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar; U-Net enkoderimizi paylaşan isteğe bağlı çok görevli varyant için destek.
- **Eksikliği / sınırlılığı:** Özette yalnızca göreli kazançlar; veri seti adı yok.

#### [E10] Meme US'de segmentasyon ve sınıflandırma için çok görevli çerçeve; BUSI kopya analizi (Aumente-Maestro vd., 2025) — yalnızca özet
- **APA 7 künyesi:** Aumente-Maestro, C., Díez, J., & Remeseiro, B. (2025). A multi-task framework for breast cancer segmentation and classification in ultrasound imaging. *Computer Methods and Programs in Biomedicine, 260*, Article 108540. https://doi.org/10.1016/j.cmpb.2024.108540
- **DOI:** 10.1016/j.cmpb.2024.108540
- **Tür:** dergi (çevrimiçi Aralık 2024, sayı Mart 2025; **yalnızca özet** — ScienceDirect 403)
- **Veri seti(leri):** BUSI, küratörlü (kopyalar çıkarılmış)
- **Görev:** ikisi (ortak segmentasyon + sınıflandırma, tümörsüz görüntüler dahil)
- **Yöntem (2–3 cümle):** Sınıflandırma ve segmentasyon görevleri arasındaki ilişkiden yararlanan uçtan uca çok görevli ağ; BUSI düzensizliklerinin sistematik analizi ve kopya görüntü tespit algoritması.
- **Sonuçlar:** Özet: tek görevli yaklaşımlara göre segmentasyon ve sınıflandırmada 'yaklaşık %15'e varan iyileşme', güncel yöntemlere göre 'istatistiksel olarak anlamlı' kazanç. Bulunan kopya sayısı ve küratörlü set boyutu bilinmiyor (ikincil '450 tutarlı görüntü' bilgisi kullanılmadı).
- **Değerlendirme protokolü:** ayrıntılar bilinmiyor; hasta düzeyi: BUSI'de hasta kimliği yok; yerine kopya ayıklama
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar (çok görevli); Giriş/Tartışma: BUSI'deki veri kalitesi ve sızıntı sorunları → resmi hasta düzeyi foldlu BUS-BRA tercihi.
- **Eksikliği / sınırlılığı:** Yalnızca özet düzeyinde sayılar; yalnızca BUSI.

#### [E11] EfficientNet (Tan & Le, 2019)
- **APA 7 künyesi:** Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. In K. Chaudhuri & R. Salakhutdinov (Eds.), *Proceedings of the 36th International Conference on Machine Learning* (Vol. 97, pp. 6105–6114). PMLR. https://proceedings.mlr.press/v97/tan19a.html
- **DOI:** yok (PMLR; DOI'siz)
- **Tür:** konferans (PMLR sayfa künyesi doğrulandı; temel yöntem)
- **Veri seti(leri):** n/a
- **Görev:** sınıflandırma (omurga)
- **Yöntem (2–3 cümle):** Model ölçeklemeyi (derinlik/genişlik/çözünürlük) yeniden düşünen CNN ailesi (yalnızca künye doğrulandı; içerik notlarda özetlenmemiş).
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.6 — uçtan uca CNN sınıflandırıcı omurgası (kullanılırsa). DOI'si yok, künye PMLR URL'si içeriyor → hocanın URL kuralı nedeniyle kaynakçada URL'siz yazılmalı ya da ResNet (D7) tercih edilmeli.
- **Eksikliği / sınırlılığı:** DOI yok; içerik notlarda özetlenmemiş.

#### [E12] Grad-CAM (Selvaraju vd., 2017)
- **APA 7 künyesi:** Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. In *2017 IEEE International Conference on Computer Vision (ICCV)* (pp. 618–626). IEEE. https://doi.org/10.1109/ICCV.2017.74
- **DOI:** 10.1109/ICCV.2017.74
- **Tür:** konferans (temel yöntem; Crossref)
- **Veri seti(leri):** n/a
- **Görev:** açıklanabilirlik
- **Yöntem (2–3 cümle):** Gradyan tabanlı lokalizasyonla CNN kararlarının görsel açıklaması.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem / Deneysel Sonuçlar — Grad-CAM görselleri; E7'nin 'CNN kitle dışına bakıyor' bulgusu ve kaliper kestirmesi kontrolü (H1, H5).
- **Eksikliği / sınırlılığı:** Yalnızca uzamsal bölge gösterir, öznitelik katkısını nicelemez (F2).

#### [E13] ImageNet (Deng vd., 2009)
- **APA 7 künyesi:** Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K., & Fei-Fei, L. (2009). ImageNet: A large-scale hierarchical image database. In *2009 IEEE Conference on Computer Vision and Pattern Recognition* (pp. 248–255). IEEE. https://doi.org/10.1109/CVPR.2009.5206848
- **DOI:** 10.1109/CVPR.2009.5206848
- **Tür:** konferans (temel kaynak; Crossref yazarları 'Kai Li' ve 'Li Fei-Fei' olarak listeliyor)
- **Veri seti(leri):** n/a
- **Görev:** ön-eğitim veri seti
- **Yöntem (2–3 cümle):** Büyük ölçekli hiyerarşik görüntü veri tabanı.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.3 / 3.6 — transfer öğrenme için ön-eğitim kaynağı.
- **Eksikliği / sınırlılığı:** Doğal görüntü; tıbbi değil.

#### [E14] DeLong testi (DeLong vd., 1988)
- **APA 7 künyesi:** DeLong, E. R., DeLong, D. M., & Clarke-Pearson, D. L. (1988). Comparing the areas under two or more correlated receiver operating characteristic curves: A nonparametric approach. *Biometrics, 44*(3), 837–845. https://doi.org/10.2307/2531595
- **DOI:** 10.2307/2531595
- **Tür:** dergi (Crossref; son sayfa 845 Crossref kaydında yok — doğrulanmadı, JSTOR'dan kontrol edilmeli)
- **Veri seti(leri):** n/a
- **Görev:** istatistik
- **Yöntem (2–3 cümle):** İlişkili ROC eğrilerinin AUC'lerini karşılaştıran parametrik olmayan yaklaşım.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.7 — aynı test vakalarında klasik hat ve CNN AUC'lerinin karşılaştırılması (E4 aynı şekilde kullandı).
- **Eksikliği / sınırlılığı:** Son sayfa doğrulanmadı.

#### [E15] Youden indeksi (Youden, 1950)
- **APA 7 künyesi:** Youden, W. J. (1950). Index for rating diagnostic tests. *Cancer, 3*(1), 32–35. https://doi.org/10.1002/1097-0142(1950)3:1<32::AID-CNCR2820030106>3.0.CO;2-3
- **DOI:** 10.1002/1097-0142(1950)3:1<32::AID-CNCR2820030106>3.0.CO;2-3
- **Tür:** dergi (Crossref)
- **Veri seti(leri):** n/a
- **Görev:** istatistik
- **Yöntem (2–3 cümle):** J = sensitivity + specificity − 1.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.7 — eşiğin yalnızca validation foldlarında J ile seçilmesi.
- **Eksikliği / sınırlılığı:** —

#### [E16] McNemar testi (McNemar, 1947)
- **APA 7 künyesi:** McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika, 12*(2), 153–157. https://doi.org/10.1007/BF02295996
- **DOI:** 10.1007/BF02295996
- **Tür:** dergi (Crossref)
- **Veri seti(leri):** n/a
- **Görev:** istatistik
- **Yöntem (2–3 cümle):** İlişkili oranlar arasındaki farkın örnekleme hatası.
- **Sonuçlar:** n/a (temel yöntem atfı)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem 3.7 — seçilen eşikte iki sınıflandırıcının aynı vakalardaki hatalarının eşleştirilmiş karşılaştırması.
- **Eksikliği / sınırlılığı:** —

#### [E17] OASBUD ve UDIAT üzerinde ortak segmentasyon-sınıflandırma — *Manus taramasından*
- **APA 7 künyesi:** Lu, Y., Sun, F., Wang, J., & Yu, K. (2025). Automatic joint segmentation and classification of breast ultrasound images via multi-task learning with object contextual attention. *Frontiers in Oncology, 15*, Article 1567577.
- **DOI:** 10.3389/fonc.2025.1567577
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** OASBUD ve UDIAT.
- **Görev:** Çok görevli segmentasyon ve benign/malign (OASBUD’da normal de dahil) sınıflandırma.
- **Yöntem (2–3 cümle):** Res-UNet, segmentasyon için object contextual attention, sınıflandırma için MLP; ortak kayıp.
- **Sonuçlar:** Tablo 2 OASBUD segmentasyon Dice %83,75/IoU %72,03; Tablo 4 UDIAT Dice %84,85/IoU %73,68. Tablolarda sınıflandırma F1 skorları da veriliyor.
- **Değerlendirme protokolü:** Makale 5-fold CV bildiriyor; aynı zamanda “blind testing dataset” kullanımından söz ediyor. İki anlatımın ilişkisi açık değil.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** Segmentasyon ve sınıflandırmanın ortak öğrenilmesi yöntem hattımıza doğrudan benzer.
- **Eksikliği / sınırlılığı:** Veri bölmesi ve test tanımı tam şeffaf değil; veri kümeleri BUS-BRA değil.

#### [E18] RKO-UNet segmentasyonu ve özel CNN sınıflandırması — *Manus taramasından*
- **APA 7 künyesi:** Hossain, S., Azam, S., Montaha, S., Karim, A., Chowa, S. S., Mondol, C., Hasan, M. Z., & Jonkman, M. (2023). Automated breast tumor ultrasound image segmentation with hybrid UNet and classification using fine-tuned CNN model. *Heliyon, 9*(11), e21369.
- **DOI:** 10.1016/j.heliyon.2023.e21369
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** BUSI’den normal sınıfı çıkarılmış benign/malign görüntüler; makalede sayımlar kendi içinde tutarsız.
- **Görev:** Tümör ROI segmentasyonu ve benign/malign sınıflandırma.
- **Yöntem (2–3 cümle):** RKO-UNet, uzamsal/kanal dikkat bileşenleri; ROI sınıflandırmada özel RKONet-13. VGG/ResNet/AlexNet/Inception modelleri karşılaştırıcı.
- **Sonuçlar:** Tablo 9: test Dice 0,9056, Jaccard 0,9133; Tablo 11/Abstract: RKONet-13 doğruluk %98,41. Bölüm 4.5’te sınıflandırma doğruluğu için %98,98 de yazılmış.
- **Değerlendirme protokolü:** %70/%20/%10 train/test/validation; ayrıca RKONet-13 için 5-fold CV raporlanmış.
- **Hasta düzeyi:** Hayır/raporlanmamış; görüntü düzeyinde bölme.
- **Bizim projeyle ilişkisi:** Segmentasyon ve sınıflandırma adımlarını aynı iş akışında gerekçelendirir.
- **Eksikliği / sınırlılığı:** BUSI sınıf sayıları ve bildirilen doğruluklar arasında makale içi uyuşmazlıklar; küçük veri ve hastane ortamında gerçek zamanlı test yok.

### F. Derleme (review/survey) makaleleri

#### [F1] Meme kanserinde farklı US yöntemlerinde derin öğrenme: eğilimler ve zorluklar (Afrin vd., 2023)
- **APA 7 künyesi:** Afrin, H., Larson, N. B., Fatemi, M., & Alizad, A. (2023). Deep learning in different ultrasound methods for breast cancer, from diagnosis to prognosis: Current trends, challenges, and an analysis. *Cancers, 15*(12), 3139. https://doi.org/10.3390/cancers15123139
- **DOI:** 10.3390/cancers15123139
- **Tür:** dergi (anlatı derlemesi; tam metin okundu — PMC10296633)
- **Veri seti(leri):** 2017–Şubat 2023 arası ~130 makale tarandı, 59 birincil çalışma dahil
- **Görev:** derleme (B-mod, elastografi vb.)
- **Yöntem (2–3 cümle):** Her çalışma için modeller, hiperparametreler, belirtilen sınırlılıklar ve metrikleri (BUSI ve UDIAT'ta Dice dahil) tablolayan derleme.
- **Sonuçlar:** Tartışma: 'en yaygın sınırlılık küçük veri seti'; tek merkezli örneklem genellenebilirliği azaltıyor; 'çalışmaların çoğu geriye dönük'; sınıf dengesizliği; birden fazla radyologun katılımından kaynaklanan sonuç farklılığı. Özet: US 'meme kitlelerinde en yüksek duyarlılığa sahip, ancak yüksek operatör bağımlılığı nedeniyle artmış yanlış negatiflik gösteriyor'.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş ve İlgili Çalışmalar (açık sorunlar; operatör bağımlılığı).
- **Eksikliği / sınırlılığı:** Sistematik değil anlatı derlemesi; özetteki 'ikinci önde gelen ölüm nedeni' ifadesi GLOBOCAN'a dayandırılmamış (GLOBOCAN için G1 kullanılmalı).

#### [F2] Meme lezyonu sınıflandırması için US tabanlı yapay zekâ (Ma vd., 2026)
- **APA 7 künyesi:** Ma, T., Wang, Z., Dong, J., Cheng, Y., Zhao, H., & Cui, X. (2026). Ultrasound-based artificial intelligence for breast lesion classification. *Frontiers in Oncology, 16*, Article 1759194. https://doi.org/10.3389/fonc.2026.1759194
- **DOI:** 10.3389/fonc.2026.1759194
- **Tür:** dergi (anlatı derlemesi; tam metin okundu — PMC12979176)
- **Veri seti(leri):** n/a
- **Görev:** derleme (radyomik, CNN, üretken YZ, XAI, ticari CAD)
- **Yöntem (2–3 cümle):** Meme US sınıflandırmasında YZ'yi klinik çeviri odağıyla derliyor.
- **Sonuçlar:** Özet: 'küçük örneklem, geriye dönük tek merkezli tasarım ve yetersiz dış doğrulama gibi yaygın yöntemsel sınırlılıklar … gerçek dünya YZ performansının olduğundan yüksek kestirilmesine yol açıyor'. Gövde: bir kurumda eğitilen modeller cihaz üreticisi, görüntüleme protokolü, operatör tekniği ve hasta özellikleri farklarıyla başka kurumda belirgin düşüş gösteriyor; manuel ROI seçimi operatöre bağlı değişkenlik getiriyor; kitle olmayan lezyonlar malignitelerin %15–20'si ama çoğu kez göz ardı ediliyor; Grad-CAM 'yalnızca uzamsal bölgeyi bulur, öznitelik katkısını nicelemez'. Özet: US etkinliği 'operatör bağımlılığı ve yorum değişkenliğiyle sınırlanabilir'.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş (açık sorunlar, operatör bağımlılığı); Tartışma (genelleme, XAI, tek veri setli çalışmamızın sınırlılıkları).
- **Eksikliği / sınırlılığı:** Anlatı derlemesi; çok yeni (Crossref atıf 6).

#### [F3] Meme US görüntülerinin segmentasyonu ve sınıflandırması yöntemleri: derleme (Ilesanmi vd., 2021) — yalnızca özet
- **APA 7 künyesi:** Ilesanmi, A. E., Chaumrattanakul, U., & Makhanov, S. S. (2021). Methods for the segmentation and classification of breast ultrasound images: A review. *Journal of Ultrasound, 24*(4), 367–382. https://doi.org/10.1007/s40477-020-00557-5
- **DOI:** 10.1007/s40477-020-00557-5
- **Tür:** dergi (derleme; **yalnızca özet**)
- **Veri seti(leri):** n/a
- **Görev:** derleme (klasik + derin segmentasyon ve sınıflandırma)
- **Yöntem (2–3 cümle):** Klasik ve anlamsal (derin) BUS segmentasyon yöntemlerini, sınıflandırma yöntemlerini ve 'BUS görüntülerini değerlendirmede kullanılan popüler veri setlerini' inceliyor.
- **Sonuçlar:** Özette nicel bulgu yok.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** İlgili Çalışmalar — klasik ve derin yaklaşımları kapsayan yöntem taksonomisi (klasik vs CNN kıyasımızla örtüşür). Belirli bir iddia için atıftan önce tam metin okunmalı.
- **Eksikliği / sınırlılığı:** Yalnızca özet; listelediği belirli boşluklar bilinmiyor.

#### [F4] Meme ultrasonunda yapay zekâ mini-derlemesi — *Manus taramasından*
- **APA 7 künyesi:** Wu, G.-G., Zhou, L.-Q., Xu, J.-W., Wang, J.-Y., Wei, Q., Deng, Y.-B., Cui, X.-W., & Dietrich, C. F. (2019). Artificial intelligence in breast ultrasound. *World Journal of Radiology, 11*(2), 19–26.
- **DOI:** 10.4329/wjr.v11.i2.19
- **Tür:** Hakemli mini-derleme.
- **Veri seti(leri):** Özgün veri kümesi yok.
- **Görev:** BUS’ta klasik CAD, derin öğrenme/transfer öğrenmesi ve cihaz içi AI’yı derleme.
- **Yöntem (2–3 cümle):** Anlatısal mini-review; tekil algoritma eğitimi veya özgün test yok.
- **Sonuçlar:** Metinde başka çalışmalardan aktarılan AUC/doğruluklar var; bunlar derlemenin kendi sonucu değildir.
- **Değerlendirme protokolü:** Sistematik arama protokolü raporlanmamış.
- **Hasta düzeyi:** Uygulanamaz.
- **Bizim projeyle ilişkisi:** Klinik ve teknolojik arka plan; sayısal kıyas için atıf yaptığı özgün makaleler tercih edilmeli.
- **Eksikliği / sınırlılığı:** Çalışma seçimi ve veri bölme protokolleri sistematik biçimde çıkarılmamış.

#### [F5] Derin öğrenmenin klinik tanı performansı sistematik incelemesi — *Manus taramasından*
- **APA 7 künyesi:** Dan, Q., Xu, Z., Burrows, H., Bissram, J., Stringer, J. S. A., & Li, Y. (2024). Diagnostic performance of deep learning in ultrasound diagnosis of breast cancer: A systematic review. *npj Precision Oncology, 8*, Article 21.
- **DOI:** 10.1038/s41698-024-00514-z
- **Tür:** Hakemli sistematik derleme.
- **Veri seti(leri):** 16 çalışma, toplam 9.238 kadın; farklı birincil veri kümeleri.
- **Görev:** Derin öğrenme ile insan okuyucu tanısal performansını ve AI-destekli kullanımı değerlendirme.
- **Yöntem (2–3 cümle):** PRISMA-DTA, PROSPERO kaydı, QUADAS-2/QUADAS-C kalite değerlendirmesi; PubMed, Embase, Scopus ve Cochrane taraması.
- **Sonuçlar:** Abstract: tek başına DL kullanan 14 çalışmanın beşinde duyarlılık daha düşük, dört çalışmada daha yüksek özgüllükte insan okuyuculardan üstün; AI’nın okuyucuyu desteklemesi için genel performans artışı kanıtı bulunmamış. Prospektif iş akışı karşılaştırması yok.
- **Değerlendirme protokolü:** Dış doğrulanmış test kümesi dahil edilme ölçütü; arama 18 Ocak 2023’e kadar.
- **Hasta düzeyi:** Çalışmalar arasında standart biçimde belirtilmemiş.
- **Bizim projeyle ilişkisi:** Klinik aktarım ve dış doğrulama gereksinimini Giriş/tartışma bölümünde temellendirir.
- **Eksikliği / sınırlılığı:** İngilizce dışı yayınlar dışlanmış; tanısal ölçütler ve yöntemler heterojen.

### G. Klinik arka plan

#### [G1] GLOBOCAN 2022 küresel kanser istatistikleri (Bray vd., 2024) — yalnızca özet
- **APA 7 künyesi:** Bray, F., Laversanne, M., Sung, H., Ferlay, J., Siegel, R. L., Soerjomataram, I., & Jemal, A. (2024). Global cancer statistics 2022: GLOBOCAN estimates of incidence and mortality worldwide for 36 cancers in 185 countries. *CA: A Cancer Journal for Clinicians, 74*(3), 229–263. https://doi.org/10.3322/caac.21834
- **DOI:** 10.3322/caac.21834
- **Tür:** dergi (**yalnızca özet**; Wiley tam metni 403)
- **Veri seti(leri):** 185 ülke, 36 kanser (IARC 2022 kestirimleri)
- **Görev:** epidemiyoloji
- **Yöntem (2–3 cümle):** IARC'ın 2022 insidans ve mortalite kestirimleri.
- **Sonuçlar:** Özet: 'yaklaşık 20 milyon yeni kanser vakası … 9,7 milyon ölüm'; insidansta akciğer %12.4, 'ardından kadın meme kanseri (%11.6)'; mortalitede akciğer %18.7, kolorektal %9.3, karaciğer %7.8, 'kadın meme (%6.9)'; 'meme kanseri kadınlarda en sık kanser (hem vaka hem ölüm)'.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş'in ilk cümlesi (yüzdeler için).
- **Eksikliği / sınırlılığı:** Tablo 1'deki mutlak meme sayıları (ör. 2.308.897 vaka, 665.684 ölüm) doğrulanmadı — ikincil kaynaklar çelişiyor; mutlak sayılar için G2 kullanılmalı.

#### [G2] 185 ülkede meme kanseri insidans ve mortalite örüntüleri (Kim vd., 2025) — yalnızca özet
- **APA 7 künyesi:** Kim, J., Harper, A., McCormack, V., Sung, H., Houssami, N., Morgan, E., Mutebi, M., Garvey, G., Soerjomataram, I., & Fidler-Benaoudia, M. M. (2025). Global patterns and trends in breast cancer incidence and mortality across 185 countries. *Nature Medicine, 31*(4), 1154–1162. https://doi.org/10.1038/s41591-025-03502-3
- **DOI:** 10.1038/s41591-025-03502-3
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** GLOBOCAN 2022, CI5plus, WHO mortalite veri tabanı
- **Görev:** epidemiyoloji
- **Yöntem (2–3 cümle):** Güncel ve 2050 yükü ile 10 yıllık eğilimlerin analizi.
- **Sonuçlar:** Özet: 'Küresel olarak 2022'de kadın meme kanserinden 2,3 milyon yeni vaka ve 670.000 ölüm'; '2050'ye kadar yeni vakalar %38, ölümler %68 artacak'.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş (hakemli kaynaklı mutlak sayılar).
- **Eksikliği / sınırlılığı:** Yalnızca özet.

#### [G3] ACRIN 6666 — yüksek riskli kadınlarda mamografiye ek US taraması (Berg vd., 2008) — yalnızca özet
- **APA 7 künyesi:** Berg, W. A., Blume, J. D., Cormack, J. B., Mendelson, E. B., Lehrer, D., Böhm-Vélez, M., Pisano, E. D., Jong, R. A., Evans, W. P., Morton, M. J., Mahoney, M. C., Larsen, L. H., Barr, R. G., Farria, D. M., Marques, H. S., Boparai, K., & ACRIN 6666 Investigators. (2008). Combined screening with ultrasound and mammography vs mammography alone in women at elevated risk of breast cancer. *JAMA, 299*(18), 2151–2163. https://doi.org/10.1001/jama.299.18.2151
- **DOI:** 10.1001/jama.299.18.2151
- **Tür:** dergi (çok merkezli çalışma; **yalnızca özet**; Crossref yalnızca ilk sayfa 2151 ve yalnızca Berg'i listeliyor — yazarlar PubMed/Europe PMC'den; **son sayfa 2163 doğrulanmadı**)
- **Veri seti(leri):** 21 merkezde yoğun meme dokulu yüksek riskli 2.809 kadın (referans standart 2.637'de)
- **Görev:** tarama (klinik)
- **Yöntem (2–3 cümle):** Mamografi ve hekim tarafından yapılan US rastgele sırayla, maskeli okuyucularla; referans standart patoloji + 12 ay takip.
- **Sonuçlar:** Özet: tanısal verim 1000'de 7.6'dan (mamografi) 11.8'e (birlikte); ek verim 1000'de 4.2 (%95 GA 1.1–7.2); AUC 0.78 → 0.91; yalnızca US ile bulunan 12 kanserin 11'i (%92) invaziv, medyan 10 mm; biyopsi önerisinin PPV'si mamografi %22.6, **US %8.9 (21/235)**, birlikte %11.2; US 'yanlış pozitif sayısını da belirgin biçimde artıracak'.
- **Değerlendirme protokolü:** uygulanamaz (klinik çalışma); hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş — yoğun memede US'nin rolü; yanlış pozitifler ve benign biyopsiler CAD motivasyonu.
- **Eksikliği / sınırlılığı:** Yalnızca özet; son sayfa doğrulanmadı ('2151–' yazılmalı ya da kontrol edilmeli).

#### [G4] J-START — mamografi ve ek US'nin duyarlılık ve özgüllüğü (Ohuchi vd., 2016) — yalnızca özet
- **APA 7 künyesi:** Ohuchi, N., Suzuki, A., Sobue, T., Kawai, M., Yamamoto, S., Zheng, Y.-F., Shiono, Y. N., Saito, H., Kuriyama, S., Tohno, E., Endo, T., Fukao, A., Tsuji, I., Yamaguchi, T., Ohashi, Y., Fukuda, M., Ishida, T., & J-START investigator groups. (2016). Sensitivity and specificity of mammography and adjunctive ultrasonography to screen for breast cancer in the Japan Strategic Anti-cancer Randomized Trial (J-START): A randomised controlled trial. *The Lancet, 387*(10016), 341–348. https://doi.org/10.1016/S0140-6736(15)00774-6
- **DOI:** 10.1016/S0140-6736(15)00774-6
- **Tür:** dergi (randomize kontrollü çalışma; **yalnızca özet**; yazarlar PubMed/Europe PMC'den)
- **Veri seti(leri):** 40–49 yaş 72.998 kadın (mamografi + US n = 36.859; yalnız mamografi n = 36.139)
- **Görev:** tarama (klinik)
- **Yöntem (2–3 cümle):** Mamografi + US ile yalnız mamografinin randomize karşılaştırması.
- **Sonuçlar:** Özet: sensitivity %91.1 (%95 GA 87.2–95.0) vs %77.0 (70.3–83.7), p = 0.0004; specificity %87.7 (87.3–88.0) vs %91.4 (91.1–91.7) (p değeri okunan kayıtta kesik); 'ek ultrasonografi erken kanserlerin duyarlılığını ve saptanma oranını artırır'.
- **Değerlendirme protokolü:** uygulanamaz (RKÇ); hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş — US'nin duyarlılık kazancı ve özgüllük bedeli.
- **Eksikliği / sınırlılığı:** Yalnızca özet.

#### [G5] US ve mamografi için BI-RADS sözlüğü: gözlemciler arası değişkenlik ve PPV (Lazarus vd., 2006) — yalnızca özet
- **APA 7 künyesi:** Lazarus, E., Mainiero, M. B., Schepps, B., Koelliker, S. L., & Livingston, L. S. (2006). BI-RADS lexicon for US and mammography: Interobserver variability and positive predictive value. *Radiology, 239*(2), 385–391. https://doi.org/10.1148/radiol.2392042127
- **DOI:** 10.1148/radiol.2392042127
- **Tür:** dergi (**yalnızca özet**)
- **Veri seti(leri):** 91 kadında 94 biyopsi yapılmış lezyon (30 malign; %68 benign), BI-RADS 4. baskı
- **Görev:** okuyucu değişkenliği (klinik)
- **Yöntem (2–3 cümle):** 5 radyolog lezyonları geriye dönük değerlendirdi.
- **Sonuçlar:** Özet: US tanımlayıcı κ — yönelim 0.61, şekil 0.66, sınır 0.69, kenar (margin) 0.40, **posterior akustik öznitelikler 0.40**, eko paterni 0.29; **son değerlendirme kategorisi κ = 0.28 ('fair' — düşük uyum)**; PPV 4a %6, 4b %15, 4c %53, 5 %91.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş (okuyucu değişkenliği CAD'i motive eder); Yöntem (BI-RADS'ın neden girdi olmadığı — öznel ve etikete yakın); posterior öznitelikler üzerindeki orta uyum, dikey flip yasağıyla ilgili tartışmada.
- **Eksikliği / sınırlılığı:** Eski 4. baskı; küçük örneklem; mamografi lezyonlarını da içeriyor — son kategori κ'sı US ve mamografi birleşik (özet okumasına göre).

#### [G6] Yoğun memede ek tarama ultrasonunun klinik rolü — *Manus taramasından*
- **APA 7 künyesi:** Youk, J. H., & Kim, E.-K. (2010). Supplementary screening sonography in mammographically dense breast: Pros and cons. *Korean Journal of Radiology, 11*(6), 589–593.
- **DOI:** 10.3348/kjr.2010.11.6.589
- **Tür:** Hakemli klinik derleme.
- **Veri seti(leri):** Özgün veri kümesi yok; önceki tarama çalışmalarını derliyor.
- **Görev:** Yoğun memede mamografiye ek sonografi; CAD değil.
- **Yöntem (2–3 cümle):** Ek kanser saptama, yanlış pozitifler, biyopsi yükü ve operatör bağımlılığı önceki klinik çalışmalarla tartışılmış.
- **Sonuçlar:** Derlemede önceki çalışmalardan ek kanser saptama oranı %0,3–0,5; sonografi bulgusuyla biyopsi için PPV %8–18 (ortalama %9) aktarılıyor; bunlar derleme yazarlarının yeni kohort sonucu değil.
- **Değerlendirme protokolü:** Anlatısal derleme; kendi test protokolü yok.
- **Hasta düzeyi:** Uygulanamaz.
- **Bizim projeyle ilişkisi:** Giriş’te ultrasonun klinik rolü ve yanlış pozitif/işlem yükü bağlamı.
- **Eksikliği / sınırlılığı:** Bulgular farklı önceki kohortlardan; sonuçları doğrudan CAD performansı olarak yorumlanmamalı.

### H. Metodoloji (sızıntı / kestirme öğrenme)

#### [H1] Derin sinir ağlarında kestirme öğrenme (Geirhos vd., 2020) — yalnızca özet
- **APA 7 künyesi:** Geirhos, R., Jacobsen, J.-H., Michaelis, C., Zemel, R., Brendel, W., Bethge, M., & Wichmann, F. A. (2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence, 2*(11), 665–673. https://doi.org/10.1038/s42256-020-00257-z
- **DOI:** 10.1038/s42256-020-00257-z
- **Tür:** dergi (Perspective; **yalnızca özet**, Semantic Scholar; arXiv:2004.07780 olarak da mevcut)
- **Veri seti(leri):** n/a
- **Görev:** metodoloji (kavramsal)
- **Yöntem (2–3 cümle):** Kestirmeleri 'standart kıyaslarda iyi performans gösteren ama gerçek dünya gibi daha zorlu test koşullarına aktarılamayan karar kuralları' olarak tanımlıyor; birçok derin öğrenme başarısızlığını kestirme öğrenmenin belirtisi olarak çerçeveliyor; dağılım dışı test önerileri.
- **Sonuçlar:** n/a (kavramsal)
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Giriş veya Yöntem (kaliper/metin kontrolünün gerekçesi); Tartışma (Grad-CAM kontrolleri).
- **Eksikliği / sınırlılığı:** Kavramsal; tıbbi görüntülemeye özgü değil.

#### [H2] Tıbbi görüntülemede makine öğrenmesi: yöntemsel hatalar ve öneriler (Varoquaux & Cheplygina, 2022)
- **APA 7 künyesi:** Varoquaux, G., & Cheplygina, V. (2022). Machine learning for medical imaging: Methodological failures and recommendations for the future. *npj Digital Medicine, 5*(1), Article 48. https://doi.org/10.1038/s41746-022-00592-y
- **DOI:** 10.1038/s41746-022-00592-y
- **Tür:** dergi (Perspective/derleme; tam metin okundu — PMC9005663)
- **Veri seti(leri):** 8 Kaggle tıbbi görüntüleme yarışması (analiz)
- **Görev:** metodoloji
- **Yöntem (2–3 cümle):** Yayın yaşam döngüsü boyunca hataları derliyor: veri seti yanlılığı, değerlendirme gürültüsü, sızıntı, teşvikler.
- **Sonuçlar:** 8 Kaggle yarışmasının yalnızca 2'sinde kazananın farkı değerlendirme gürültüsünden büyük. 'Bu prosedürün yanlış uygulanması kolayca bilgi sızdırır, aşırı iyimser sonuçlara yol açar'; örnekler: 'çapraz doğrulamadan önce tüm veri setinde öznitelik seçimi' ve 'bir bireyin tekrarlı ölçümlerinin eğitim ve teste bölünmesi — algoritma hastalık belirteçleri yerine hastayı tanımayı öğrenir'; 'gözlemci tarafından aşırı uyum'; sahte korelasyonlar: pnömotoraks grafilerinde 'göğüs tüpü', 'dermatologların lezyon yanına koyduğu işaretler'.
- **Değerlendirme protokolü:** uygulanamaz (kanıt derlemesi); hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem: hasta düzeyi bölme, CV pipeline'ı içinde öznitelik seçimi, mean ± std raporlama gerekçesi (kural 1–3, 5); Tartışma: diğer makalelerle kıyas.
- **Eksikliği / sınırlılığı:** Görüntülemeye genel; meme US'ye özgü ölçüm yok.

#### [H3] 2B CNN ile beyin MR sınıflandırmasında veri sızıntısının etkisi (Yagis vd., 2021)
- **APA 7 künyesi:** Yagis, E., Atnafu, S. W., García Seco de Herrera, A., Marzi, C., Scheda, R., Giannelli, M., Tessa, C., Citi, L., & Diciotti, S. (2021). Effect of data leakage in brain MRI classification using 2D convolutional neural networks. *Scientific Reports, 11*(1), Article 22544. https://doi.org/10.1038/s41598-021-01681-w
- **DOI:** 10.1038/s41598-021-01681-w
- **Tür:** dergi (tam metin okundu — PMC8604922)
- **Veri seti(leri):** OASIS, ADNI, PPMI ve yerel de-novo Parkinson veri seti (Versilia)
- **Görev:** sınıflandırma (Alzheimer/Parkinson vs sağlıklı)
- **Yöntem (2–3 cümle):** Aynı 2B CNN'ler (iki VGG varyantı ve ResNet-18) denek düzeyinde ve kesit düzeyinde CV altında karşılaştırılıyor.
- **Sonuçlar:** Özet: kesit düzeyi CV ortalama kesit doğruluğunu hatalı biçimde OASIS'te %30, ADNI'de %29, PPMI'de %48, Versilia'da %55 artırdı; rastgele etiketlerle kesit düzeyinde ~%96 (hatalı) vs denek düzeyinde %50 doğruluk. Tartışma: küçük veri setlerinde %40–55 şişme, 'bazı durumlarda şans düzeyinin hemen üstünden ~%99'a'.
- **Değerlendirme protokolü:** denek düzeyi ve kesit düzeyi CV açıkça karşılaştırılmış; hasta düzeyi: her ikisi (karşılaştırılmış)
- **Bizim projeyle ilişkisi:** Yöntem 3.7 (hasta düzeyi foldlar). 2B meme US'de hasta başına birden çok görüntü, denek başına kesitlerin rolünü oynar — doğrudan gösterim değil, analoji.
- **Eksikliği / sınırlılığı:** MR kesitleri tek lezyonun ayrı US görüntülerinden daha ilişkili → etki büyüklüğü aktarılamayabilir.

#### [H4] Sızıntı ve makine öğrenmesi tabanlı bilimde tekrarlanabilirlik krizi (Kapoor & Narayanan, 2023)
- **APA 7 künyesi:** Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns, 4*(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
- **DOI:** 10.1016/j.patter.2023.100804
- **Tür:** dergi (tam metin okundu — PMC10499856)
- **Veri seti(leri):** 17 alanda 294 makale (tarama)
- **Görev:** metodoloji
- **Yöntem (2–3 cümle):** Alanlar arası sızıntı taraması; sekiz tipli sızıntı taksonomisi; çare olarak 'model bilgi kartları'; iç savaş tahmini vaka çalışması.
- **Sonuçlar:** Özet: 'sızıntının bulunduğu 17 alan, toplam 294 makaleyi etkiliyor'. İlgili taksonomi maddeleri: [L1.2] eğitim ve test üzerinde birlikte ön-işlem (ör. oversampling); [L1.3] eğitim ve test üzerinde birlikte öznitelik seçimi; [L1.4] veri setlerinde kopyalar; [L2] meşru olmayan öznitelikler (sonucun vekilleri — BI-RADS kuralımız); [L3.2] eğitim ve test örnekleri arasında bağımsızlık yokluğu — 'uç (ama ne yazık ki yaygın) durumda eğitim ve test örnekleri aynı kişilerden gelir'.
- **Değerlendirme protokolü:** uygulanamaz; hasta düzeyi: n/a
- **Bizim projeyle ilişkisi:** Yöntem — CLAUDE.md kural 1–4'ü doğrudan destekler: hasta düzeyi bölme, seçim/scaler/SMOTE'un fold içinde fit edilmesi, BI-RADS'ın girdi olmaması, test izolasyonu.
- **Eksikliği / sınırlılığı:** Görüntülemeye özgü değil; vaka çalışması tıbbi değil.

#### [H5] Radyografik COVID-19 tespitinde YZ sinyal yerine kestirmeyi seçiyor (DeGrave vd., 2021) — yalnızca özet
- **APA 7 künyesi:** DeGrave, A. J., Janizek, J. D., & Lee, S.-I. (2021). AI for radiographic COVID-19 detection selects shortcuts over signal. *Nature Machine Intelligence, 3*(7), 610–619. https://doi.org/10.1038/s42256-021-00338-7
- **DOI:** 10.1038/s42256-021-00338-7
- **Tür:** dergi (**yalnızca özet**, Semantic Scholar)
- **Veri seti(leri):** COVID-19 göğüs grafisi veri setleri
- **Görev:** sınıflandırma (kestirme analizi)
- **Yöntem (2–3 cümle):** COVID-19 göğüs grafisi modellerine XAI uygulanıyor; kaynak içi ve yeni hastane testleri.
- **Sonuçlar:** Özet: modeller 'tıbbi patoloji yerine karıştırıcı faktörlere dayanıyor … doğru görünüyor ama yeni hastanelerde test edildiğinde başarısız oluyor'; 'bir modelin dış veride değerlendirilmesi, YZ sistemlerinin tıbben ilgili patolojiye dayandığını garanti etmek için yetersiz'.
- **Değerlendirme protokolü:** kaynak içi vs dış hastane testi; hasta düzeyi: belirtilmemiş
- **Bizim projeyle ilişkisi:** Tartışma — Grad-CAM ile kestirme kontrolü; kaliper ve metin potansiyel karıştırıcılar.
- **Eksikliği / sınırlılığı:** Göğüs grafisi, US değil.

## 3. BUS-BRA kıyas tablosu

**Kıyaslanabilirlik** sütunu bizim protokolümüze (resmi hasta düzeyi 5-fold, mean ± std) göre değerlendirildi:

- **Evet:** resmi hasta düzeyi foldlar, mean ± SD raporlanmış.
- **Kısmen:** hasta düzeyinde bölme var ama tek bölme ya da testte uzman anotasyonu kullanılmış.
- **Hayır:** görüntü düzeyi, belirtilmemiş ya da tanımsız bölme; havuzlanmış veri setleri; dış test; preprint.

"–" raporlanmamış ya da çıkarılamamış demektir. Değerler kaynaktaki biçimiyle (oran) verildi. Segmentasyon satırlarındaki Sens/Spec **piksel düzeyindedir**, sınıflandırma duyarlılığı değildir.

| Kaynak | Görev | Yöntem | Protokol | Hasta düzeyi | Kıyaslanabilirlik | Dice | IoU | AUC | Acc | Sens | Spec | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | Seg | DeepLabV3+ ResNet18 / ResNet50 (Tablo 2, s. 8) | Resmi 5-fold | Evet (test) | Evet (± görüntüler arası) | – (raporlanmamış) | 0.807 ± 0.130 / 0.812 ± 0.117 | – | – | – | – | – |
| A2 | Seg | CMT-BUSNet | Resmi 5-fold, mean ± SD (Tablo 3) | Evet (test)¹ | Evet | 0.9037 ± 0.0047 | 0.8348 | – | – | – | – | – |
| A2 | Seg | nnU-Net v2 (kendi protokolü: 384×320, 1000 epoch) | Resmi 5-fold | Evet (test)¹ | Evet (eğitim protokolü eşleşmemiş) | 0.9108 ± 0.0031 | 0.8462 | – | – | – | – | – |
| A2 | Seg | U-Net++ | Resmi 5-fold | Evet (test)¹ | Evet | 0.9030 ± 0.0056 | 0.8335 | – | – | – | – | – |
| A2 | Seg | **U-Net** | Resmi 5-fold | Evet (test)¹ | Evet | **0.9007 ± 0.0060** | 0.8310 | – | – | – | – | – |
| A2 | Seg | **DeepLabV3+** | Resmi 5-fold | Evet (test)¹ | Evet | **0.8990 ± 0.0076** | 0.8267 | – | – | – | – | – |
| A2 | Seg | Attention U-Net | Resmi 5-fold | Evet (test)¹ | Evet | 0.8149 ± 0.0103 | 0.7120 | – | – | – | – | – |
| A4 | Seg (yardımcı) | U-Net (EfficientNet-B3 enkoder) (Tablo 10) | Hasta düzeyi 70/15/15, tek bölme | Evet | Kısmen (tek bölme, SD yok) | 0.912 | – | – | – | – | – | – |
| A7 | Seg | TRAM-UNet (yalnızca özet) | "±" var, protokol yok | Belirtilmemiş | Hayır | 0.8856 ± 0.0091 | – | – | – | – | – | – |
| A8 | Seg | Swin-DeepLabV3 (özet + README) | "5-fold CV"; resmi foldlar belirtilmemiş, README özel bölme düşündürüyor | Belirtilmemiş | Hayır | 0.8849 | – | – | – | – | – | – |
| A9 | Seg | LKCAU-Net (yalnızca özet) | Özette yok | Belirtilmemiş | Hayır | 0.9085 | 0.8402 | – | – | 0.9057 (piksel) | 0.9964 (piksel) | – |
| A5 | Seg | DDTransUNet (Tablo 2) | Tek 80/20 (1.500/375), tek koşu | Belirtilmemiş | Hayır | 0.8823 | 0.8075 | – | – | – | – | – |
| A5 | Seg | U-Net (aynı tablo) | Tek 80/20 | Belirtilmemiş | Hayır | 0.8700 | 0.7933 | – | – | – | – | – |
| A6 | Seg | SAM-VMamba (Tablo 4) | Bölme tanımsız | Belirtilmemiş | Hayır | 0.9025 | 0.8254 | – | – | – | – | – |
| A6 | Seg | DeepLabV3+ (Tablo 4) | Bölme tanımsız | Belirtilmemiş | Hayır | 0.8643 | 0.7798 | – | – | – | – | – |
| A6 | Seg | U-Net (Tablo 4) | Bölme tanımsız | Belirtilmemiş | Hayır | 0.8210 | 0.7352 | – | – | – | – | – |
| A10 | Seg | DAUS-Net vs U-Net (yalnızca özet) | BUS-BRA görülmemiş dış test | n/a (tamamen dış) | Hayır (dış test) | 0.76 (U-Net 0.61) | – | – | – | – | – | – |
| A12 | Seg | U-Net (preprint, Tablo 2) | Rastgele 70/10/20 | Belirtilmemiş | Hayır (preprint) | – | – | – | – | 0.85 (iç recall, piksel) | – | – |
| A11 | Seg | U-Net, ResNet-34 (yalnızca özet) | Havuz: BUSI + BUS-BRA + BUS-UC | Belirtilmemiş | Hayır (havuz) | 0.874 (iç, havuz) | – | – | – | – | – | – |
| A15 | Seg + Cls | NMTNet (Tablo 2, 5) | Havuz "BUD" 8:1:1 | Belirtilmemiş | Hayır (havuz) | 0.9030 | 0.8470 | – | 0.8750 | 0.8701 (recall) | – | 0.8754 |
| A3 | Cls | **ResNet-50**, tam kare 224 (Tablo 3–4, s. 15) | Resmi 5-fold × 3 tohum | Evet | Evet | – | – | **0.865 ± 0.025** | 0.808 ± 0.016 (dengeli 0.775 ± 0.024) | 0.681 ± 0.047 (0.5 eşiği) | 0.869 ± 0.012 | macro 0.778 ± 0.021 |
| A3 | Cls | EfficientNet-B0 | Resmi 5-fold × 3 tohum | Evet | Evet | – | – | 0.835 ± 0.044 | – | – | – | – |
| A3 | Cls | ViT-B/16 | Resmi 5-fold × 3 tohum | Evet | Evet | – | – | 0.826 ± 0.031 | – | – | – | – |
| A3 | Cls | DINOv2 (tam kare) | Resmi 5-fold × 3 tohum | Evet | Evet | – | – | 0.544 ± 0.024 | – | – | – | – |
| A4 | Cls | EfficientNet-B3 + maske kanalı, uzman BBOX/maske ROI (Tablo 6–7) | Hasta düzeyi 70/15/15, tek bölme | Evet | **Kısmen** (tek bölme; testte uzman anotasyonu) | – | – | 0.903 | 0.870 | 0.739 | 0.929 | – |
| A4 | Cls | Aynı model, otomatik U-Net maskesi (Tablo 10) | Hasta düzeyi 70/15/15 | Evet | Kısmen (tam otomatik hatta en yakın) | – | – | 0.849 | – | – | – | – |
| A18 | Cls | DeiT + ViT topluluğu (Tablo 6) | 80/20 (çelişkili tanım) | Belirtilmemiş | Hayır | – | – | 0.859 | 0.8677 | – | – | – |
| A13 | Cls | ViT-ROI, BUS-BRA → BUSI (Tablo 4) | BUSI'de dış test | Fiilen hayır² | Hayır (dış test, BUSI'de ölçülmüş) | – | – | 0.905 | dengeli 0.815 | – | – | – |
| A14 | Cls | EfficientNet-B7, dilate GT-maske ROI | Rastgele 70/30, tek koşu | **Hayır (görüntü düzeyi)** | **Hayır** (görüntü düzeyi + uzman maskesinden ROI) | – | – | 0.994 | – | – | – | – |
| A14 | Cls | VGG16 / MobileNetV2, aynı ayar | Rastgele 70/30 | Hayır | Hayır | – | – | 0.954 / 0.8974 | – | – | – | – |
| A17 | Cls | SLIC + GCN (yalnızca özet) | Bilinmiyor | Belirtilmemiş | **Hayır** (doğrulanamayan şişme şüphesi) | – | – | – | 0.9840 | – | – | – |
| A23 | Seg | TEBD-Net (yalnızca özet; Manus) | Belirtilmemiş | Belirtilmemiş | Hayır | 0.9194 | – | – | – | – | – | – |
| A1 | Cls | ResNet18 / ResNet50; uzman maskesinden ROI + maske kanalı (Tablo 3, s. 9) | Resmi 5-fold | Evet (test) | Kısmen (uzman maskesi girdide) | – | – | 0.931 ± 0.025 / 0.920 ± 0.021 | 0.865 ± 0.020 / 0.859 ± 0.016 | 0.859 ± 0.075 / 0.808 ± 0.077 | 0.868 ± 0.014 / 0.883 ± 0.043 | – |
| A24 | Cls | ResNet50 ROI + MLP (Tablo 1, Input C) | 3-fold CV | Belirtilmemiş | Hayır | – | – | 0.93 ± 0.006 | 0.8864 ± 0.0059 | 0.7974 | 0.9290 | 0.8197 |
| A24 | Cls | El yapımı + CNN geç füzyon (Tablo 3) | 3-fold CV | Belirtilmemiş | Hayır | – | – | – | 0.8990 | 0.8220 | 0.9350 | 0.8390 |
| A25 | Cls | BoostCNN (yalnızca özet) | Özette yok | Belirtilmemiş | Hayır | – | – | – | 0.8838 | 0.8290 | 0.9100 | 0.8218 |
| A26 | Cls | ConvNeXt-Tiny uçtan uca / + RF | Hasta düzeyi tek bölme 70/10/20 | Evet | Kısmen (tek bölme, SD yok) | – | – | 0.953 / 0.982 | 0.9147 / 0.9493 | – / 0.9256 | – / 0.9606 | – |
| A27 | Cls | GLCM-GP (3 öznitelik) / mRMR / ResNet-50 (Tablo 11) | BUS-BRA (2.185 sürümü) eğitim → UDIAT+Thammasat+BUSI dış test | Uygulanamaz | Hayır (dış test, farklı sürüm) | – | – | > 0.90 / – / > 0.88 (Şekil 13) | – | 0.861 / 0.799 / 0.697 | 0.834 / 0.779 / 0.909 | 0.821 / 0.756 / 0.764 |
| A28 | Cls | mRMR + LDA / GP + LDA / VGG19 CNN (Tablo IV, Şekil 6) | 4 veri seti karışık (BUS-BRA 2.185 sürümü dahil), görüntüler rastgele 5-fold | Hayır (görüntü düzeyi) | Hayır | – | – | 0.941 / 0.933 / 0.893 | 0.882 / 0.872 / 0.828 | 0.833 / 0.820 / 0.723 | 0.910 / 0.898 / 0.887 | – |

**Tablo notları:**

1. **A2 ve hasta düzeyi.** A2 makalesi resmi foldları "image-disjoint" sayıyor ve hasta ayrıklığının garanti edilmediğini yazıyor. Resmi CSV kontrolümüz ise test foldlarının hasta ayrık olduğunu gösteriyor (A1). A2'nin iç validation kümesini nasıl kurduğu bilinmiyor. Bizim protokolümüzde validation, eğitim foldu içinde hasta bazında yeniden bölünecek.
2. **A13'ün hasta kimliği hatası.** A13, BUS-BRA için 1.875 benzersiz hasta kimliği sayıyor; gerçekte 1.064 hasta var. Bu yüzden "hasta düzeyi" iddiası BUS-BRA için fiilen geçersiz. Tablodaki sayı zaten BUSI'de ölçülmüş bir dış test sonucu.
3. **HD95 piksel cinsinden.** Resmi foldlarda, 256×256'da HD95 (px): U-Net 10.0, DeepLabV3+ 9.49, U-Net++ 9.64, CMT-BUSNet 10.07, nnU-Net v2 13.54, Attention U-Net 36.41 (A2, Tablo 3). A5'in HD95 değerleri "mm" diye verilmiş ama BUS-BRA'da piksel aralığı yok, bu yüzden birim şüpheli. Bizim HD95 değerlerimiz çözünürlük belirtilerek piksel cinsinden kıyaslanmalı.
4. **Tabloya sığmayan BUS-BRA bulguları.**
   - A16, bir-cihazı-dışarıda-bırak düzeninde konformal kaçırma oranı raporluyor (Toshiba 0.244; GE 0.002–0.004; hasta ayrık).
   - A19 görüntü ve hasta düzeyi bölmeyi kıyaslıyor, ama sayı yalnızca özette.
   - A20 ve A21 sayısal sonuç vermiyor.
   - A3'ün resmi foldlardaki sens/spec/F1 değerleri Tablo 4 ve Tablo S5'te; bu tablolar çıkarılamadı (Bölüm 7).
5. **Kıyas çapaları.** Sonuçlarımızı segmentasyonda **A2 (U-Net, DeepLabV3+)**, sınıflandırmada **A3 (ResNet-50)** ile doğrudan kıyaslayın. **A4**'ü ikincil kıyas olarak kullanın ve ROI'nin kaynağını (uzman maskesi ya da tahmin edilen maske) eşleştirin. "Hayır" satırlarındaki sayılar İlgili Çalışmalar'da yalnızca bağlam için, protokol etiketiyle birlikte anılmalı; "geride kaldık" ya da "geçtik" kıyası için kullanılmamalı.

## 4. Literatürdeki boşluklar

1. **Resmi BUS-BRA foldlarında klasik CAD hattı değerlendirilmemiş.**
   - BUS-BRA'da doğrulanmış hiçbir çalışma el yapımı öznitelik + öznitelik seçimi (mRMR / LASSO / RFE) + SVM/RF hattını resmi hasta düzeyi foldlarda raporlamıyor. Resmi fold kullanan tek sınıflandırma çalışması yalnızca derin ağları test ediyor (A3); diğerleri de derin (A4, A13, A14, A17, A18).
   - Klasik kanıt küçük ve tek merkezli setlerden geliyor (C11, C12, C21–C24). Bu çalışmaların özetleri hasta düzeyi bölme belirtmiyor ve seçimin CV'ye göre iç içe olup olmadığını yazmıyor (C11, C21; bkz. H2, H4).
   - Derin + el yapımı füzyon üstün görünüyor (E4, E5), ama BUS-BRA'da sınanmadı. BUS-BRA yazar grubunun GP/öznitelik çalışmalarının BUS-BRA kullandığı doğrulanamadı (Bölüm 6).
   - **Katkı:** iç içe pipeline içinde klasik hat ile uçtan uca CNN'in aynı resmi foldlarda DeLong testiyle (E14) karşılaştırılması.
2. **Değerlendirme protokolleri heterojen; sızıntı riski yaygın ve çoğu kez görünmez.**
   - 21 BUS-BRA çalışmasından yalnızca A2 ve A3 resmi foldları mean ± SD ile kullanıyor. Diğerleri tek, rastgele ya da tanımsız bölmeler kullanıyor (A5, A6, A8, A9, A14, A17, A18) ya da veri setlerini havuzluyor (A11, A15).
   - En yüksek sayılar en zayıf protokollerden geliyor: AUC 0.994 (A14), accuracy %98.40 (A17).
   - Hasta kimliğinin yanlış ele alınması "hasta düzeyi" iddiasını bile geçersizleştirebiliyor (A13). Resmi `valid_k` validation ayrımının kendisi de hasta düzeyinde değil (A1, CSV kontrolü). Bu noktaya değinen çalışma bulunamadı.
   - Sızıntının sonuçları şişirdiği başka kiplerde ölçülmüş (H3: %29–55) ve meme US'de bildirilmiş (A19, yalnızca özet). Ancak meme US'de **görüntü düzeyi ile hasta düzeyi bölme arasındaki fark doğrulanmış biçimde ölçülmemiş** (E notlarındaki boşluk).
   - **Katkı:** aynı model için görüntü düzeyi ile hasta düzeyi CV ablasyonu.
3. **Kaliper/anotasyon kestirmesi meme US'de ölçülmemiş.**
   - BUSI'de 127 görüntüde kaliper ve 126 görüntüde metin var; kaliperler "doğrudan tümörü gösterebiliyor" (B2). UDIAT Dataset B'de de ölçüm işaretleri belgelenmiş (B4). BUS-BRA görüntüleri de gömülü kaliper ve metin içeriyor (BFG notlarındaki tespit).
   - Kestirme mekanizması fetal US segmentasyonunda (C8), göğüs grafisinde (H5) ve dermatoloji işaretlerinde (H2) gösterilmiş; kavramsal çerçeve H1'de. Kaliper dedektörleri ise veri setleri arasında uyarlamasız aktarılamıyor (C7: duyarlılık %43.3, uyarlamayla %92.1).
   - A13 kaliperleri tartışmıyor. Meme US sınıflandırıcısında kaliper kestirmesini ölçen hakemli bir çalışma bulunamadı (C, BFG ve A2 notlarındaki ortak boşluk).
   - **Katkı:** kaliper/metin maskelemeli ve maskesiz eğitim ablasyonu ve Grad-CAM (E12) kontrolü.
4. **Cihaz ve BI-RADS alt grup raporlaması nadir.**
   - BUS-BRA 4 cihaz içeriyor (A1: GE Logiq 7 = 902, GE Logiq 5 = 809, Toshiba = 139, U-Systems = 25 görüntü). Buna rağmen cihaz bazında analiz yapan tek çalışma A16 (yalnızca özet), ve Toshiba alt kümesi belirgin farklı davranıyor.
   - BI-RADS alt grup analizi yalnızca betimsel olarak var (A4: BI-RADS 2–3 malignlerin 11/12'si kaçırılmış).
   - Cihaz ve merkez kaymasının etkisi dış testlerde büyük (A2, A10, A12, D11; F2 derlemesi). Ancak BUS-BRA içi cihaz tabakalı mean ± std tabloları yok.
   - **Katkı:** cihaz ve BI-RADS alt grup tabloları. BI-RADS yalnızca analizde kullanılır, girdi olarak değil (kural 4; G5: BI-RADS final κ = 0.28).
5. **Segmentasyon değerlendirmesi tutarsız: mimari sıralaması kararsız ve HD95 birimi belirsiz.**
   - **(a) U-Net ve DeepLabV3+ sıralaması çalışmadan çalışmaya değişiyor.**
     - A2'de aynı protokolde U-Net önde: 0.9007'ye karşı 0.8990, fark bir SD içinde.
     - A6'da DeepLabV3+ 4.3 puan önde.
     - D13'te (BUSI ve özel veri) DeepLabV3+ 3.5–3.9 puan önde, ama mimariler kendi açık kodlarıyla, farklı omurga ve ön-eğitimle çalıştırılmış.
     - Sıfır-atış BUSI testinde DeepLabV3+ çöküyor (A2: 0.0978).
     - Meme US'de **aynı ön-eğitimli enkoderle** yapılmış kontrollü bir U-Net / DeepLabV3+ kıyası bulunamadı (D notlarındaki boşluk).
   - **(b) HD95 birimleri tutarsız.**
     - BUS-BRA'da piksel aralığı olmadığı için (A1) HD95 yalnızca piksel cinsinden ve çözünürlük belirtilerek verilebilir.
     - A5 "mm" raporluyor. A2 256×256'da piksel kullanıyor. D13'ün HD birimi belirsiz.
     - Meme US'de doğrulanmış bir HD95 temel değeri yok (D notları). Kuantil HD gerekçesi için D9 kullanılabilir.
6. **Çok görevli öğrenmenin ve otomatik segmentasyon → sınıflandırma hattının BUS-BRA'daki değeri kanıtlanmamış.**
   - BUS-BRA içeren tek çok görevli çalışma veri setlerini havuzluyor, BUS-BRA'ya özgü sonuç vermiyor ve kazancı +1.67 puan accuracy, SD olmadan (A15).
   - Diğer çok görevli kanıtlar yalnızca özet düzeyinde ve başka veri setlerinde (E8, E9, E10).
   - Uzman maskesi yerine tahmin edilen maske kullanınca AUC'nin 0.903'ten 0.849'a düştüğünü gösteren tek kaynak tek bölmeli A4.
   - **Katkı:** hasta düzeyi foldlarda tek görevli kontrolle kıyaslanan çok görevli varyant, ve uzman maskesi ile tahmin edilen maskeyle sınıflandırmanın birlikte raporlanması.

## 5. Önerilen atıf yerleşimi

**Genel kurallar:**

- **Özet ve Sonuç Değerlendirme bölümlerinde hiçbir atıf yer almaz.** Bu bölümlerde yalnızca kendi sayılarımız kullanılır.
- Kaynakça APA 7 biçiminde, metinde ilk geçiş sırasıyla numaralanır.
- Tek URL istisnası veri seti linkidir (https://zenodo.org/records/8231412, Yöntem 3.1).
- E11 (EfficientNet) DOI'siz bir PMLR kaydı; künyesi URL içeriyor. Bu yüzden ya URL'siz yazılmalı ya da yerine D7 (ResNet) kullanılmalı.
- "Yalnızca özet" kaynaklar yalnızca özetteki iddia için atfedilmeli.

| Makale bölümü | Kaynak ID'leri | Not |
|---|---|---|
| **Özet / Abstract** | — | Atıf yok (kural). |
| **Giriş — problem tanımı** | G1 (yüzdeler), G2 (2,3 milyon / 670.000), G3, G4 (US'nin rolü, yanlış pozitifler), G5 (okuyucu değişkenliği), F1, F2 (operatör bağımlılığı), D11, D13, D14, D15 (speckle, bulanık sınır, düşük kontrast) | G1'in mutlak sayıları doğrulanmadı; mutlak sayı için G2 kullanılmalı. |
| **Giriş — literatürdeki çalışmalar (kısa)** | C26, F3, D1, E3, A1 | C26 ve F3 için içerik okunmadı; yalnızca genel arka plan atfı olarak. |
| **Giriş — mevcut yöntemlerin eksiklikleri** | B1, B2, B4 (veri seti kusurları); H3, H4, A19, A13 (sızıntı); A2, A3 (resmi fold kullanımının azlığı); A16, A10 (cihaz kayması); H1, H5, C8 (kestirme); C21, C11 (seçim iç içeliği raporlanmamış) | Bölüm 4'teki maddelere bağlanır. |
| **Giriş — önerilen yöntemin üstünlükleri** | A1 (resmi hasta düzeyi foldlar), H2 (fold içi pipeline), E4, E5 (füzyon emsali) | |
| **İlgili Çalışmalar — klasik yöntemler** | C21, C11, C12, C13, C23, C24, C22, C6; C25 (okundu: morfoloji > doku); BUS-BRA'da öznitelik + seçim vs CNN: A24, A27, A28 | C22 BI-RADS'ı hedefte kullanıyor; bayrak aşağıda. |
| **İlgili Çalışmalar — derin segmentasyon** | D1, D3, D5 (D4 preprint yalnızca 'Attention U-Net' adı gerekirse), D6, D10, D11, D12, D13, D14, D15, D16; BUS-BRA: A2, A5, A6, A7, A8, A9, A11 | A7–A9 ve A11 yalnızca özet; sayılar protokol etiketiyle verilmeli. |
| **İlgili Çalışmalar — derin sınıflandırma** | E1, E2, E3, E4, E5, E6, E7; BUS-BRA: A3, A4, A13, A14, A17, A18 | A14 ve A17 "kıyaslanamaz" etiketiyle. |
| **İlgili Çalışmalar — çok görevli** | E8, E9, E10, A15 | |
| **İlgili Çalışmalar — veri setleri** | A1, B1, B2, B3, B4, B5, B6, B7 | B3 cihaz adı doğrulanmadı, yazılmamalı. |
| **İlgili Çalışmalar — genelleme / cihaz** | A10, A12 (preprint), A16, A21, D11 | |
| **Yöntem 3.1 Veri seti** | A1 + Zenodo linki | `valid_k` uyarısı ve hasta bazında yeniden bölme. |
| **Yöntem 3.2 Ön-işlem** | C1 (SRAD), C2 (NLM), C3 (bilateral), C4 ve C5 (CLAHE), C6 (BUS'ta filtre kıyası gerekçesi), C7 ve C8 ve B2 (kaliper/metin), A13, A3, A4, E2, E5 (ROI + pay), D11 ve G5 (posterior gölgelenme / dikey flip yok gerekçesi) | Dikey flip bağlantısı bir çıkarımdır; "kaynak bunu söylüyor" diye yazılmamalı. |
| **Yöntem 3.3 Segmentasyon** | D1, D6, D7, E13; varyantlar için D3, D5; kayıp ve küçük lezyon için D10, D12 | |
| **Yöntem 3.4 Özellik çıkarımı** | C9 (GLCM), C10 (LBP), C11 (yön ortalaması yok; 90°, d > 5), C12, C13, C21 (şekil), C24 (morfolojinin cihazdan bağımsızlığı), C25 ve A24 (şekil > doku); derin öznitelik için E4, E5, E2 | |
| **Yöntem 3.5 Özellik seçimi** | C14 (mRMR), C15 (LASSO), C16 (RFE), C11, C25, A27, A28 ve E5 (BUS'ta mRMR emsali; C25'te seçim tüm veride → olumsuz örnek), H2 ve H4 [L1.3] (fold içi seçim) | |
| **Yöntem 3.6 Sınıflandırma** | C18 (SVM), C19 (RF), C20 (XGBoost), C17 (SMOTE, H4 [L1.2] ile pipeline içinde), D7 / E11 / E13 (CNN), E2 (gri → 3 kanal), E8–E10 (çok görevli) | |
| **Yöntem 3.7 Değerlendirme ve metrikler** | A1 (resmi foldlar), H3, H4 [L3.2], H2, A19; D8, D9 (Dice / IoU / HD95; HD95 piksel cinsinden, A1); E14 (DeLong), E15 (Youden, eşik yalnızca validation'da), E16 (McNemar), E12 (Grad-CAM) | |
| **Deneysel Sonuçlar — tartışma** | Segmentasyon: A2 (ana çapa), A1 (Jaccard), A6, A5, A8, A9, D13. Sınıflandırma: A3 (ana çapa), A1 (uzman maskeli ROI; iyimser referans), A4 (ROI / otomatik maske), E4, E5. Alt grup: A16, A4, G5. Dış genelleme: A2 (BUSI sıfır-atış), A10, A12. Kestirme ve açıklanabilirlik: E7, E12, H5, F2 | Sonuç tartışması "Deneysel Sonuçlar" bölümünde yapılır; atıf orada kalmalı. |
| **Sonuç Değerlendirme** | — | Atıf yok (kural). Kısıtlar ve gelecek çalışmalar kendi cümlelerimizle yazılır. |

**Öncelikli çekirdek set (48 kaynak):**

- A: A1, A2, A3, A4, A6, A13, A14, A16, A19
- B: B1, B2, B4
- C: C1, C2, C4, C6, C7, C9, C10, C11, C12, C14, C15, C16, C17, C18, C19, C21
- D: D1, D6, D7, D9, D11, D13
- E: E2, E4, E5, E12, E14
- F: F1, F2
- G: G1, G2, G3, G5
- H: H2, H3, H4

Kalan kaynaklar alan ya da sayfa izin verdikçe eklenebilir.

**BI-RADS bayrağı (kural 4: BI-RADS girdi olarak kullanılmaz).** Notlardaki hiçbir doğrulanmış çalışma BI-RADS'ı **model girdisi** olarak kullanmıyor. Şu kaynaklarda BI-RADS'ın rolü makalede açıkça belirtilmeli:

| Kaynak | BI-RADS'ın rolü | Kural 4 ile ilişkisi |
|---|---|---|
| A18 | BI-RADS 2–5, **eğitim hedefi** olarak sınıflandırılıyor | Girdi değil, hedef |
| A20 | BI-RADS **eğitim etiketi**, patolojiyle birlikte ortak tahmin | Girdi değil, etiket |
| C22 | **Hedef tanımında** BI-RADS ağırlıklı sınıflar | Radyolog yargısı etikete katılıyor; yinelenmemeli |
| A1 | Veri setinin BI-RADS 2–5 sınıflandırma temel modeli (hedef) | Girdi değil, hedef |
| C21 | "Bilgisayarlı BI-RADS öznitelikleri" | Radyoloğun kategorisi değil, görüntüden hesaplanan sözlük tanımlayıcıları; kuralla çelişmez, ayrım yazılmalı |
| A4 | Yalnızca hata dökümü (alt grup analizi) | Kuralla uyumlu |
| E2 | Radyologların BI-RADS değerlendirmesi okuyucu kıyası olarak | Kuralla uyumlu |
| B4, B5 | Veri setlerinde BI-RADS bilgisi bulunuyor | Bilgi amaçlı |
| G5, H4 [L2] | BI-RADS'ı girdi dışı tutmanın gerekçesi | Gerekçe kaynağı |

## 6. Doğrulanamayanlar

Aşağıdakiler notlarda doğrulanamayan, yalnızca başka bir araştırmacıya devredilen ya da kural gereği dışlanan adaylardır. Ana listeye alınmadılar.

**6.1 BUS-BRA kullandığı düşünülen ama doğrulanamayan çalışmalar**

| Aday | DOI / kimlik | Not dosyası | Neden |
|---|---|---|---|
| ESAM2-BLS — Guo, Zhang & Ma (2025), *Computerized Medical Imaging and Graphics, 126*, 102654 | 10.1016/j.compmedimag.2025.102654 | A1 notu | Künye doğrulandı. Özet "iki veri setinde" Dice 0.9077 / 0.8633 veriyor ama veri setlerini adlandırmıyor; BUS-BRA'ya ait değer bilinmiyor; paywall. |
| Diptho vd. (2026), lightweight YOLO ailesinin çapraz veri seti değerlendirmesi, *NDT, 4*(3), 28 | 10.3390/ndt4030028 | A1 notu | Dergi kimliği ve kapsamı doğrulanamadı. Özet hasta gruplu BUS-BRA protokolü ve BUS-UCLM dış testi bildiriyor (Dice 0.861–0.875), ama iç BUS-BRA sayıları yok. |
| Appearance-aware robustness probes for strict external BUS segmentation (2026), *Medical Engineering and Physics* | 10.1088/1873-4030/ae9ff7 | A1 ve A2 notları | Yalnızca S2 metaverisi, Crossref kontrolü yok; yalnızca dış IoU, BUS-BRA test sayısı yok. |
| UltraSam (IJCARS 2025); UltraSAM3, TinyUSFM vb. temel modeller | 10.1007/s11548-025-03517-8 | A1 notu | BUS-BRA ön-eğitim korpusunda; BUS-BRA'ya özgü test sonucu doğrulanmadı. |
| EH-former (Information Fusion 2024); HTBE-Net (Displays 2024); FABRF-Net (Information Fusion 2025); MulFF-Net (IEEE TIM 2025); D-DDPM (IEEE Access 2025) | 10.1016/j.inffus.2024.102430; 10.1016/j.displa.2024.102753; 10.1016/j.inffus.2025.103299; 10.1109/TIM.2025.3566814; 10.1109/ACCESS.2025.3548128 | A1 ve A2 notları | BUS-BRA'yı atfediyorlar (S2), ama BUS-BRA deneyi yapıp yapmadıkları doğrulanmadı; özet yok, paywall. |
| Perales-García & Gómez-Flores (2024), genetik programlamayla öznitelik inşası, 2024 GMEPE/PAHCE, ss. 1–6 | 10.1109/GMEPE/PAHCE62423.2024.10534649 | A2 notu | ✅ 2026-12-08 tam metin okundu → ana listeye **A28** olarak alındı. BUS-BRA'nın 2.185 görüntülük sürümü, 3 başka veri setiyle karışık. |
| Gómez-Flores (2026), GLCM tabanlı doku ifadelerinin GP ile inşası, *Applied Soft Computing, 203*, 116027 | 10.1016/j.asoc.2026.116027 | A2 notu | ✅ 2026-12-08 tam metin okundu → ana listeye **A27** olarak alındı. |
| Gómez-Flores, Motta & Pereira (2026), CNN'lerle görüntü ayarlama konfigürasyonları, 2026 23rd CCE | 10.1109/CCE72160.2026.11735004 | A2 notu | Özet: tümör ROI'si tam görüntüden "tutarlı biçimde" iyi, ROI maskeli giriş "genellikle" iyileştiriyor. Sayı ve veri seti adı yok. |
| Motta vd. (2025), curriculum sampling, 2025 GMEPE/PAHCE | 10.1109/GMEPE/PAHCE65777.2025.11002817 | A2 notu | Özet: acc 86.14 ± 3.02, sens 86.46 ± 2.84, spec 85.99 ± 4.00, F1 80.26 ± 3.67; veri seti adlandırılmamış. |
| Yang, Zheng, Zhu & Jiang (2026), ortogonal öznitelik ayrıştırmalı çok görevli öğrenme, *BSPC, 120*, 110234 | 10.1016/j.bspc.2026.110234 | A1 ve A2 notları | Özet alınamadı; BUS-BRA kullanımı doğrulanmadı. |
| Nissar, Alam & Masood (2026), SwinEff-AttentionNet, *BSPC, 112*, 108795 | 10.1016/j.bspc.2025.108795 | A2 notu | Özet alınamadı; veri setleri doğrulanmadı. |
| Agrawalla vd. (2026), segmentasyon yönlendirmeli çok akışlı sınıflandırma, 2026 CONIT | 10.1109/CONIT69683.2026.11621537 | A1 ve A2 notları | Künye yalnızca S2'den; BUS-BRA dış değerlendirmede, BUS-BRA sayısı yok. |
| Johnny vd. (2026), istemsiz SAM tabanlı çok görevli çerçeve, arXiv | 10.48550/arXiv.2601.05498 | A1 ve A2 notları | Preprint. Ana sonuçlar PRECISE 2025'te (Dice 0.887, acc %92.3, 80/20). BUS-BRA havuzda olabilir; doğrulanmadı. |
| BI-RADS-tutarlı morfolojik önsel bilgili çok görevli segmentasyon (2025), arXiv | arXiv:2511.15968 | A1 notu | Preprint; yalnızca S2 metaverisi (devir listesi). |
| Speckle aware attention and multi scale pooling… (2026), *Discover AI* | 10.1007/s44163-026-02073-7 | A1 notu | Yalnızca devir listesi; doğrulanmadı. |
| Interpretable deep transfer learning for breast ultrasound cancer detection (2025), arXiv | 10.48550/arXiv.2509.05004 | A1 notu | Preprint; yalnızca devir listesi. |
| UI-Styler (WACV 2026) | 10.1109/WACV61042.2026.00271 | A2 notu | Özet BUS-BRA'yı adlandırmıyor. |
| SAMUSA; wavelet-transformer (BSPC 2026); ASFCP-Net (BSPC 2026); dual-domain (ESWA 2026); auxiliary-data governance (JIIM 2026) | 10.1007/978-3-032-05141-7_49; 10.1016/j.bspc.2025.109305; 10.1016/j.bspc.2025.109124; 10.1016/j.eswa.2026.132176; 10.1007/s10278-026-02226-1 | A2 notu | Yalnızca S2 atıf listesi başlıkları; BUS-BRA kullanımı kontrol edilmedi. |

**6.2 Diğer kategorilerde dışlanan adaylar**

| Aday | DOI / kimlik | Not dosyası | Neden |
|---|---|---|---|
| Mikolaj vd. (2023), fetal US görüntülerinden karıştırıcı bilginin silinmesi | arXiv:2303.13918 | C notu | Preprint; hakemli sürümü bulunamadı; içeriği yalnızca C8 üzerinden biliniyor. |
| Zhang vd., Noise2Noise ile ultrason anotasyonu silme | arXiv:2307.04133; 10.53941/aim.2024.100004 | C notu | Derginin hakem durumu değerlendirilmedi; organ (muhtemelen tiroid) ve sonuçlar okunmadı. |
| Byra vd. (2017), morfolojik özniteliklerin katma değeri | arXiv:1706.01855 | C notu | Hakemli sürüm bulunamadı. C25 hakkındaki ikincil iddiaların tek kaynağı olduğundan o iddialar da kullanılmadı. |
| Michailovich & Tannenbaum (2006), tıbbi US despeckle, *IEEE TUFFC, 53*(1), 64–78 | 10.1109/TUFFC.2006.1588392 | C notu | Künye doğrulandı, içerik okunmadı; memeye özgü değil. |
| PMC7547332, doku + morfoloji birleşimiyle sınıflandırma | PMC7547332 | C notu | Doğrulanmadı; Hindawi dergisi, geri çekme ve yağmacı dergi kontrolü gerekli. |
| Badawy vd. (2021), *PLOS ONE, 16*(5), e0251899 | 10.1371/journal.pone.0251899 | D notu | Künye doğrulandı. Model başına sayılar okunamadı, bölme raporlanmamış; U-Net/DeepLabV3+ kanıtı olarak dışlandı (yalnızca 8 modelin ortalaması: IoU %78.70'e karşı %49.61). |
| Xian vd. (2018), BUS segmentasyon derlemesi, *Pattern Recognition, 79*, 340–355 | 10.1016/j.patcog.2018.02.012 | D notu | Künye doğrulandı, içerik okunmadı. |
| Yap vd. (2020), *Artificial Intelligence in Medicine, 107*, 101880 | 10.1016/j.artmed.2020.101880 | D notu | Künye doğrulandı; tespit çalışması, kullanılmadı. |
| Tampu vd. (2022?), OCT'de veri sızıntısıyla doğruluk şişmesi | arXiv:2202.12267 | E notu | Hakemli yayın doğrulanmadı; farklı kip (MCC şişmesi 0.07–0.43). |
| Fu vd. (2026), meme US segmentasyon ve sınıflandırma derlemesi, *Advanced Ultrasound in Diagnosis and Therapy* | bilinmiyor | BFG notu | Yalnızca arama motoru özeti; DOI ve yazarlar kontrol edilmedi. |
| Monte Carlo dropout ve topluluklarla güvenilir BUS segmentasyonu (2025) | arXiv:2508.17768 | BFG notu | Doğrulanmamış yeni preprint. BUSI'de kopyalarla Dice 0.7514, kopyasız ~0.71–0.72 (arama özeti). |
| Al-Karawi vd. (2024), *Tomography, 10*(5) | 10.3390/tomography10050055 | BFG notu | İçerik okunmadı; mamografi de içeriyor. |
| Fujioka vd. (2020), *Diagnostics, 10*(12), 1055 | 10.3390/diagnostics10121055 | BFG notu | Künye doğrulandı, içerik okunmadı. |
| Zech vd. (2018), *PLoS Medicine* (hastaneler arası karıştırıcılık) | bilinmiyor | BFG notu | Kontrol edilmedi. |

**6.3 Doğrulanamayan tekil bilgiler (ana listedeki kaynaklara ait)**

| Bilgi | İlgili kaynak | Neden |
|---|---|---|
| BUS-BRA makalesinin temel sayıları (DeepLabV3+ R18/R50 Dice/IoU, ResNet18/50 AUC/accuracy, BI-RADS sonuçları), anotasyon protokolü ayrıntıları ve `valid_k` tanımı | A1 notu | Paywall. İkincil aktarımlar (ör. bir SBCAS derlemesi) kural gereği kullanılmadı. |
| A3'ün resmi foldlardaki accuracy / sens / spec / F1 değerleri | A3 | Tablo 4 ve Tablo S5 görüntülenemedi. |
| Daoud vd. Tablo 5'in yöntem başına değerleri | E5 | Tablo bir görüntü. |
| E10'daki BUSI kopya sayısı ve küratörlü set boyutu ("450 tutarlı görüntü") | E10 | Yalnızca ikincil kaynak. |
| GLOBOCAN 2022 mutlak meme sayıları (2.308.897 vaka; 665.684 ya da 666.103 ölüm) | G1 | İkincil kaynaklar çelişiyor; Tablo 1 okunmadı. |
| UDIAT Dataset B cihazı (Siemens ACUSON Sequoia C512, 17L5 HD) ve hasta sayısı | B3 | Yalnızca ikincil arXiv kaynakları. |
| BUSI sayılarının BUSI makalesi dışındaki aktarımları (437 benign; "780 görüntü / 600 hasta") | B1, D13, E3, E6 | Birincil Tablo 1 kendi içinde tutarsız (487). B2'nin 437 sayımı tercih edilmeli. |
| DeLong son sayfa 845; ACRIN 6666 son sayfa 2163; XGBoost alt başlığı; CLAHE kitabının editörü ve yayıncısı | E14, G3, C20, C5 | Crossref kaydında yok; birincil kaynaktan teyit edilmeli. |
| LNCS cilt numaraları (U-Net için 9351 vb.) | D1, D2, D6, C8 | Crossref kaydında yok; bilinmiyor bırakıldı. |
| Kaliper olduğu tespit edilen BUS-BRA görüntülerinin sayısı | — | BFG notlarındaki tespit; nicel sayım yok. Kendi verimizde ölçülmeli. |

## 7. Tam metni gereken makaleler

Sıralama, makalemize etkisine göre yapıldı (en önemli ilk).

1. ✅ **Okundu (2026-12-08):** **A1 — Gómez-Flores vd. (2024), BUS-BRA veri seti makalesi** — DOI 10.1002/mp.16812. Resmi temel sayılar (DeepLabV3+ R18/R50 Dice/IoU; ResNet18/50 AUC/accuracy/sens/spec; BI-RADS 2–5 sonuçları) ve tablo yerleri burada. Ayrıca anotasyon protokolü, cihaz dağılımının makaledeki ifadesi ve `valid_k` sütunlarının tanımı. "Resmi" kıyas noktamız budur; Wiley kurumsal erişimiyle PDF alınmalı.
2. ✅ **Okundu (2026-12-08):** **A3 — Ramollari vd. (2026)** — DOI 10.3390/a19111011. Açık erişimli ama Tablo 4 ve Tablo S5 çıkarılamadı: resmi foldlarda accuracy, sensitivity, specificity, F1. Ayrıca §5.7 sınırlılıklar. Sınıflandırma kıyas çapamızın eksik metrikleri.
3. ✅ **Okundu (2026-12-08):** **C25 — Gómez Flores, Pereira & Infantosi (2015), *Pattern Recognition*** — DOI 10.1016/j.patcog.2014.06.006. BUS-BRA yazar grubunun morfoloji + doku öznitelik değerlendirmesi ve seçimi; öznitelik çıkarımı ve seçimi aşamalarımız için muhtemelen merkezi.
4. ✅ **Okundu (2026-12-08):** **A16 — Kinalioglu (2026)** — DOI 10.1088/1873-4030/aeb029. Cihaz bazında AUC/accuracy değerleri ve Toshiba bulgusunun ayrıntıları (cihaz alt grup analizimiz).
5. **A19 — Hebboul vd. (2026)** — DOI 10.1109/PAIS69842.2026.11605242. Meme US'de görüntü ile hasta düzeyi bölme arasındaki şişmenin büyüklüğü ve BUS-BRA'ya özgü sayılar (Bölüm 4, madde 2).
6. **A8 — Cao Minh vd. (2026), Swin-DeepLabV3** — DOI 10.1109/ACCESS.2026.3722618. Resmi foldların kullanılıp kullanılmadığı ve DeepLabV3+ / U-Net temel tabloları.
7. **A9 — Jiang vd. (2026), LKCAU-Net** — DOI 10.1177/01617346261463796. Bölme protokolü ve Dice/Jaccard tutarsızlığının açıklaması.
8. **C21 — Shan vd. (2016)** — DOI 10.1016/j.ultrasmedbio.2015.11.016. Aday öznitelik setinde posterior akustik özniteliklerin olup olmadığı, seçilen öznitelikler, seçimin iç içeliği.
9. **C11 — Gómez, Pereira & Infantosi (2012)** — DOI 10.1109/TMI.2012.2206398. CV protokolü ve mRMR'nin CV içinde mi uygulandığı.
10. **C12 — Gómez-Flores & Hernández-López (2020)** — DOI 10.1016/j.cmpb.2019.105173. Convexity tanımı (solidity ile eşdeğer mi) ve protokol.
11. **A7 — Zhou & Sumi (2025), TRAM-UNet** — DOI 10.1109/EMBC58623.2025.11253082. Protokol, IoU ve HD95.
12. **A17 — Trang vd. (2024)** — DOI 10.1109/ACCESS.2024.3488188. %98.40'ın hangi bölmeyle elde edildiği (sızıntı şüphesinin doğrulanması).
13. **C7 — Bunnell vd. (2024), BUSClean** — DOI 10.1371/journal.pone.0315434 (açık erişim). Dış veri setinin BUS-BRA olup olmadığı ve kaliper dedektörünün BUS-BRA'daki performansı.
14. **E10 — Aumente-Maestro vd. (2025)** — DOI 10.1016/j.cmpb.2024.108540. Mutlak segmentasyon ve sınıflandırma değerleri, kopya sayısı.
15. **E8 — Zhou vd. (2021)** — DOI 10.1016/j.media.2020.101918. **E9 — Zhang vd. (2021)** — DOI 10.1007/s11548-021-02445-7. Çok görevli modellerin mutlak değerleri ve veri seti adı (E9).
16. **A10 — Lee vd. (2026), DAUS-Net** — DOI 10.1177/01617346251388454. Kaynak veri setleri, IoU ve HD95.
17. **A20 — Pang vd. (2025), B3CD** — DOI 10.1109/ICME59968.2025.11208978. BUS-BRA'da sayılar ve protokol.
18. **D14 — Ning vd. (2022), SMU-Net** — DOI 10.1109/TMI.2021.3116087; **D15 — Chen vd. (2023), AAU-Net** — DOI 10.1109/TMI.2022.3226268. BUSI ve Dataset B Dice/IoU değerleri ve protokoller.
19. **A11 — Al-Hejri vd. (2026)** — DOI 10.1038/s41598-026-68828-5. BUS-BRA'ya ayrılabilir sonuç olup olmadığı.
20. **G1 — Bray vd. (2024)** — DOI 10.3322/caac.21834. Tablo 1'deki mutlak meme kanseri sayıları.
21. **B3 — Yap vd. (2018)** — DOI 10.1109/JBHI.2017.2731873. Dataset B cihazı, hasta sayısı, etiket kaynağı.
22. **Yayımlanmış sürüm kontrolleri** (arXiv'den okundu): C8 — DOI 10.1007/978-3-031-72111-3_59; D10 — DOI 10.1109/ISBI.2019.8759329; D12 — DOI 10.1109/ISBI45749.2020.9098691; D13 — DOI 10.1016/j.media.2021.101989. Tablo değerlerinin yayımlanmış sürümle aynı olduğu teyit edilmeli.

Tam metni okunursa ana listeye girebilecek adaylar (Bölüm 6.1):

- Perales-García & Gómez-Flores (2024) — DOI 10.1109/GMEPE/PAHCE62423.2024.10534649 — ✅ okundu → A28
- Gómez-Flores, Motta & Pereira (2026) — DOI 10.1109/CCE72160.2026.11735004
- ESAM2-BLS — DOI 10.1016/j.compmedimag.2025.102654
- Diptho vd. (2026) — DOI 10.3390/ndt4030028

İlk ikisi BUS-BRA kullanıyorsa klasik hat ve ROI tartışmamız için doğrudan kıyas sağlar.

## 8. Ek tarama: BUS-BRA makalesine atıf yapanlar (OpenAlex, 2026-12-08)

**Yöntem:** A1'e (10.1002/mp.16812) atıf yapan tüm yayınlar OpenAlex API'sinden çekildi: **265 yayın**. Ham liste: [research_notes/busbra_alintilayanlar_openalex_2026-12-08.csv](research_notes/busbra_alintilayanlar_openalex_2026-12-08.csv).

**Sınırlar:** Yalnızca A1'e atıf yapan ve OpenAlex'te kayıtlı yayınları kapsar. Yalnızca Zenodo veri setine atıf yapanlar kaçmış olabilir. Değerlendirmeler özet (ya da başlık) düzeyindedir; aksi belirtilmedikçe tam metin okunmadı.

**Sonuç özeti:**
- Özetinde BUS-BRA geçen 56 yayının 22'si zaten listedeydi. Kalan 34'ü aşağıda; 2'si ana listeye eklendi (A25, A26). Hiçbiri segmentasyon hedefimizi (resmi foldlarda Dice ≈ 0.90) değiştirmiyor.
- Özeti olmayan **59 yayın** yalnızca başlıktan tarandı. Çoğu yeni derin segmentasyon/sınıflandırma mimarisi ya da genel ultrason modeli. Öznitelik/seçim açısından ilgili olabilecek 2 aday: Dong vd. 2026 (genetik programlamayla tıbbi görüntü sınıflandırma, 10.1007/s10710-026-09533-0; meme ultrasonuna özgü değil) ve Motta & Pereira 2025 (BUS-BRA'da zor örnek analizi, 10.1007/978-3-031-94934-0_63; kapalı erişim, hata analizi için isteğe bağlı).
- Anahtar kelime taramasıyla (el yapımı, doku, SVM vb.) **A24** bulundu; özetinde veri seti adı geçmediği için ilk taramada kaçmıştı. Katkı iddiamızı değiştirdi (bkz. §0.3).

| Yıl | Başlık | DOI | Değerlendirme |
|---|---|---|---|
| 2026 | USF-MAE: Ultrasound self-supervised foundation model with masked autoencoding | 10.1016/j.bspc.2026.110313 | Ultrason temel modeli (ön-eğitim havuzunda BUS-BRA). Kapsam dışı. |
| 2026 | HMSF-BUS Net: A Hierarchical Multiscale Fusion Framework for Breast Ultrasound Image Segme | 10.1109/ncc68160.2026.11479123 | Segmentasyon, konferans; özette BUS-BRA'ya özgü protokol yok. Eklenmedi. |
| 2026 | A survey on the use of vision transformer and custom-built CNN for classifying ultrasound  | 10.35219/ann-ugal-math-phys-mec.2025.2.05 | Sınıflandırma, ViT vs CNN, ACC %78; A26 Tablo 1'e göre görüntü düzeyi bölme. Düşük profilli. Eklenmedi. |
| 2026 | Lesion-Centric Latent Phenotypes from Segmentation Encoders for Breast Ultrasound Interpre | 10.64898/2026.03.06.26347800 | Preprint; BUS-BRA yalnızca dış test (AUC 0.982). Eklenmedi. |
| 2026 | Bayesian deep learning with selective inference for uncertainty-aware breast ultrasound cl | 10.1016/j.jrras.2026.102308 | BUSI'de eğitim, BUS-BRA yalnızca dış test. Eklenmedi. |
| 2026 | SE-CSAF-BUS-Net: Stage-Enhanced Cross-Scale Adaptive Fusion Network for Breast Ultrasound  | 10.1109/ncc68160.2026.11478823 | Segmentasyon, konferans; protokol özette yok. Eklenmedi. |
| 2026 | A Dual-Stage Multimodal Alignment Approach for Robust Breast Cancer Diagnosis via Visual–T | 10.3390/app16125934 | Altı veri seti havuzlanmış, görsel-metin modeli; BUS-BRA ACC 0.8741 (havuzlu). Kıyaslanamaz. |
| 2026 | Can Multimodal Decision Models Classify Breast Ultrasound Images? Benchmarking CLEF and CL | 10.48550/arxiv.2610.13675 | Görsel-dil modeli benchmark'ı; preprint. Kapsam dışı. |
| 2026 | Deep Learning for Breast Lesion Classification on Ultrasound Images: A Novel Multi-Dataset | 10.1088/1742-6596/3180/1/012014 | Dört veri seti havuzlanmış, 5-fold; BUS-BRA'ya özgü değer yok. Eklenmedi. |
| 2026 | Ensemble Ponderado de Deep Learning para Segmentação de Lesões Mamárias em Ultrassonografi | 10.5753/sbcas.2026.21356 | Segmentasyon topluluğu; BUS-BRA Dice 0.9317 / IoU 0.8562 (özet). Protokol özette yok; resmi fold tavanının (0.91) üstünde → kıyaslanamaz. Tam metin indirilemedi. |
| 2026 | AGU-Net: An Attention and Gating-aided U-Net Model for Breast Ultrasound Lesion Segmentati | 10.1109/meco70748.2026.11579117 | AGU-Net; BUS-BRA Dice 0.7920. Protokol özette yok. Eklenmedi. |
| 2026 | BoostCNN: Deep Learning AdaBoost-based Method for Easy and Difficult Nodule Classification | 10.1016/j.ultrasmedbio.2026.07.004 | **Eklendi → A25** (BUS-BRA yazar grubu; ACC 88.38, GA ile). |
| 2026 | DWX-Net: A Daubechies Wavelet-enhanced Xception Network for Breast Ultrasound Lesion Class | 10.1109/gcon69192.2026.11648673 | Sınıflandırma, konferans; özette sayı yok. Eklenmedi. |
| 2026 | Uncertainty-Calibrated Test-Time Adaptation for Cross-Dataset Breast Ultrasound Segmentati | 10.1109/icaiia70172.2026.11691797 | Veri setleri arası test-anı adaptasyonu (segmentasyon). Kapsam dışı. |
| 2026 | Frequency response compensation to optimize pretrained deep learning models in lung nodule | 10.3389/frai.2026.1934912 | Asıl konu akciğer nodülü; BUS-BRA yan deney. Kapsam dışı. |
| 2026 | CLC-YOLO: A Compact Channel-Gated Prototype Network for Real-Time Leakage-Aware Breast Ult | 10.48550/arxiv.2609.31702 | Preprint; BUS-BRA'da hasta ayrık dış test + ayrı iç validation (protokol örneği). Mutlak Dice özette yok. Eklenmedi. |
| 2026 | Systematic Evaluation of Data Augmentation Strategies for Ordinal BI-RADS Classification i | 10.1007/978-3-032-42348-1_13 | BI-RADS sıralı sınıflandırma (BI-RADS hedef). Kural 4 nedeniyle kapsam dışı. |
| 2026 | Private Medical Image Segmentation on a Single Untrusted Server: A Homomorphic Encryption- | 10.5281/zenodo.23771402 | Şifreli segmentasyon (gizlilik). Kapsam dışı. |
| 2026 | Uncertainty-Guided Steering Vector Test-Time Adaptation for the Classification of Breast U | 10.1177/01617346261495108 | Test-anı adaptasyonu; BUS-BRA hedef alan. Kapsam dışı. |
| 2026 | Development and Evaluation of a Transformer-Based Multi-Scale Feature Model for the Classi | 10.1177/01617346261501087 | Çok merkezli özel veri, 5-fold AUC 0.9212; BUS-BRA yalnızca dış kohort, BUS-BRA'ya özgü değer özette yok. Eklenmedi. |
| 2026 | Comparative Study of Meta-Transfer Learning for Few-Shot Breast Ultrasound | 10.1109/icaira72375.2026.11768833 | Az örnekli (few-shot) öğrenme. Kapsam dışı. |
| 2026 | A Decoder-Free Soft-Token Segmenter for Point-of-Care Breast Ultrasound | 10.21203/rs.3.rs-11559512/v1 | Segmentasyon, preprint. Eklenmedi. |
| 2026 | Synthetic vs. Real Patient Pairing in Multi-Modal Breast Cancer Detection: A Seven-Configu | 10.1016/j.procs.2026.10.502 | Görüntü + BUS-BRA 'klinik öznitelikleri' füzyonu, AUC 0.985. bus_data.csv'de BI-RADS ve Histology sütunları var → sızıntı riski (özetten doğrulanamadı). Kıyaslanamaz. |
| 2026 | Hybrid Deep Feature Learning for Benign–Malignant Breast Lesion Classification in Ultrasou | 10.59256/ijrtmr.20260606009 | **Eklendi → A26** (hasta düzeyi tek bölme, AUC 0.953). |
| 2026 | \textsc{PRCA-Net}: A Physics-Restored Cross-Attention Network for Breast Ultrasound Lesion | 10.48550/arxiv.2611.39684 | Segmentasyon, preprint. Eklenmedi. |
| 2026 | Does Image Disagreement Help Decide Which Breast Ultrasound Predictions to Defer? | 10.48550/arxiv.2611.38027 | Preprint; hasta ayrık iç içe bölme ile seçici tahmin. Kapsam dışı. |
| 2025 | A Fully Transformer-Based Multimodal Framework for Explainable Breast Cancer Image Segment | 10.1109/iccvdm66874.2025.11290557 | Klinik metin girdili segmentasyon, Dice 0.90. Ek girdi kullandığı için kıyaslanamaz. |
| 2025 | Lightweight U-Net for Breast Ultrasound Image Segmentation | 10.21203/rs.3.rs-6768159/v1 | Hafif U-Net, BUS-BRA Dice 0.8888; preprint, protokol özette yok. |
| 2025 | A Fully Transformer Based Multimodal Framework for Explainable Cancer Image Segmentation U | 10.48550/arxiv.2508.13796 | Yukarıdaki klinik metinli çalışmanın arXiv sürümü; Dice %99 diyor (konferans sürümü %90) → tutarsız. Kullanılmaz. |
| 2025 | Federated Breast Cancer Detection Enhanced by Synthetic Ultrasound Image Augmentation | 10.48550/arxiv.2506.23334 | Federe öğrenme + sentetik veri, preprint. Kapsam dışı. |
| 2025 | FuseMix-BEAM: A Stage-Enhanced Feature Fusion Framework for Breast Ultrasound Image Segmen | 10.1109/indicon68490.2025.11392912 | Üç veri seti; Dice 0.9168'in hangi veri setine ait olduğu özette belirsiz. Eklenmedi. |
| 2025 | BUSTR: Descriptor-Aware Vision-Language Learning for Breast Ultrasound Report Generation | 10.48550/arxiv.2511.20956 | Rapor üretimi (görsel-dil), preprint. Kapsam dışı. |
| 2025 | DM-UNet: a Dilated Multi-Scale and Bottleneck Attention UNet for Ultrasound Image Segmenta | 10.1109/cisp-bmei68103.2025.11259392 | Segmentasyon, konferans; özette sayı yok. Eklenmedi. |
| 2025 | Deep Learning for breast ultrasound analysis: | 10.35219/ann-ugal-math-phys-mec.2025.1.01 | Derin öğrenme genel değerlendirmesi. Kapsam dışı. |
