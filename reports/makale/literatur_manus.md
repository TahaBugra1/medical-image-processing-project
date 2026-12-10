# Literatür Taraması (Manus)

## 1. Yönetici özeti

- BUS-BRA makalesi biyopsiyle doğrulanmış sınıflar, uzman maskeleri, BI-RADS ve resmî bölmeler sunuyor. Veri makalesinin örnek deneyinde ResNet18 için AUC 0,931 ve doğruluk 0,865; segmentasyonda Jaccard/IoU 0,807 raporlanmış. Makale özeti ile yöntem bölümünde sınıf sayıları arasında küçük bir iç tutarsızlık bulunuyor. [A1]
- BUS-BRA’yı kullanan beş araştırma ve veri kümesini tanımlayan makale dahil edildi. En doğrudan BUS-BRA segmentasyon kıyası, beş katlı çapraz doğrulamada CMT-BUSNet için Dice 0,9037 ± 0,0047 ve IoU 0,8348 bildiriyor. Katlar görüntü düzeyinde ayrılmış; hasta ayrıklığı garanti edilmemiş. [A6]
- BUS-BRA sınıflandırma çalışmasında, lezyon ve çevre dokuyu kullanan transfer öğrenmesiyle AUC 0,994’e kadar raporlanıyor; ancak bölme görüntü düzeyinde ve BUS-BRA için hasta-bağımsız bölme doğrulanmıyor. [A2]
- 2026 tarihli yeni çalışmalar BUS-BRA’yı çok-veri-kümeli dış değerlendirmede veya birleşik eğitimde kullanıyor. Bazılarında sonuçlar BUS-BRA’ya özel ayrıştırılmadığından bu değerler tek başına BUS-BRA kıyas tablosunda doğrudan karşılaştırılmamalı. [A3] [A4] [A5]
- Meme-US segmentasyonunda U-Net ailesi, dikkat mekanizmaları ve DeepLabV3+ öne çıkıyor. BUSI ve UDIAT üzerindeki çalışmaların performansı, veri bölmesi ve ölçüm birimi farklı olduğundan BUS-BRA sonuçlarına doğrudan eşdeğer değildir. [D1] [D2] [D3] [D4] [D5] [D6]
- En önemli metodolojik risk, görüntü düzeyindeki rastgele bölmelerde aynı hastaya ait görüntülerin eğitim ve test taraflarına dağılabilmesidir. BUS-BRA’da CMT-BUSNet makalesi katların yalnız görüntü düzeyinde ayrık olduğunu açıkça bildiriyor; diğer çalışmaların bir kısmında hasta düzeyi belirtilmemiş. [A2] [A4] [A6]
- Derleme kaynakları, derin öğrenme performansının klinik iş akışında insan okuyucuların yerini aldığını ya da desteklediğini kanıtlamanın henüz sınırlı olduğunu; dış doğrulama ve okuyucu karşılaştırmalarının önemini vurguluyor. [F2] [F3]

## 2. Kaynaklar

### A. BUS-BRA

#### [A1] BUS-BRA veri kümesi ve başlangıç kıyaslaması
- **APA 7 künyesi:** Gómez-Flores, W., Gregorio-Calas, M. J., & Coelho de Albuquerque Pereira, W. (2024). BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems. *Medical Physics, 51*(4), 3110–3123.
- **DOI:** 10.1002/mp.16812
- **Tür:** Hakemli dergi veri makalesi; ilk çevrimiçi yayın 2023, dergi sayısı 2024.
- **Veri seti(leri):** BUS-BRA; 1.064 kadın hasta, 1.875 görüntü, dört cihaz, histopatolojik benign/malign etiket, BI-RADS 2–5 ve uzman maskeleri. Açık veri deposu (izin verilen veri seti bağlantısı): https://doi.org/10.5281/zenodo.8231412
- **Görev:** Veri kümesi tanımı; örnek segmentasyon ve benign/malign sınıflandırma.
- **Yöntem (2–3 cümle):** Segmentasyonda ResNet18/50 omurgalı DeepLabV3+; sınıflandırmada ImageNet ön-eğitimli ResNet18/50 ve transfer öğrenmesi. Makale resmî beş ve on katlı bölmeler sağlıyor.
- **Sonuçlar:** Tablo 2, son satır: IoU/Jaccard ResNet18 0,807 ± 0,130, ResNet50 0,812 ± 0,117. Tablo 3: ResNet18 doğruluk 0,865, duyarlılık 0,859, özgüllük 0,868, AUC 0,931; ResNet50 sırasıyla 0,859, 0,808, 0,883 ve 0,920.
- **Değerlendirme protokolü:** Resmî 5- ve 10-fold bölmeler; makalenin örnek deneyleri 5-fold. Eğitim verisi ayrıca %80/%20 eğitim/doğrulama olarak ayrılmış.
- **Hasta düzeyi:** Evet; makale “case-level” bölmeyi ve aynı hastanın görünümlerinin farklı kümelere dağılmamasını açıklıyor.
- **Bizim projeyle ilişkisi:** Ana veri kümesi referansı; segmentasyon, sınıflandırma, hasta-temelli protokol ve karşılaştırma tablosu için Giriş, Veri Seti ve Yöntem bölümlerinde atıf.
- **Eksikliği / sınırlılığı:** BI-RADS 1 olguları yoktur; maskeler/BI-RADS tek uzman bağımlılığı taşır. Özet ile yöntem bölümündeki benign/malign sayıları farklıdır (özet 722/342; metin 725/345); makale içi bu fark not edilmelidir.

