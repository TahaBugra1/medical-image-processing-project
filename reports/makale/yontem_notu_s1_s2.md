# Yöntem notu: ön işlem (S1) ve el yapımı öznitelikler (S2)

Makalenin **3.2 Ön-işlem** ve **3.4 Özellik çıkarımı** bölümleri için kaynak not. Kod: `src/busbra/preprocessing/filters.py`, `src/busbra/features/handcrafted.py`. Ayarlar: [configs/preprocessing.yaml](../../configs/preprocessing.yaml), [configs/handcrafted.yaml](../../configs/handcrafted.yaml). Köşeli parantezli kodlar (ör. [C1]) [literatur.md](literatur.md)'deki künyelerdir.

Genel kurallar:

- Bütün görüntüler tek kanallı, 8 bit (0–255) okunur. Filtreler görüntünün boyutunu değiştirmez.
- Filtreler **tam görüntüye** uygulanır, ROI kırpma sonradan yapılır. Ham veri değiştirilmez.
- Filtreler `+` ile zincirlenebilir. Örneğin `srad+clahe`: önce SRAD, çıktısına CLAHE.
- Öznitelikler uzman maskesiyle (oracle senaryo) ve DeepLabV3+ tahmin maskesiyle (tam otomatik senaryo) aynı kodla çıkarılır. Görüntü başına 144 öznitelik üretilir.

---

## 1. Ön işlem filtreleri (S1)

Ultrason görüntülerindeki karıncalı desen (speckle) çarpımsal bir gürültüdür. İlk dört filtre bu gürültüyü azaltır, CLAHE ise kontrastı artırır. Filtrelerin hangisinin sınıflandırmaya katkı sağladığı T6 ablasyonunda (ham ve filtreli görüntü karşılaştırması) ölçülecek. Literatürde BUS'a özgü kanıt zayıf: tek karşılaştırmalı çalışmada SRAD kenar korumada zayıf kalmış [C6].