#### [A2] Lezyon içi ve çevre dokuyla BUS-BRA sınıflandırması
- **APA 7 künyesi:** Anghelache Nastase, I.-N., Moldovanu, S., Biswas, K. C., & Moraru, L. (2024). Role of inter- and extra-lesion tissue, transfer learning, and fine-tuning in the robust classification of breast lesions. *Scientific Reports, 14*(1), Article 22754.
- **DOI:** 10.1038/s41598-024-74316-5
- **Tür:** Hakemli dergi araştırma makalesi.
- **Veri seti(leri):** BUS-BRA (1.875 görüntü/1.064 hasta) ve BUSI (normal sınıfı çıkarılmış benign/malign görüntüler).
- **Görev:** Benign/malign sınıflandırma; BUS-BRA’da eğitim/test ve BUSI’de veri kümeleri arası değerlendirme.
- **Yöntem (2–3 cümle):** Maskelerle lezyon ROI’si çıkarılmış; lezyon içi ve çevresi için erozyon/dilasyon görünümleri oluşturulmuş. MobileNetV2, VGG16 ve EfficientNetB7 transfer öğrenmesi ve ince ayarla karşılaştırılmış.
- **Sonuçlar:** Results/Şekil 1’de BUSI doğruluğu MobileNetV2 0,941, VGG16 0,931, EfficientNet-B7 0,959 olarak veriliyor; ilgili cümlede görüntü varyantı açık değil. Results/Şekil 4: BUS-BRA dilate-girdi AUC’si VGG16 0,954, EfficientNet-B7 0,994; BUSI AUC’si bu iki ağda 1,00.
- **Değerlendirme protokolü:** BUS-BRA görüntülerinin %70’i eğitim, %30’u test; BUSI görülmemiş veri kümesi olarak test edilmiş. Hasta gruplaması raporlanmamış.
- **Hasta düzeyi:** Hayır; makale BUS-BRA’yı görüntü düzeyinde rastgele böldüğünü bildiriyor. BUSI hasta düzeyi belirtilmemiş.
- **Bizim projeyle ilişkisi:** ROI kırpma, morfolojik ön işleme ve transfer öğrenmesi/sınıflandırma aşamalarına doğrudan dayanak; BUS-BRA kıyaslamasında bölme türü özellikle belirtilmeli.
- **Eksikliği / sınırlılığı:** Hasta düzeyinde ayrım doğrulanmamıştır; görüntü sızıntısı riski vardır. BUSI test/ince ayar akışının bağımsızlığı ve bazı doğrulukların hangi giriş varyantına ait olduğu tam açıklanmamıştır.

#### [A3] BUS-BRA dahil veri kümeleri arasında sızıntı farkındalıklı kıyas
- **APA 7 künyesi:** Wang, L. (2026). Breast ultrasound AI under dataset shift: A patient-leakage-aware benchmark. *Diagnostics, 16*(10), Article 1537.
- **DOI:** 10.3390/diagnostics16101537
- **Tür:** Hakemli dergi araştırma makalesi.
- **Veri seti(leri):** BUSI, BUS-UCLM, BUS-BRA ve BrEaST.
- **Görev:** Benign/malign sınıflandırma; veri kümeleri arası dış test, ROI/tam görüntü girdisi ve kalibrasyon analizi.
- **Yöntem (2–3 cümle):** EfficientNet-B0 CNN ve ViT-B/16; hasta kimlikleri korunarak iç 70/10/20 bölme ve farklı veri kümesinde dış test. Beş rastgele seed, ROI kırpma, kalibrasyon ve XAI analizleri uygulanmış.
- **Sonuçlar:** Abstract ve sonuç grafiklerinde tüm senaryoların ortalaması: iç test AUROC 0,801, dış test 0,719; dengeli doğruluk 0,723’ten 0,635’e düşüyor. ROI girdisiyle dış ortalama AUROC 0,805’e yükseliyor. Bu sayılar BUS-BRA’ya özel değildir.
- **Değerlendirme protokolü:** İç değerlendirme hasta düzeyinde %70/%10/%20; veri kümeleri arası testte kaynak veri hasta düzeyinde %85/%15, hedef veri kümesinin tüm uygun lezyon görüntüleri dış test.
- **Hasta düzeyi:** Evet; aynı veri kümesindeki aynı hastanın örnekleri bölümler arasında tutulmuyor. Farklı veri kümeleri arasında ortak hasta kimliği olmadığından çapraz-küme yinelenmesi tamamen dışlanamıyor.
- **Bizim projeyle ilişkisi:** Dış doğrulama, hasta sızıntısı kontrolü, kalibrasyon ve ROI/tam görüntü seçimini gerekçelendirmek için güncel kaynak; Giriş ve Değerlendirme Protokolü’nde atıf.
- **Eksikliği / sınırlılığı:** Özetlenen ortalama metrikler tek bir BUS-BRA model sonucu değildir. Yazarlar ayrıca yinelenen/çok benzer görüntüler için ayrı tarama yapılmadığını ve farklı açık veri kümelerinde aynı kişinin bulunma riskinin bütünüyle giderilemediğini belirtiyor.

#### [A4] BUS-BRA içeren SAM tabanlı çok görevli ön baskı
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

#### [A5] TEBD-Net: BUS-BRA segmentasyonunda doku-eko-sınır ayrıştırma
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

#### [A6] CMT-BUSNet: BUS-BRA üzerinde açıklanabilir segmentasyon
- **APA 7 künyesi:** Kutlu, H., & Çolak, C. (2026). CMT-BUSNet: Adaptive fusion-based triple-branch hybrid architecture for explainable breast ultrasound tumor segmentation. *Diagnostics, 16*(8), Article 1203.
- **DOI:** 10.3390/diagnostics16081203
- **Tür:** Hakemli dergi araştırma makalesi.
- **Veri seti(leri):** BUS-BRA (1.875 görüntü/1.064 hasta) ve harici BUSI (647 görüntü).
- **Görev:** Lezyon segmentasyonu; ayrıca BUSI üzerinde dış aktarım testi.
- **Yöntem (2–3 cümle):** CNN, Mamba ve Transformer dallarını adaptif birleştiren hiyerarşik encoder, yoğun iç içe decoder ve sınır farkındalıklı kayıp. Dokuz mimari karşılaştırılmış; nnU-Net v2 farklı varsayılan eğitim protokolüyle ek kıyaslanmış.
- **Sonuçlar:** BUS-BRA Tablo 3: CMT-BUSNet Dice 0,9037 ± 0,0047; IoU 0,8348; boundary IoU 0,6108; duyarlılık 0,9243, kesinlik 0,8996, özgüllük 0,9905. BUSI sıfır-atış Dice 0,6709 (Abstract).
- **Değerlendirme protokolü:** BUS-BRA resmî 5-fold; metrikler fold ortalaması ± SS. BUSI, yeniden eğitim/ince ayar olmaksızın dış test.
- **Hasta düzeyi:** Hayır; yazarlar BUS-BRA fold’larının görüntü düzeyinde ayrık olduğunu, hasta düzeyinde ayrıklığın garanti edilmediğini açıkça söylüyor.
- **Bizim projeyle ilişkisi:** Şu anki seçkide BUS-BRA segmentasyonu için en doğrudan güncel karşılaştırıcılardan biri; aynı tabloda U-Net, U-Net++, DeepLabV3+ ve Attention U-Net sonuçları da var.
- **Eksikliği / sınırlılığı:** Görüntü düzeyi bölme hasta sızıntısı riskini ortadan kaldırmıyor. nnU-Net’in eğitim protokolü diğer ağlardan farklı; doğrudan adil sıralama yapılırken bu ayrım belirtilmeli. Çok merkezli doğrulama gerektiği yazarlarca vurgulanıyor.

### B. Diğer meme ultrasonu veri setleri

#### [B1] BUSI veri kümesi makalesi
- **APA 7 künyesi:** Al-Dhabyani, W., Gomaa, M., Khaled, H., & Fahmy, A. (2020). Dataset of breast ultrasound images. *Data in Brief, 28*, 104863.
- **DOI:** 10.1016/j.dib.2019.104863
- **Tür:** Hakemli veri makalesi.
- **Veri seti(leri):** BUSI; 600 kadın hastadan 780 görüntü (487 benign, 210 malign, 133 normal) ve maskeler. Veri seti bağlantısı: https://scholar.cu.edu.eg/?q=afahmy/pages/dataset
- **Görev:** Veri kümesi tanımı; bu makalede model başarım deneyi yok.
- **Yöntem (2–3 cümle):** Görüntüler Baheya Hastanesi’nde 2018’de iki LOGIQ ultrason sistemiyle toplanmış; uzmanlar görüntüleri gözden geçirip sınıflamış ve maskeleri düzenlemiş.
- **Sonuçlar:** Model metriği yok; makale veri sayıları ve sınıf dağılımı bildiriyor (Tablo 1).
- **Değerlendirme protokolü:** Train/test veya çapraz doğrulama yok.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** BUS-BRA’yı BUSI ile kıyaslamak ve dış veri seti seçimini tanıtmak için Giriş/Veri Setleri bölümünde atıf.
- **Eksikliği / sınırlılığı:** Tek merkezli veri tanımıdır; bağımsız CAD performansı veya genellenebilirlik kanıtı sunmaz.

#### [B2] UDIAT ve uçtan uca segmentasyon çalışması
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

#### [B3] UDIAT’ta seçici çekirdekli U-Net
- **APA 7 künyesi:** Byra, M., Jarosik, P., Szubert, A., Galperin, M., Ojeda-Fournier, H., Olson, L., O’Boyle, M., Comstock, C., & André, M. (2020). Breast mass segmentation in ultrasound with selective kernel U-Net convolutional neural network. *Biomedical Signal Processing and Control, 61*, 102027.
- **DOI:** 10.1016/j.bspc.2020.102027
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** Kurum içi 882 görüntü ve harici UDIAT (163), OASBUD (100), BUSI (630 görüntü); UDIAT sonuçları ayrıca raporlanıyor.
- **Görev:** Kitle segmentasyonu.
- **Yöntem (2–3 cümle):** Standart U-Net’teki blokları farklı ölçekli evrişimleri birleştiren selective-kernel bloklarıyla değiştiriyor; standart U-Net karşılaştırıcı.
- **Sonuçlar:** Tablo 2: UDIAT ortalama Dice ince ayarsız 0,780, UDIAT üzerinde ince ayardan sonra 0,791. Kurum içi Tablo 1’de SK-U-Net Dice 0,826, doğruluk 0,979, AUC 0,958.
- **Değerlendirme protokolü:** Kurum içi 632/100/150 train/validation/test. Harici veri kümeleri ilk olarak dış test; ayrıca her harici küme kendi içinde %50/%50 ayrılıp 10 epoch ince ayar ve karşılıklı tekrar yapılmış.
- **Hasta düzeyi:** Belirtilmemiş; hasta bazlı bölme doğrulanamıyor.
- **Bizim projeyle ilişkisi:** U-Net tabanlı segmentasyon, dış veri seti ve alan uyarlaması/ince ayar karşılaştırması için uygundur.
- **Eksikliği / sınırlılığı:** Farklı anotatörler, uyum ölçümü yok, dış veri kümelerinde ince ayar protokolü dış test kıyasından ayrılmalı.

### C. Klasik CAD, görüntü işleme ve özellik seçimi

#### [C1] SRAD temel yöntemi
- **APA 7 künyesi:** Yu, Y., & Acton, S. T. (2002). Speckle reducing anisotropic diffusion. *IEEE Transactions on Image Processing, 11*(11), 1260–1270.
- **DOI:** 10.1109/TIP.2002.804276
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** Sentetik karotis ultrasonu, gerçek karotis ultrasonu ve SAR; meme US verisi yok.
- **Görev:** Speckle azaltma ve kenar koruma.
- **Yöntem (2–3 cümle):** Yerel gradyan/Laplasyen bilgisine dayalı kenara duyarlı anizotropik difüzyon. Lee/Frost ve klasik difüzyonla karşılaştırılmış.
- **Sonuçlar:** Makale kendi özetinde sayısal bir BUS metriği raporlamıyor; sentetik karotis görüntülerinde ortalama koruma, varyans azaltma ve kenar koruma ölçütleri kullanılıyor (Tablo II–III).
- **Değerlendirme protokolü:** Sentetik görüntülerde üç bölgenin karşılaştırması; gerçek örnekler nitel. Train/test protokolü yok.
- **Hasta düzeyi:** Belirtilmemiş/uygulanamaz.
- **Bizim projeyle ilişkisi:** Ön işlemde speckle azaltma için yöntem temeli; meme görüntülerindeki etkisi ayrıca deneysel doğrulanmalı.
- **Eksikliği / sınırlılığı:** Meme ultrasonu veya klinik CAD doğrulaması içermez.