| Filtre | Ne yapar | Formül / işleyiş | Ayarlarımız | Kaynak |
|---|---|---|---|---|
| **Median** | Her pikseli komşuluğundaki değerlerin ortancasıyla değiştirir. Tek tek parlak/karanlık noktaları siler, kenarları ortalama filtresinden iyi korur. | I'(x) = median{ I(y) : y ∈ N_k(x) }, N_k: k×k pencere | `ksize: 5` (5×5 pencere) | literatur.md'de künye yok (bkz. §4) |
| **Bilateral** | Ağırlıklı ortalama alır; ağırlık hem uzaklığa hem gri düzey farkına bağlıdır. Böylece kenarın iki tarafı birbirine karışmaz. | I'(x) = (1/W) Σ_y I(y) · exp(−‖x−y‖²/2σ_s²) · exp(−(I(x)−I(y))²/2σ_r²) | `d: 9` (komşuluk çapı), `sigma_color (σ_r): 50`, `sigma_space (σ_s): 50` | [C3] Tomasi & Manduchi (1998) |
| **NLM** (non-local means) | Pikseli, görüntünün başka yerlerindeki benzer yamaların ağırlıklı ortalamasıyla değiştirir; ağırlık yama benzerliğine bağlıdır. | I'(x) = (1/Z) Σ_y I(y) · exp(−‖P(x) − P(y)‖² / h²), P: yama | `h: 15`, `template_window: 7` (yama 7×7), `search_window: 21` (arama 21×21) | [C2] Buades vd. (2005) |
| **SRAD** | Çarpımsal speckle için tasarlanmış anizotropik difüzyon. Homojen bölgelerde yumuşatır, kenarlarda difüzyonu durdurur. | ∂I/∂t = div[ c(q) ∇I ], c(q) = 1 / (1 + (q² − q₀²) / (q₀²(1 + q₀²))), q: anlık varyasyon katsayısı (yerel gradyan ve Laplasyen'den) | `iterations: 50`, `dt: 0.05` (toplam süre t = 2.5), `rho: 0.1667` (q₀ azalma hızı) | [C1] Yu & Acton (2002) |
| **CLAHE** | Görüntüyü karolara bölüp her karoda histogram eşitler; histogram bir kırpma sınırında kesildiği için gürültü aşırı yükseltilmez. Karolar bilineer interpolasyonla birleştirilir. | Karo başına kırpılmış histogramın birikimli dağılımı → gri düzey eşlemesi | `clip_limit: 2.0`, `tile_grid: 8` (8×8 karo) | [C5] Zuiderveld (1994), [C4] Pizer vd. (1987) |

Uygulama: median, bilateral, NLM ve CLAHE OpenCV'den (`cv2.medianBlur`, `cv2.bilateralFilter`, `cv2.fastNlMeansDenoising`, `cv2.createCLAHE`). SRAD kendi yazdığımız NumPy kodu.

### 1.1 SRAD uygulama ayrıntıları (makalede belirtilmeli)

- **Başlangıç gürültü düzeyi q₀ tüm görüntüden tahmin ediliyor.** Yu & Acton (2002) q₀'ı homojen bir speckle bölgesinden hesaplar. Biz bu bölgeyi seçmiyoruz; q₀'ı tüm görüntünün sıfır olmayan piksellerinin değişim katsayısından (std / ortalama) alıyoruz. Sonra q₀ zamanla azalıyor: q₀(t) = q₀ · exp(−ρt). Bu, makalenin önerdiği sabit bölge yöntemi değil; Yöntem bölümünde açıkça yazılmalı.
- Ayrıklaştırma Yu & Acton'ın 4-komşulu şeması. Güncelleme: I ← I + (Δt/4)·div. Kararlılık için 0 < Δt ≤ 0.25 şartı kodda kontrol ediliyor.
- Oranlarda sıfıra bölmemek için hesap I + 1 üzerinden yapılıyor, sonuçtan 1 çıkarılıyor. Kenarlarda piksel tekrarı kullanılıyor.

### 1.2 Ölçülen etkiler (BUS-BRA, PLAN Faz 3 notları)

| | Median | Bilateral | NLM | SRAD | CLAHE |
|---|---|---|---|---|---|
| Görüntü başına süre (CPU) | ~1 ms | ~5 ms | ~260 ms | ~180 ms | ~1 ms |
| Lezyon içi std (ham = 1) | ×0.85 | ×0.84 | ×0.84 | ×0.90 | ×1.81 |
| Lezyon–çevre kontrastı (ham = 1) | ×0.95 | ×0.92 | ×0.95 | ×0.97 | ×1.60 |

20 görüntü üzerinde ölçüldü. Bu ayarlarla SRAD en hafif yumuşatıcı. CLAHE gürültü azaltmaz, kontrastı (ve gürültüyü) artırır. Bu yüzden klasik kullanım önce despeckle, sonra CLAHE (`srad+clahe`). Görsel karşılaştırma: [preprocessing_comparison.png](../figures/preprocessing_comparison.png).

Ayar seçimi hakkında: NLM için önce `h: 20` denendi, ancak gerçek görüntülerde lezyon içi dokuyu silip "plastik" bir görünüm verdi; `h: 15`'e indirildi. Bu karar 4 görüntünün görsel incelemesiyle verildi, test verisi kullanılmadı. Filtre parametreleri sınıflandırma sonucuna göre ayarlanmadı.

---

## 2. El yapımı öznitelikler (S2)

Her öznitelik lezyon maskesi (M) ve gri düzey görüntü (I) üzerinden hesaplanır. **Tek tek formüller [handcrafted_feature_dictionary.csv](../tables/handcrafted_feature_dictionary.csv)'de** (sütun adı, grup, formül); aşağıda grupların neyi ölçtüğü, ayarları ve kaynağı var. Yoğunluk değerleri I/255 ölçeğinde.

| Grup | Sayı | Neyi ölçer | Ayarlar | Kaynak |
|---|---|---|---|---|
| **Şekil** | 24 | Lezyonun biçimi ve kenar düzensizliği. Malign lezyonlar daha düzensiz, dikenli ve "dikine büyüyen" olma eğiliminde. | `contour.resample: 128`, `fourier_coefficients: 10`, `radial_bins: 20` | [C12], [C13], [C21], [C24], [C25]; BUS-BRA'da şekil en güçlü grup [A24] |
| **Yoğunluk** (first-order) | 10 | Lezyon içi gri düzey dağılımı: ortalama, std, çarpıklık, basıklık, entropi, 5 yüzdelik (10/25/50/75/90). | — | — |
| **GLCM** | 48 | Lezyon içi doku: komşu piksel çiftlerinin gri düzey ilişkisi. 6 özellik (contrast, correlation, energy, homogeneity, dissimilarity, ASM) × 4 açı × 2 mesafe. | `glcm.levels: 16`, `distances: [1, 2]`; açılar 0°, 45°, 90°, 135° | [C9] Haralick vd. (1973); yön ortalaması almama [C11] |
| **LBP** | 28 | Yerel mikro-doku örüntüleri (kenar, köşe, düz bölge) histogramı. | `{P: 8, R: 1}` → 10 kutu, `{P: 16, R: 2}` → 18 kutu; döndürmeden bağımsız uniform örüntüler | [C10] Ojala vd. (2002) |
| **Lezyon çevresi (halka)** | 31 | Lezyonun hemen dışındaki dokunun parlaklığı ve dokusu: halka ort., std, 3 yüzdelik, entropi, halka–lezyon kontrastı + halka içi GLCM (6 × 4 açı × mesafe 1 = 24). | `ring.width_ratio: 0.2`, `glcm_levels: 16`, `glcm_distances: [1]`; `ring.enabled: false` ile kapatılabilir | Çevre dokusunun bilgi taşıdığı fikri [A14] (bkz. §4) |
| **Akustik** | 3 | Arka akustik gölgelenme/güçlenme (lezyon altı / yanları), sabit 5 piksellik dış bant ile lezyon farkı, sınır keskinliği (kenarda Sobel gradyanı). | `acoustic.ring_px: 5` | BI-RADS posterior tanımlayıcısı [G5] |

### 2.1 Grup ayrıntıları

**Şekil (24).** Üç alt küme:
- *Bölge tabanlı (9):* alan, çevre, solidity (A / dışbükey zarf alanı), dairesellik (4πA/P²), derinlik/genişlik oranı (sınırlayıcı kutu), dışmerkezlik, çevre / dışbükey zarf çevresi, extent (A / kutu alanı), yön açısı.
  - Yön açısı = büyük eksenin dikey eksenle yaptığı açı. 0° lezyonun dikine uzandığını ("taller-than-wide", BI-RADS'ta şüpheli), 90° yatay olduğunu gösterir. BUS-BRA'da medyan 82°.
- *Radyal uzunluk (5):* Kontur yay uzunluğuna göre 128 eşit aralıklı noktaya yeniden örneklenir. Her noktanın merkeze uzaklığı en büyük uzaklığa bölünür (r_i ∈ [0, 1]). Bu dizinin ortalaması, std'si, entropisi (20 kutu), alan oranı ve pürüzlülüğü (ardışık farkların ortalaması) hesaplanır. Ölçekten bağımsızdır.
- *Fourier tanımlayıcıları (10):* Kontur karmaşık sayı dizisi z = x + iy olarak alınır, FFT'si hesaplanır. k = 2…11 için (|Z_k| + |Z_−k|) / max(|Z_1|, |Z_−1|).
  - ±k'yı toplamak konturun dolaşım yönünden (saat yönü / tersi) bağımsızlık sağlar. Mutlak değer döndürmeden ve başlangıç noktasından, Z_1'e bölmek ölçekten bağımsızlık sağlar (testle doğrulandı).
  - Yüksek k değerleri kenarın girintili çıkıntılı olduğunu gösterir.

**GLCM (48).** Simetrik eş-oluşum matrisi lezyonun sınırlayıcı kutusunda, **yalnızca iki pikseli de lezyon içinde olan çiftlerden** hesaplanır. Niceleme: ⌊I · L / 256⌋, L = 16. Açılar ayrı tutulur, ortalama alınmaz: [C11]'de yön ortalaması AUC'yi düşürüyor (0.81'e karşı 0.87), en katkılı yön 90° (aksiyel).

**Lezyon çevresi (31).** Halka R = { x : 0 < D(x) ≤ w }; D, lezyon dışındaki pikselin lezyona Öklid uzaklığı (uzaklık dönüşümü). w = round(0.2 · √(A/π)), yani eşdeğer yarıçapın %20'si.
- Genişlik lezyon boyutuyla ölçeklenir. Sabit genişlik küçük lezyonda çok geniş, büyükte çok dar olurdu.
- Halka içi GLCM, lezyon GLCM'siyle aynı tanımla hesaplanır (yalnızca iki pikseli de halkada olan çiftler).
- Akustik gruptaki `ring_minus_lesion_mean` Rua'nın ilk kodundan gelir ve farklı bir ölçümdür (sabit 5 piksel dış bant); ikisi ayrı tutuldu.

**Akustik (3).**
- `posterior_lateral_ratio`: lezyonun hemen altındaki bölgenin (kutu genişliğinde, kutu yüksekliğinin yarısı derinliğinde) ortalaması, aynı derinlikte sağ ve sol yan bölgelerin ortalamasına bölünür. 1'den küçük değer gölgelenme, büyük değer güçlenme demektir.
- Bu öznitelik dikey yönü kullandığı için veri artırmada dikey yansıtma yapılmıyor (proje kuralı 6).

---

## 3. Uyarılar (makalede belirtilmeli)

1. **SRAD q₀ tahmini** (§1.1): homojen bölgeden değil, tüm görüntünün sıfır olmayan piksellerinden; q₀(t) = q₀·exp(−ρt).
2. **GLCM açı tanımı:** Haralick vd. (1973) tanımı kullanıldı. Görüntüde (satır ekseni aşağı) 45° sağ-yukarı / sol-aşağı köşegendir, 135° sol-yukarı / sağ-aşağı köşegendir. Köşegende d mesafesi d satır + d sütundur.
   - scikit-image `graycomatrix` iki noktada farklı: 45°/135° adlarını ters kullanır ve 2 piksellik köşegeni 1 piksele yuvarlar.
   - Bu yüzden skimage kullanan çalışmalarla yalnızca **0° ve 90°** değerleri birebir karşılaştırılabilir (doğrulandı: 0° ve 90° aynı, köşegenler farklı).
3. **İki parçalı uzman maskeleri:** 1875 uzman maskesinden 3'ü iki parçalı.
   - Bölge tabanlı öznitelikler (alan, solidity vb.) iki parçayı birlikte kullanır.
   - Kontur tabanlı öznitelikler (radyal uzunluk, Fourier) yalnızca büyük parçayı kullanır.
   - Etkisi ihmal edilebilir.
4. **Tahmin maskeleri:** Boş maskede çıkarım hata verir. DeepLabV3+ maskelerinde boş maske yok, hepsi tek parça, en küçüğü 620 piksel (uzman maskelerinin en küçüğü 511). Lezyon yerine başka yapıyı çizen 6 maske (Dice = 0) olduğu gibi kullanıldı (tam otomatik senaryo).
5. **Oracle senaryo:** Uzman maskeli öznitelikler, şekli doğrudan uzmanın çizdiği maskeden ölçer. Gerçek kullanımda bu maske yoktur, gerçekçi sonuç tahmin maskeli tablodur. "Maskesiz" denmemeli ([literaturle_fark.md](literaturle_fark.md) §3).
6. **Tekrar üretilebilirlik:** Öznitelik tablosunun ve filtrelenmiş görüntü önbelleğinin yanına `.json` kaydı yazılır: ayarlar, git commit, kütüphane sürümleri. Uzman tablosu temiz commit'ten üretildi (`f365d6f`).

---

## 4. Eksik künyeler (literatur.md'ye eklenmesi önerilir, doğrulanmadı)

Aşağıdaki yöntemlerin literatur.md'de künyesi yok. Makalede atıf verilecekse birincil kaynaktan doğrulanıp eklenmeli:

- **Median filtre:** klasik yöntem. Hızlı algoritma için Huang, Yang & Tang (1979), *IEEE Trans. ASSP, 27*(1), 13–18 (OpenCV'nin dayandığı yöntemlerden).
- **Radyal uzunluk öznitelikleri:** Kilday, Palmieri & Fox (1993), *IEEE Trans. Medical Imaging, 12*(2), 298–308 (mamografide kontur tabanlı ölçümler).
- **Fourier tanımlayıcıları:** Zahn & Roskies (1972), *IEEE Trans. Computers, C-21*(3), 269–281.
- **Lezyon çevresi:** [A14] fikri destekliyor ama CNN girişinde. El yapımı çevre öznitelikleri için BUS'a özgü bir kaynak bulunmalı ya da "önerimiz" olarak sunulmalı.