#### [C2] Meme ultrasonunda doku-güdümlü despeckling
- **APA 7 künyesi:** Gómez Flores, W., Pereira, W. C. de A., & Infantosi, A. F. C. (2014). Breast ultrasound despeckling using anisotropic diffusion guided by texture descriptors. *Ultrasound in Medicine & Biology, 40*(11), 2609–2621.
- **DOI:** 10.1016/j.ultrasmedbio.2014.06.005
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** 900 sentetik ve 50 gerçek meme sonografisi.
- **Görev:** Benek azaltırken sınır/doku koruma.
- **Yöntem (2–3 cümle):** 2B Log-Gabor yanıtlarını iletim katsayısına katan ADLG; CADF, SRAD, TOAD ve ISFAD ile kıyaslanmış.
- **Sonuçlar:** Abstract medyan Pratt figure of merit: ADLG 0,83; CADF 0,40; SRAD 0,39; TOAD 0,51; ISFAD 0,59. Gerçek sonografilerde ortalama radyal uzaklık ADLG 4,19 px; diğer yöntemler 5,88–6,43 px. Tablo numarası yayıncı özetinde verilmemiş.
- **Değerlendirme protokolü:** Sentetik/gerçek görüntülerde sınır koruma; model bölmesi yok.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** Speckle azaltma ve lezyon sınırını koruyan ön işlem seçimini gerekçelendirir.
- **Eksikliği / sınırlılığı:** Sınıflandırma/segmentasyon başarısına etkisi test edilmemiş; gerçek kohort ve hasta sayısı özette açıklanmıyor.

#### [C3] BI-RADS tabanlı klasik CAD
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

#### [C4] Otomatik morfoloji segmentasyonu ve SVM
- **APA 7 künyesi:** Chang, R.-F., Wu, W.-J., Moon, W. K., & Chen, D.-R. (2005). Automatic ultrasound segmentation and morphology based diagnosis of solid breast tumors. *Breast Cancer Research and Treatment, 89*(2), 179–185.
- **DOI:** 10.1007/s10549-004-2043-z
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** 210 patolojiyle doğrulanmış görüntü (120 benign, 90 malign), hasta başına bir görüntü.
- **Görev:** Tümör segmentasyonu ve benign/malign sınıflandırma.
- **Yöntem (2–3 cümle):** Level set segmentasyonu, altı morfolojik özellik ve SVM.
- **Sonuçlar:** Abstract: doğruluk %90,95; duyarlılık %88,89; özgüllük %92,5; PPV %89,89; NPV %91,74.
- **Değerlendirme protokolü:** Özette train/test bölmesi veya çapraz doğrulama belirtilmiyor.
- **Hasta düzeyi:** Belirtilmemiş; veri hasta başına tek görüntü içeriyor.
- **Bizim projeyle ilişkisi:** Klasik segmentasyon→morfoloji→SVM hattına tarihsel karşılaştırma sağlar.
- **Eksikliği / sınırlılığı:** Bölme ve dış test açıklanmamış; tek sistem/tek dönem kohortu.

#### [C5] LASSO radyomik özellikleriyle malignite tahmini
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

#### [C6] mRMR özellik seçiminin temel makalesi
- **APA 7 künyesi:** Peng, H., Long, F., & Ding, C. (2005). Feature selection based on mutual information criteria of max-dependency, max-relevance, and min-redundancy. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 27*(8), 1226–1238.
- **DOI:** 10.1109/TPAMI.2005.159
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** El yazısı rakamlar, aritmi, NCI kanser hücre hatları ve lenfoma dokusu; meme ultrasonu yok.
- **Görev:** Karşılıklı bilgiyle özellik seçimi.
- **Yöntem (2–3 cümle):** Max-dependency ölçütünün artımlı seçime uygun mRMR biçimini türetiyor; mRMR’yi wrapper yöntemleriyle birleştiren iki aşamalı seçim öneriyor.
- **Sonuçlar:** Üç sınıflandırıcı ve dört veri kümesinde yöntem karşılaştırması; BUS/US CAD metriği yok.
- **Değerlendirme protokolü:** Makale dört veri kümesi üzerinde sınıflandırma karşılaştırması yapıyor; BUS için protokol uygulanamaz.
- **Hasta düzeyi:** Belirtilmemiş/uygulanamaz.
- **Bizim projeyle ilişkisi:** GLCM, LBP ve CNN özniteliklerinden sınırlı alt küme seçmek için mRMR’nin kuramsal temel atfı.
- **Eksikliği / sınırlılığı:** Meme görüntüleme veya klinik doğrulama çalışması değildir.

#### [C7] LASSO’nun temel makalesi
- **APA 7 künyesi:** Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. *Journal of the Royal Statistical Society: Series B (Methodological), 58*(1), 267–288.
- **DOI:** 10.1111/j.2517-6161.1996.tb02080.x
- **Tür:** Hakemli yöntem makalesi.
- **Veri seti(leri):** Doğrusal model simülasyonları; meme ultrasonu verisi yok.
- **Görev:** Düzenlileştirme ve değişken seçimi.
- **Yöntem (2–3 cümle):** Mutlak katsayılar toplamına ceza kısıtı ekleyerek katsayıları sıfıra indirebilen doğrusal model yaklaşımını tanımlıyor.
- **Sonuçlar:** Makale yöntem ve simülasyon özelliklerini tartışıyor; BUS performans metriği yok.
- **Değerlendirme protokolü:** Yöntemsel simülasyon; görüntü sınıflandırma bölmesi uygulanamaz.
- **Hasta düzeyi:** Belirtilmemiş/uygulanamaz.
- **Bizim projeyle ilişkisi:** Radyomik ve el yapımı özelliklerde görece az sayıda seçilebilir değişken için temel yöntem atfı.
- **Eksikliği / sınırlılığı:** Klinik BUS verisi veya doğrudan kıyas yok.

#### [C8] RFE (recursive feature elimination) temel makalesi
- **APA 7 künyesi:** Guyon, I., Weston, J., Barnhill, S., & Vapnik, V. (2002). Gene selection for cancer classification using support vector machines. *Machine Learning, 46*, 389–422.
- **DOI:** 10.1023/A:1012487302797
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** Kanser/normal DNA mikroarray gen ifade verisi; meme ultrasonu değil.
- **Görev:** SVM tabanlı tekrarlamalı özellik eleme ile gen seçimi ve kanser sınıflandırma.
- **Yöntem (2–3 cümle):** RFE, ağırlıkları düşük özellikleri yinelemeli olarak çıkarıp daha küçük/ayırt edici alt kümeler seçiyor.
- **Sonuçlar:** Abstract: lösemide iki gen ile leave-one-out hata sıfır; kolon kanserinde dört gen ile doğruluk %98. BUS görüntü metriği yok.
- **Değerlendirme protokolü:** Makale mikroarray sınıflandırmasını ve leave-one-out değerlendirmeyi bildiriyor; BUS protokolü uygulanamaz.
- **Hasta düzeyi:** Belirtilmemiş/uygulanamaz.
- **Bizim projeyle ilişkisi:** RFE karşılaştırıcısının kuramsal/algoritmik kaynağı; meme-US sonuç kanıtı olarak sunulmamalı.
- **Eksikliği / sınırlılığı:** Veri türü gen ifade mikroarray’idir; görüntü tabanlı CAD değil.

### D. Derin segmentasyon

#### [D1] U-Net temel mimarisi
- **APA 7 künyesi:** Ronneberger, O., Fischer, P., & Brox, T. (2015). U-Net: Convolutional networks for biomedical image segmentation. In N. Navab, J. Hornegger, W. M. Wells, & A. F. Frangi (Eds.), *Medical image computing and computer-assisted intervention—MICCAI 2015* (pp. 234–241). Springer.
- **DOI:** 10.1007/978-3-319-24574-4_28
- **Tür:** Hakemli konferans bildirisi/kitap bölümü.
- **Veri seti(leri):** Elektron mikroskopisi ve hücre mikroskopisi; BUS yok.
- **Görev:** Biyomedikal piksel düzeyinde segmentasyon.
- **Yöntem (2–3 cümle):** Simetrik encoder-decoder ve skip bağlantıları; az anotasyon için deformasyon artırımı.
- **Sonuçlar:** Tablo 1: warping error 0,000353, Rand error 0,0382, pixel error 0,0611; Tablo 2 hücre segmentasyonu IoU: PhC-U373 0,9203, DIC-HeLa 0,7756.
- **Değerlendirme protokolü:** Challenge test değerlendirmeleri; EM’de 30 anotasyonlu eğitim görüntüsü.
- **Hasta düzeyi:** Uygulanamaz; klinik hasta verisi yok.
- **Bizim projeyle ilişkisi:** U-Net segmentasyon temelinin mimari atfı; BUS performansı yerine yöntem arka planı.
- **Eksikliği / sınırlılığı:** Meme US verisi/klinik sonuç yok.

#### [D2] U-Net++
- **APA 7 künyesi:** Zhou, Z., Rahman Siddiquee, M. M., Tajbakhsh, N., & Liang, J. (2018). UNet++: A nested U-Net architecture for medical image segmentation. In D. Stoyanov, Z. Taylor, G. Carneiro, T. Syeda-Mahmood, A. Martel, L. Maier-Hein, J. M. R. S. Tavares, A. Bradley, J. P. Papa, V. Belagiannis, J. C. Nascimento, Z. Lu, S. Conjeti, M. Moradi, H. Greenspan, & A. Madabhushi (Eds.), *Deep learning in medical image analysis and multimodal learning for clinical decision support* (pp. 3–11). Springer.
- **DOI:** 10.1007/978-3-030-00889-5_1
- **Tür:** Hakemli konferans kitabı bölümü (DLMIA/ML-CDS 2018).
- **Veri seti(leri):** Hücre çekirdeği, kolon polipi, karaciğer ve akciğer nodülü; BUS yok.
- **Görev:** Çeşitli biyomedikal görüntü segmentasyonları.
- **Yöntem (2–3 cümle):** İç içe yoğun skip yolları ve derin denetimli U-Net++; U-Net ve geniş U-Net ile kıyas.
- **Sonuçlar:** Tablo 3 IoU (%), görev sırası hücre/polip/karaciğer/akciğer: derin denetimli UNet++ 92,52/32,12/82,90/77,21. Özette U-Net’e göre ortalama 3,9 puan IoU artışı.
- **Değerlendirme protokolü:** Dört veri kümesinde doğrulama izlemi ve erken durdurma; bölme oranı/kişi düzeyi belirtilmemiş.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** U-Net++ mimari temel ve segmentasyon karşılaştırıcısı.
- **Eksikliği / sınırlılığı:** Meme ultrasonu üzerinde deney yok.

#### [D3] Attention U-Net
- **APA 7 künyesi:** Oktay, O., Schlemper, J., Le Folgoc, L., Lee, M., Heinrich, M., Misawa, K., Mori, K., McDonagh, S., Hammerla, N. Y., Kainz, B., Glocker, B., & Rueckert, D. (2018). Attention U-Net: Learning where to look for the pancreas [Preprint]. *arXiv*.
- **DOI:** 10.48550/arXiv.1804.03999
- **Tür:** arXiv ön baskısı; yöntemsel olarak yüksek atıflı temel çalışma.
- **Veri seti(leri):** Pankreas abdominal BT; CT-150 ve CT-82.
- **Görev:** 3B pankreas/organ segmentasyonu.
- **Yöntem (2–3 cümle):** U-Net skip bağlantılarına öğrenilebilir attention gate ekliyor; standart U-Net ile karşılaştırılıyor.
- **Sonuçlar:** Tablo 1 CT-150’de pankreas DSC 0,840 ± 0,087 (120/30 train/test); Tablo 3 CT-82 ince ayar sonrası 0,831 ± 0,038.
- **Değerlendirme protokolü:** CT-150’de 120/30 ve 30/120 deneyleri; CT-82’de 61/21 ve ek 5-fold deney.
- **Hasta düzeyi:** Belirtilmemiş; bölmeler tarama sayılarıyla ifade edilmiş.
- **Bizim projeyle ilişkisi:** Attention U-Net mimari temelini ve dikkat kapılarının segmentasyondaki rolünü açıklar.
- **Eksikliği / sınırlılığı:** BT pankreas çalışmasıdır; meme US için doğrudan performans kanıtı değildir.

#### [D4] DeepLabV3+
- **APA 7 künyesi:** Chen, L.-C., Zhu, Y., Papandreou, G., Schroff, F., & Adam, H. (2018). Encoder-decoder with atrous separable convolution for semantic image segmentation. In V. Ferrari, M. Hebert, C. Sminchisescu, & Y. Weiss (Eds.), *Computer vision—ECCV 2018* (Lecture Notes in Computer Science, Vol. 11211, pp. 833–851). Springer.
- **DOI:** 10.1007/978-3-030-01234-2_49
- **Tür:** Hakemli ECCV 2018 kitap bölümü.
- **Veri seti(leri):** PASCAL VOC 2012 ve Cityscapes; meme US yok.
- **Görev:** Doğal sahne semantik segmentasyonu.
- **Yöntem (2–3 cümle):** Atrous Spatial Pyramid Pooling’e encoder-decoder ve atrous separable convolution ekliyor; Xception omurgası incelenmiş.
- **Sonuçlar:** Tablo 6 VOC test mIoU %89,0 (JFT ön-eğitimli) ve %87,8; Tablo 7(b) Cityscapes mIoU %82,1.
- **Değerlendirme protokolü:** VOC/Cityscapes test bölmeleri; görüntü düzeyinde veri; hasta düzeyi uygulanamaz.
- **Hasta düzeyi:** Uygulanamaz.
- **Bizim projeyle ilişkisi:** DeepLabV3+ segmentasyon mimarisinin temel kaynağı.
- **Eksikliği / sınırlılığı:** Klinik/meme görüntüsü yok. Springer ve başka yazar-kopyası sayfalarında sayfa aralığı farklı; burada Springer kaydı 833–851 kullanıldı.

#### [D5] BUSI ve UDIAT üzerinde dikkatli U-Net segmentasyonu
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

#### [D6] BUSI üzerinde dikkatli DeepLabV3+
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

#### [E1] OASBUD ve UDIAT üzerinde ortak segmentasyon-sınıflandırma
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

#### [E2] RKO-UNet segmentasyonu ve özel CNN sınıflandırması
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

#### [E3] CNN ensemble ile BUS sınıflandırması
- **APA 7 künyesi:** Moon, W. K., Lee, Y.-W., Ke, H.-H., Lee, S. H., Huang, C.-S., & Chang, R.-F. (2020). Computer-aided diagnosis of breast ultrasound images using ensemble learning from convolutional neural networks. *Computer Methods and Programs in Biomedicine, 190*, Article 105361.
- **DOI:** 10.1016/j.cmpb.2020.105361
- **Tür:** Hakemli dergi makalesi.
- **Veri seti(leri):** SNUH özel veri kümesi ve BUSI.
- **Görev:** Benign/malign tümör sınıflandırma.
- **Yöntem (2–3 cümle):** VGG-, ResNet- ve DenseNet-türevi CNN’ler; tümör ROI/şekil bilgisini birleştiren ensemble öğrenme.
- **Sonuçlar:** Abstract BUSI için doğruluk %94,62, duyarlılık %92,31, özgüllük %95,60, F1 %91,14, AUC 0,9711; SNUH AUC 0,9697.
- **Değerlendirme protokolü:** Test kümesi kullanılmış; yayıncı özetinde oran ve bölme ayrıntısı belirtilmiyor.
- **Hasta düzeyi:** Belirtilmemiş.
- **Bizim projeyle ilişkisi:** Derin sınıflandırma ve ensemble karşılaştırıcısı.
- **Eksikliği / sınırlılığı:** BUSI sınıf toplamları abstract içinde uyuşmuyor; test bölmesinin hasta-bağımsızlığı doğrulanamıyor.

#### [E4] Derin ve el yapımı özelliklerin birleştirilmesi
- **APA 7 künyesi:** Daoud, M. I., Abdel-Rahman, S., Bdair, T. M., Al-Najar, M. S., Al-Hawari, F. H., & Alazrai, R. (2020). Breast tumor classification in ultrasound images using combined deep and handcrafted features. *Sensors, 20*(23), 6838.
- **DOI:** 10.3390/s20236838
- **Tür:** Hakemli dergi araştırma makalesi.
- **Veri seti(leri):** 380 Ürdün meme-US görüntüsü ve harici UDIAT 163 görüntü.
- **Görev:** Benign/malign sınıflandırma.
- **Yöntem (2–3 cümle):** Ön-eğitimli VGG19 derin özellikleri morfoloji ve GLCM tekstür özellikleriyle birleştirilmiş; mRMR ve geriye eleme, RBF-SVM kullanılmış.
- **Sonuçlar:** Abstract, 10-fold sonuçlarında CONV özellikleri için doğruluk %94,2, duyarlılık %93,3, özgüllük %94,9; CONV+morfoloji için %96,1, %95,7, %96,3 bildiriyor. UDIAT bağımsız test sonucu bu özette sayısal verilmemiş.
- **Değerlendirme protokolü:** 380 görüntüde 10-fold; ayrıca Dataset 1’de eğitim, UDIAT Dataset 2’de dış test.
- **Hasta düzeyi:** İç bölme görüntü düzeyi tarif edilmiş; Dataset 1’de hasta başına bir görüntü, Dataset 2 split’i belirtilmemiş.
- **Bizim projeyle ilişkisi:** El yapımı morfoloji/doku ile CNN özelliklerini ve özellik seçimini birleştirmeye doğrudan dayanak.
- **Eksikliği / sınırlılığı:** UDIAT dış test protokolü sınırlı raporlanmış; hasta gruplaması belirtilmiyor.

### F. Derleme ve sistematik incelemeler

#### [F1] Klasik meme-US CAD survey’i
- **APA 7 künyesi:** Cheng, H.-D., Shan, J., Ju, W., Guo, Y., & Zhang, L. (2010). Automated breast cancer detection and classification using ultrasound images: A survey. *Pattern Recognition, 43*(1), 299–317.
- **DOI:** 10.1016/j.patcog.2009.05.012
- **Tür:** Hakemli survey/derleme.
- **Veri seti(leri):** Özgün veri kümesi yok; yayımlanmış çalışmaları derliyor.
- **Görev:** BUS görüntülerinde saptama/sınıflandırma CAD yöntemlerini gözden geçirme.
- **Yöntem (2–3 cümle):** Ön işleme, segmentasyon, özellik çıkarımı/seçimi ve sınıflandırma aşamalarıyla düzenlenmiş anlatısal tarama.
- **Sonuçlar:** Özgün model metriği yok; kamuya açık ortak benchmark eksikliği ve çalışma sonuçlarının kıyaslanabilir olmadığı vurgulanıyor.
- **Değerlendirme protokolü:** Derleme; özgün train/test yok.
- **Hasta düzeyi:** Uygulanamaz.
- **Bizim projeyle ilişkisi:** Giriş ve İlgili Çalışmalar’da CAD işlem hattı/klasik yöntem bağlamı.
- **Eksikliği / sınırlılığı:** 2010 tarihli; yeni derin öğrenme çalışmalarını kapsamıyor.

#### [F2] Meme ultrasonunda yapay zekâ mini-derlemesi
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

#### [F3] Derin öğrenmenin klinik tanı performansı sistematik incelemesi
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

#### [G1] GLOBOCAN 2022 küresel kanser yükü
- **APA 7 künyesi:** Bray, F., Laversanne, M., Sung, H., Ferlay, J., Siegel, R. L., Soerjomataram, I., & Jemal, A. (2024). Global cancer statistics 2022: GLOBOCAN estimates of incidence and mortality worldwide for 36 cancers in 185 countries. *CA: A Cancer Journal for Clinicians, 74*(3), 229–263.
- **DOI:** 10.3322/caac.21834
- **Tür:** Hakemli küresel kanser istatistikleri makalesi.
- **Veri seti(leri):** IARC GLOBOCAN 2022 ülke tahminleri.
- **Görev:** Kanser insidansı/mortalitesi ve nüfus projeksiyonları; CAD değil.
- **Yöntem (2–3 cümle):** 185 ülke/bölge ve 36 kanser türüne ilişkin IARC tahminlerinin özeti.
- **Sonuçlar:** Abstract: 2022’de yaklaşık 20 milyon yeni kanser ve 9,7 milyon ölüm; kadın meme kanseri tüm yeni olguların %11,6’sı ve kanser ölümlerinin %6,9’u.
- **Değerlendirme protokolü:** Nüfus temelli tahmin; train/test yok.
- **Hasta düzeyi:** Uygulanamaz.
- **Bizim projeyle ilişkisi:** Giriş’in ilk paragrafında hastalık yükü için atıf.
- **Eksikliği / sınırlılığı:** Ülke tahminlerinin doğruluğu ve temsiliyeti mevcut kayıtların niteliğine bağlı; ultrason/CAD kanıtı değildir.

#### [G2] Yoğun memede ek tarama ultrasonunun klinik rolü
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

## 3. BUS-BRA kıyas tablosu

Metrikler yalnızca birincil makalede raporlandığı ve bölümü/tablosu doğrulanabildiği ölçüde yazılmıştır. Boş kalan hücreler raporlanmamış veya BUS-BRA’ya özel ayrıştırılmamış değerlerdir. Sınıflandırma ve segmentasyon görevleri aynı performans kıyasına karıştırılmamalıdır.

| Kaynak | Görev | Yöntem | Protokol | Hasta düzeyi | Dice | IoU | AUC | Acc | Sens | Spec | F1 |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| A1 | Segmentasyon + sınıflandırma | DeepLabV3+ / ResNet18, ResNet50 | 5-fold, olgu düzeyi | Evet | — | 0,807 R18; 0,812 R50 | 0,931 R18; 0,920 R50 | 0,865 R18; 0,859 R50 | 0,859; 0,808 | 0,868; 0,883 | — |
| A2 | Sınıflandırma | Transfer learning; erode/dilate doku bağlamı | Görüntü düzeyi 70/30; BUSI dış test | Hayır / belirtilmemiş | — | — | BUS-BRA 0,954 VGG16; 0,994 EfficientNet-B7 (dilate) | BUS-BRA’ya özel doğruluk yok | — | — | — |
| A3 | Sınıflandırma; çok-veri-kümeli benchmark | EfficientNet-B0, ViT-B/16; ROI/tam görüntü | İç 70/10/20, dış veri kümesi testi | Evet (kaynak veri içinde) | — | — | 0,801 iç / 0,719 dış genel ortalama; BUS-BRA’ya özel değil | — | — | — | — |
| A4 | Ortak segmentasyon + sınıflandırma | Prompt-free SAM, maske-güdümlü attention | Bileşik PRECISE; sınıf başına 80/20 | Belirtilmemiş | 0,887 birleşik küme | — | — | 0,923 birleşik küme | — | — | — |
| A5 | Segmentasyon | TEBD-Net | Protokol özette belirtilmemiş | Belirtilmemiş | 0,9194 (Abstract) | — | — | — | — | — | — |
| A6 | Segmentasyon | CMT-BUSNet | Resmî 5-fold; image-disjoint | Hayır / garanti değil | 0,9037 ± 0,0047 | 0,8348 | — | — | 0,9243 | 0,9905 | — |

**Yorum:** Segmentasyon için A5 ve A6’daki Dice’lar BUS-BRA’ya özel raporlanmıştır. A1’de Jaccard, IoU ile eşdeğer adlandırmadır; sonuçlar makalenin Tablo 2’sinden. A3 ve A4’ün gösterilen skorları BUS-BRA tekil sonuçları değildir. Bu nedenle model sıralaması olarak sunulmamalıdır. A6’daki beş katlı sonuç görüntü düzeyinde ayrık olduğundan hasta düzeyi bağımsız performansla aynı kabul edilmemelidir.

## 4. Literatürdeki boşluklar

1. **Hasta bağımsızlığı tutarlı değil.** BUS-BRA üzerinde güncel segmentasyon sonucu veren A6 fold’larının görüntü düzeyinde ayrık olduğunu ve hasta ayrıklığının garanti edilmediğini bildiriyor. A2 görüntü düzeyinde rastgele bölme kullanıyor; A4’te bölme birimi belirtilmemiş. Bu nedenle önerilen çalışmada resmî hasta düzeyinde bölmeler kullanılmalı ve bölme birimi açık raporlanmalı. [A2] [A4] [A6]
2. **BUS-BRA sonuçlarının bir kısmı veri kümeleri arasında toplulaştırılmış.** A3 çoklu veri-kümesi ortalaması, A4 PRECISE bileşik küme metriği sunuyor; ikisi de BUS-BRA’ya özel skor değil. BUS-BRA tablolarında ancak veri kümesi bazında açık metrik raporlayan satırlar kullanılmalı. [A3] [A4]
3. **Segmentasyon ve tanı metrikleri aynı soruyu ölçmüyor.** Dice/IoU lezyon sınırını, AUC/accuracy ise sınıflandırmayı ölçüyor. Veri makalesi ve CMT-BUSNet her iki alan için referans sağlar; sonuçlar görev bazında ayrı yorumlanmalı. [A1] [A6]
4. **Dış genellenebilirlik hâlâ sınırlı.** A2 BUSI üzerinde görülmemiş veri değerlendirmesi sunuyor; A3 sistematik veri-kümeleri arası kaymayı inceliyor; A6 BUS-BRA’dan BUSI’ye sıfır-atış test içeriyor. Buna rağmen bu çalışmalarda veri kümelerinin cihaz, popülasyon, anotasyon ve hasta kimliği yapıları farklıdır; harici test aynı klinik kurulumda prospektif doğrulama yerine geçmez. [A2] [A3] [A6]
5. **Özellik seçimi ile derin temsil karşılaştırması açık bir araştırma alanı.** Literatürde BI-RADS/morfoloji, radyomik-LASSO, mRMR ve RFE ayrı çizgilerde ele alınıyor. Aynı hasta-bazlı bölmelerde el yapımı özellik+SVM/RF/XGBoost ile uçtan uca CNN ve çok görevli ağın karşılaştırılması çalışmanın katkısını netleştirebilir. [C3] [C4] [C5] [C6] [C7] [C8] [E1]
6. **Veri ve raporlama tutarsızlıkları var.** BUS-BRA veri makalesinde sınıf sayıları bölüm/özet arasında farklı; BUSI ve bazı model makalelerinde de toplam sınıf sayıları veya metrikler uyuşmuyor. Bu nedenle veri sürümü, görüntü-hasta sayıları, maske kullanımı ve ölçüm tablosu birincil kaynaktan tekrar kontrol edilerek raporlanmalı. [A1] [A4] [D5] [E2] [E3]

## 5. Önerilen atıf yerleşimi

| Makale bölümü | Kaynak ID’leri | Kullanım amacı |
|---|---|---|
| Giriş: küresel meme kanseri yükü ve ultrasonun klinik rolü | G1, G2, F3 | Hastalık yükü, yoğun memede ultrasonun rolü ve klinik kanıtın sınırları |
| Giriş: klasik BUS-CAD işlem hattı ve özellikler | F1, C1–C5 | Ön işleme, speckle, BI-RADS, morfoloji ve radyomik/LASSO |
| Veri setleri ve değerlendirme protokolü | A1, B1–B3, A3, A6 | BUS-BRA/BUSI/UDIAT tanımı, hasta-bölme ve dış test gerekçesi |
| Ön işleme: speckle ve sınır koruma | C1, C2 | SRAD ve meme-US despeckling motivasyonu |
| Segmentasyon modelleri | D1–D6, A1, A5, A6 | U-Net ailesi, Attention, DeepLabV3+ ve BUS-BRA karşılaştırmaları |
| El yapımı özellik/özellik seçimi/sınıflandırma | C3–C8, E4 | BI-RADS, morfoloji, radiomics, mRMR, LASSO, RFE ve SVM |
| Derin sınıflandırma/çok görevli model | A2–A4, E1–E3 | CNN transfer learning, ortak segmentasyon-sınıflandırma, dış veri testi |
| Tartışma: genellenebilirlik, klinik kullanım ve sınırlılıklar | A2–A6, F2, F3 | Hasta sızıntısı, veri kayması, dış test ve prospektif okuyucu kanıtı |

## 6. Doğrulanamayanlar

- **Ana listede bibliyografik olarak doğrulanamayan kayıt yok.** 32 kaynağın DOI’si çözümlenerek veya DOI bulunmayan arXiv kaydının birincil sayfası açılarak temel künye doğrulandı. Sayısal sonuçlar yalnızca ilgili makalenin Abstract/Results/tablo kaydından alındı; erişilemeyen ayrıntılar “belirtilmemiş” olarak bırakıldı.
- **PRECISE-Africa yarışma sayfası** arama sırasında bulundu ancak hakemli makale değil yarışma/web sayfası olduğu için kaynak listesine alınmadı.
- **A4** arXiv ön baskısıdır; BUS-BRA kullandığı için kapsam kuralı uyarınca dahil edildi ve preprint olarak etiketlendi. Birleşik veri kümesi metriği BUS-BRA’ya özgü sonuç gibi kullanılmamalıdır.
- **A5** için birincil yayıncı kaydında başlık, yazarlar, DOI ve Abstract Dice değeri doğrulandı; bu taramada yöntem/tam sonuç tablosu ve bölme ayrıntısı erişilebilir kaynak metninde doğrulanamadı. Bu nedenle protokol “belirtilmemiş” bırakıldı ve daha güçlü BUS-BRA kıyasının yerine geçirilmedi.
