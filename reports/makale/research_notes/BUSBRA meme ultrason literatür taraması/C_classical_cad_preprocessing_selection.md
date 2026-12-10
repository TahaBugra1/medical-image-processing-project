# Classical CAD for breast ultrasound: preprocessing, handcrafted features, feature selection, classical classifiers

Verification method (2026-12-07): every bibliographic record below was checked against **Crossref metadata** (`https://api.crossref.org/works/<DOI>`). The application-study abstracts were read from **PubMed** (E-utilities efetch). Citation counts are Crossref `is-referenced-by-count` values from 2026-12-07, unless another source is named. Numbers marked "Abstract" come from the PubMed abstract only, because full text was not read. For foundational papers, the "key idea / equation" is the standard formulation of the method; the exact equation numbering and notation were **not** checked against the PDFs. Check them before typesetting equations in the article.

Note on structure: the coordinator asked for a source register and an Unverified section in addition to the key questions. They are placed as the last two top-level sections.

---

## Q1. Which handcrafted features are most discriminative for benign vs malignant breast US, and what is the evidence?

### Takeaway
In the verified studies, **region-based morphological (shape) features** are the strongest single descriptors. Convexity was the top feature in a 2,054-image BUS study (AUC > 0.81). A convex-hull residual (nrv) was also best, and "margin" and "orientation" were selected by every ML method in a BI-RADS-feature study. **GLCM texture** adds complementary information. Contrast and correlation at 90° and distances above 5 px were the most useful, and averaging over orientations *hurts*. I found no verified quantitative evidence on posterior-acoustic features.

### Cited Findings
- **Convexity was the most discriminant of 39 morphological features** for both BUS (2,054 images) and mammography: AUC > 0.81 with relative difference (RD) < 1×10⁻² under rotation/scaling. **Roundness was the most invariant** (RD < 1×10⁻³) but weaker (AUC < 0.72). "Region-based features are more discriminant and invariant than boundary-based features." With LDA, the most discriminant + invariant BUS features together gave ACC = 0.88, SEN = 0.81, SPE = 0.91. (Abstract.) [C-19] — [Gómez-Flores & Hernández-López 2020](https://doi.org/10.1016/j.cmpb.2019.105173)
- The same study notes that "an invariant feature is not necessarily a discriminant feature" (Abstract). [C-19] — [Gómez-Flores & Hernández-López 2020](https://doi.org/10.1016/j.cmpb.2019.105173)
- In computerized BI-RADS features (283 pathology-proven lesions), **"Lesion margin and orientation were optimum features common to all of the different machine learning methods"** (decision tree, ANN, RF, SVM) (Abstract). [C-20] — [Shan et al. 2016](https://doi.org/10.1016/j.ultrasmedbio.2015.11.016)
- GLCM study (436 BUS images, 217 carcinoma / 219 benign; 22 co-occurrence statistics × 6 quantization levels × 4 orientations × 10 distances, ranked with mRMR, classified with Fisher LDA):
  - Averaging descriptors over orientations gave a best AUC of only 0.81 (32 gray levels, 109 features).
  - Non-averaged features gave AUC = 0.87 at every quantization level, using 17–24 features.
  - "contrast and correlation computed from GLCMs with orientation of 90° and distance more than five pixels" contributed most.

  (Abstract.) [C-16] — [Gómez, Pereira & Infantosi 2012](https://doi.org/10.1109/TMI.2012.2206398)
- **Normalized residual value (nrv)** from the convex-polygon technique was the most relevant individual parameter. The best combination, 2 morphological + 3 texture parameters (nrv, con, std, R, asm(i)), "correctly distinguished nearly 85% of the breast tumors" (LDA) (Abstract). [C-22] — [Alvarenga et al. 2012](https://doi.org/10.1118/1.4766268)
- **Solidity + autocovariance texture features + SVM** (210 images: 120 benign, 90 malignant) gave accuracy 92.86%, sensitivity 94.44%, specificity 91.67%, PPV 89.47% and NPV 95.65%. The combination also cut training time compared with morphology-only systems (Abstract). [C-21] — [Wu & Moon 2008](https://doi.org/10.1016/j.acra.2008.01.010)
- Six morphological features + SVM (210 images, one per patient) gave accuracy 90.95% (191/210), sensitivity 88.89% (80/90) and specificity 92.5% (111/120). The authors argue that texture analysis "is system-dependent" while morphology is "nearly independent" of US system settings and machines (Abstract). [C-23] — [Chang et al. 2005](https://doi.org/10.1007/s10549-004-2043-z)

### Inferences
- For our feature-extraction module, the evidence supports making shape descriptors the core set: convexity/solidity, roundness/circularity, a convex-hull residual and margin irregularity. Shan's BI-RADS "orientation" is conceptually the "parallel vs not-parallel / taller-than-wide" descriptor, so a depth-to-width ratio is a defensible implementation. The definition mapping was not verified in full text.
- "Solidity" (Wu & Moon), "convexity" (Gómez-Flores) and "nrv" (Alvarenga) all measure deviation from the convex hull. Gómez-Flores may define convexity as area / convex-hull area, which would make it equal to solidity. That definition was not verified, so check the full text before claiming equivalence.
- For GLCM, the Gómez 2012 result argues **against** the common practice of averaging over the four orientations. Keep per-orientation features (especially 90°) and include distances > 5 px. This also fits the project's no-vertical-flip rule: the vertical (axial) direction carries diagnostic information.
- Chang 2005 implies texture is scanner-dependent. That is a reason to report shape-only, texture-only and combined feature sets as separate arms on BUS-BRA, which was acquired with multiple scanners per the dataset paper (not verified here).

### Gaps
- **Posterior acoustic features** (shadowing/enhancement): I found no verified primary study quantifying their discriminative power as computerized features. Shan 2016 used computerized BI-RADS features, but the abstract names only margin and orientation as optimal. Whether posterior features were among the candidates needs the full text.
- Gómez-Flores, Pereira & Infantosi 2015 (*Pattern Recognition*) [C-17] reviews and evaluates morphological and texture features from the literature and is directly on-topic. Its abstract was **not accessible** (ScienceDirect 403; abstract elided in Semantic Scholar and absent from OpenAlex; not indexed in PubMed). One secondary source says it recommends a small set of five morphological features, but that is not quoted here as a finding. Get the PDF through the university library.
- I could not find a verified head-to-head ranking of LBP vs GLCM on breast US. LBP's place in the project rests on the foundational paper [C-7] only.

---

## Q2. What do handcrafted-feature + feature-selection + ML pipelines achieve, and under what protocol?

### Takeaway
Reported performance for classical BUS pipelines clusters at **AUC ≈ 0.84–0.87**, or **accuracy ≈ 85–93%** on small single-center sets of 210–283 images. **No verified application study states patient-level splitting** in its abstract. The only exception is Chang 2005, which used one image per patient by design. Most results are image- or lesion-level, often on small datasets, so they are not directly comparable to BUS-BRA's official patient-level folds.

### Cited Findings
- **Shan et al. 2016:** 283 pathology-proven lesions; "bottom-up" feature selection driven by classification performance; DT, ANN, RF and SVM; **10-fold cross-validation**. Best AUC was 0.84 (SVM, 77.7% accuracy); best accuracy was 78.5% (RF, AUC 0.83). The abstract does not state whether splitting was patient-level. (Abstract.) [C-20] — [Shan et al. 2016](https://doi.org/10.1016/j.ultrasmedbio.2015.11.016)
- **Gómez et al. 2012:** mRMR feature ranking with incremental Fisher LDA (add the top-m features one at a time), evaluated by AUC. Best AUC was 0.87 with 17–24 features. The validation protocol and patient-level status are not stated in the abstract (Abstract). [C-16] — [Gómez, Pereira & Infantosi 2012](https://doi.org/10.1109/TMI.2012.2206398)
- **Rodríguez-Cristerna et al. 2018:** 1,128 lesions (781 benign, 347 malignant, biopsy-proven). An RF trained on three "weighted BI-RADS" classes (RFw) gave AUC = 0.872, SEN = 0.826 and SPE = 0.919. An RF trained on the pathological classes (RFp) gave AUC = 0.868, SEN = 0.808 and SPE = 0.929. The authors report RFw significantly better on AUC and SEN (one-way ANOVA, p < 0.001); RFw's MCC on the 3-class task was 0.614. The resampling protocol and patient-level status are not stated in the abstract (Abstract). [C-18] — [Rodríguez-Cristerna et al. 2018](https://doi.org/10.1016/j.cmpb.2017.10.004)
- **Gómez-Flores & Hernández-López 2020:** 2,054 BUS images, morphological features, LDA. Combined features gave ACC = 0.88, SEN = 0.81 and SPE = 0.91. Patient-level status is not stated in the abstract (Abstract). [C-19] — [Gómez-Flores & Hernández-López 2020](https://doi.org/10.1016/j.cmpb.2019.105173)
- **Chang et al. 2005:** "The database contains only one image from each patient" (210 images, 120 benign / 90 carcinoma patients). The split is therefore effectively patient-level. The cross-validation scheme is not stated in the abstract (Abstract). [C-23] — [Chang et al. 2005](https://doi.org/10.1007/s10549-004-2043-z)
- **Wu & Moon 2008:** 210 images (120 benign / 90 malignant), SVM, accuracy 92.86%. The protocol is not stated in the abstract (Abstract). [C-21] — [Wu & Moon 2008](https://doi.org/10.1016/j.acra.2008.01.010)
- **Alvarenga et al. 2012:** LDA on sets of up to five parameters, about 85% correct. The dataset size and protocol are not in the abstract (Abstract). [C-22] — [Alvarenga et al. 2012](https://doi.org/10.1118/1.4766268)

### Inferences
- Wu & Moon 2008 and Chang 2005 report identical class counts (120 benign / 90 malignant, 210 images) and share authors (Wu, Moon). They probably use the **same database**, so they should not be counted as independent evidence. This is not confirmed in the abstracts.
- Feature selection inside these pipelines is often performed in ways whose nesting relative to CV is not stated in the abstracts: Gómez 2012 ranks with mRMR and then adds features iteratively, and Shan 2016 uses bottom-up selection. Our project rule 2 (selection fit only on training folds, nested CV) is stricter than what these abstracts document. This is a valid point to make in the article's Discussion, phrased as "protocol not reported", not "leaky".
- **Rodríguez-Cristerna 2018 uses BI-RADS to re-define training targets**, not as an input feature. Under our rule 4, BI-RADS may not be an input. Using it to shape labels is a different design, but it still injects radiologist judgment. If we cite this work, frame it as related work, not as a method we replicate.
- Realistic expectations for a classical pipeline on BUS-BRA: an AUC in the mid-0.80s is consistent with these studies, which use comparable feature families and multi-hundred to ~2,000-image datasets. This is an inference, not a prediction.

### Gaps
- None of the application abstracts report results as mean ± std across folds together with explicit patient-level splitting, so a like-for-like benchmark is not available from this set.
- Full-text details were not extracted for any study: which features were finally selected by Shan's bottom-up procedure, the CV scheme in Gómez 2012, and the RF hyperparameters in Rodríguez-Cristerna 2018. Only abstracts were read.
- I did not find a verified post-2015 BUS study that explicitly compares mRMR vs LASSO vs SVM-RFE on handcrafted features. The foundational references are verified (C-8, C-9, C-10), but a breast-US comparison is missing.

---

## Q3. Which preprocessing steps (despeckling, contrast enhancement, annotation/caliper removal) are recommended for breast US, and on what evidence?

### Takeaway
The only verified breast-US-specific despeckling comparison is Gómez Flores et al. 2014. Their texture-guided anisotropic diffusion (ADLG) preserved lesion contours better than CADF, **SRAD**, TOAD and ISFAD. In that comparison SRAD was among the *worst* for edge preservation: FOM 0.39 and mean radial distance 6.39 px, versus 0.83 and 4.19 px for ADLG. I found no verified breast-US evaluation of non-local means, bilateral filtering or CLAHE, so those choices rest on the foundational papers. On annotation marks, a peer-reviewed MICCAI 2024 study shows that calipers act as shortcuts in (fetal) US segmentation and that inpainting-based removal helps. A peer-reviewed breast-US tool (BUSClean, PLOS ONE 2024) detects calipers, but caliper detection on an external dataset needed adaptation to work.

### Cited Findings
- **Gómez Flores et al. 2014** proposed ADLG, in which the anisotropic diffusion conduction coefficient is computed from Log-Gabor texture responses instead of intensity. It was validated on 900 synthetic and 50 real BUS images against CADF, SRAD, TOAD and ISFAD:

  | Method | Pratt's figure of merit, median (synthetic; → 1 is better) | Mean radial distance, median px (real; → 0 is better) |
  |---|---|---|
  | ADLG | 0.83 | 4.19 |
  | CADF | 0.40 | 6.29 |
  | SRAD | 0.39 | 6.39 |
  | TOAD | 0.51 | 6.43 |
  | ISFAD | 0.59 | 5.88 |

  (Abstract.) [C-15] — [Gómez Flores, Pereira & Infantosi 2014](https://doi.org/10.1016/j.ultrasmedbio.2014.06.005)
- The same paper states that despeckling must balance "smoothing level and preservation of lesion contour details" (Abstract). [C-15] — [Gómez Flores et al. 2014](https://doi.org/10.1016/j.ultrasmedbio.2014.06.005)
- **Shortcut learning from calipers (MICCAI 2024; fetal US segmentation, 3,775 images):**
  - Test Dice **dropped** when annotations were removed: head 76.97±5.10 → 70.85±8.24, abdomen 82.06±6.60 → 78.85±7.72, femur 93.82±1.79 → 91.84±4.87, cervix 76.29±4.05 → 71.81±4.86 (Table 1).
  - Training on **inpainted** (annotation-removed) images stabilized Dice while a frozen frame was being annotated, e.g. cervix 82.42±10.1 → 97.00±1.2 (Table 2).
  - The paper also notes that caliper removal is not a standard preprocessing step.

  Numbers were read from the arXiv v2 HTML full text, not from the LNCS version, so confirm them against the LNCS PDF before quoting. [C-24] — [Lin et al. 2024 (LNCS)](https://doi.org/10.1007/978-3-031-72111-3_59); [arXiv HTML](https://arxiv.org/html/2403.06748v2)
- **BUSClean (breast US, PLOS ONE 2024)** is an open-source pipeline for scan filtering, cropping, caliper detection, and text/BI-RADS extraction.
  - Internal test set (430 images): > 95% sensitivity and > 98% specificity for every type of text annotation.
  - External public dataset, text annotations: 88.6% sensitivity, 98.3% specificity.
  - Lesion caliper detection on the external set: **43.3% sensitivity / 93.3% specificity out-of-the-box**, improved to **92.1% / 92.3%** after adapting to a dataset-specific caliper type.

  (Abstract.) [C-25] — [Bunnell et al. 2024](https://doi.org/10.1371/journal.pone.0315434)
- SRAD, NLM, the bilateral filter and CLAHE/AHE are verified foundational references; see the source register (C-1 to C-5) for the key idea of each.

### Inferences
- For the preprocessing module, compare at least two despeckling filters, as the instructor requires. A good choice is **SRAD (US-specific, ICOV-driven) vs NLM or bilateral (generic edge-preserving)**. Evaluate each by its downstream effect on segmentation Dice and classification AUC, not just visually. Gómez Flores 2014 is the citation for "filters differ substantially in contour preservation on BUS; SRAD is not automatically best".
- Despeckling can erase texture information, since GLCM/LBP features are computed from speckle patterns. A sensible design is to compute texture features on the **unfiltered** ROI and use despeckled images for segmentation and shape. That configuration should be tested, not assumed: no verified source tests it on BUS.
- Calipers and markers: the MICCAI study is fetal US and segmentation, not breast classification. Cite it as evidence that the mechanism exists in US, not as breast-specific proof. BUSClean is the breast-specific citation for "calipers are present in clinical BUS and can be detected". Its 43.3% out-of-the-box sensitivity shows that detectors do not transfer across datasets without adaptation.

### Gaps
- No verified **breast-US** study shows that a benign/malignant *classifier* exploits calipers. Two searches found none, so stating this for breast US would be extrapolation.
- No verified breast-US evaluation of CLAHE, NLM or the bilateral filter was found.
- BUSClean's abstract does not name the "external public dataset", and it is not known whether it is BUS-BRA. The full text needs checking. That matters because BUS-BRA is out of scope for this note but relevant to the team.

---

## Source register (verified records)

Format: ID — APA 7 reference — DOI — type — dataset — task — method/key idea — results (location) — protocol / patient-level — relevance (stage; where to cite) — main limitation — citations (Crossref, 2026-12-07).

### Preprocessing

**C-1** — Yu, Y., & Acton, S. T. (2002). Speckle reducing anisotropic diffusion. *IEEE Transactions on Image Processing, 11*(11), 1260–1270. https://doi.org/10.1109/TIP.2002.804276
- Type: journal. Dataset: n/a (synthetic + US images; not checked). Task: speckle reduction.
- Key idea: a PDE diffusion ∂I/∂t = div[c(q)∇I], where the diffusion coefficient c depends on the *instantaneous coefficient of variation* q, an edge detector suited to multiplicative speckle (Lee/Frost-filter link). Verify the exact c(q) form and the q₀ estimate against the PDF before typesetting.
- Results: n/a. Protocol: n/a.
- Relevance: preprocessing (Method: despeckling filter A).
- Limitation: needs a homogeneous region / q₀ estimate and an iteration count; it may blur weak margins (see C-15).
- Citations: 1,316.

**C-2** — Buades, A., Coll, B., & Morel, J.-M. (2005). A non-local algorithm for image denoising. In *2005 IEEE Computer Society Conference on Computer Vision and Pattern Recognition (CVPR'05)* (Vol. 2, pp. 60–65). IEEE. https://doi.org/10.1109/CVPR.2005.38
- Type: conference. Task: general denoising.
- Key idea: NL(v)(i) = Σⱼ w(i,j) v(j), with weights w(i,j) ∝ exp(−‖v(Nᵢ) − v(Nⱼ)‖²₂,ₐ / h²), i.e. similarity of Gaussian-weighted patches. Verify notation against the PDF.
- Results: n/a.
- Relevance: preprocessing (despeckling filter B).
- Limitation: designed for additive Gaussian noise, not multiplicative speckle; costly.
- Citations: 4,840.

**C-3** — Tomasi, C., & Manduchi, R. (1998). Bilateral filtering for gray and color images. In *Sixth International Conference on Computer Vision* (pp. 839–846). IEEE. https://doi.org/10.1109/ICCV.1998.710815
- Type: conference. Task: edge-preserving smoothing.
- Key idea: each output pixel is a normalized weighted average whose weight is the product of a spatial (domain) Gaussian and an intensity (range) Gaussian.
- Results: n/a.
- Relevance: preprocessing (alternative despeckling filter).
- Limitation: not speckle-specific; range-parameter sensitivity.
- Citations: 5,346.

**C-4** — Pizer, S. M., Amburn, E. P., Austin, J. D., Cromartie, R., Geselowitz, A., Greer, T., ter Haar Romeny, B., Zimmerman, J. B., & Zuiderveld, K. (1987). Adaptive histogram equalization and its variations. *Computer Vision, Graphics, and Image Processing, 39*(3), 355–368. https://doi.org/10.1016/S0734-189X(87)80186-X
- Type: journal. Task: contrast enhancement.
- Key idea: AHE equalizes each pixel against its local contextual histogram. Contrast limiting (clipping the histogram before computing the CDF) limits noise amplification. Interpolation between tile mappings makes it efficient.
- Results: n/a.
- Relevance: preprocessing (contrast enhancement; cite together with C-5).
- Limitation: not US-specific; can amplify speckle.
- Citations: 3,692.

**C-5** — Zuiderveld, K. (1994). Contrast limited adaptive histogram equalization. In *Graphics gems IV* (pp. 474–485). [Editor/publisher not present in the Crossref record. The book is commonly listed as P. S. Heckbert (Ed.), Academic Press; confirm against the book's front matter before final use.] https://doi.org/10.1016/B978-0-12-336156-1.50061-6
- Type: book chapter. The DOI does exist; Crossref container title "Graphics Gems", type book-chapter, pp. 474–485.
- Key idea: tile-wise histograms are clipped at a clip limit, the excess is redistributed, and per-tile mappings are bilinearly interpolated. This is the reference implementation behind OpenCV/skimage CLAHE.
- Results: n/a.
- Relevance: preprocessing (CLAHE; Method).
- Limitation: no breast-US validation (see Q3 Gaps).
- Citations: 3,354.

**C-15** — Gómez Flores, W., Pereira, W. C. A., & Infantosi, A. F. C. (2014). Breast ultrasound despeckling using anisotropic diffusion guided by texture descriptors. *Ultrasound in Medicine & Biology, 40*(11), 2609–2621. https://doi.org/10.1016/j.ultrasmedbio.2014.06.005
- Type: journal. Dataset: 900 synthetic + 50 real BUS images. Task: despeckling comparison.
- Method: anisotropic diffusion whose conduction coefficient comes from Log-Gabor multichannel texture responses (ADLG). Compared with CADF, SRAD, TOAD and ISFAD.
- Results (Abstract): medians for ADLG/CADF/SRAD/TOAD/ISFAD — FOM 0.83/0.40/0.39/0.51/0.59; MRD 4.19/6.29/6.39/6.43/5.88 px.
- Protocol: not applicable (filter evaluation). Patient-level: n/a.
- Relevance: preprocessing; the evidence for comparing filters on BUS (Method + Discussion).
- Limitation: only 50 real images; the metrics measure edge preservation, not downstream classification; NLM and bilateral filters were not compared.
- Citations: 43. First author's name appears as "Gómez Flores, Wilfrido" in Crossref; he is the same author as the BUS-BRA dataset's Gómez-Flores.

**C-25** — Bunnell, A., Hung, K., Shepherd, J. A., & Sadowski, P. (2024). BUSClean: Open-source software for breast ultrasound image pre-processing and knowledge extraction for medical AI. *PLOS ONE, 19*(12), e0315434. https://doi.org/10.1371/journal.pone.0315434
- Type: journal (open access). Dataset: internal set of 430 clinical BUS images + one external public BUS dataset (not named in the abstract). Task: scan filtering, cropping, caliper/text detection.
- Method: rule- and model-based modules for invalid-scan flagging, dual-view detection, cropping, caliper detection and OCR-style extraction of BI-RADS/measurement fields.
- Results (Abstract): text annotations > 95% sensitivity / > 98% specificity internally; external 88.6% / 98.3%. Calipers on the external set: 43.3% / 93.3% out-of-the-box, 92.1% / 92.3% after adaptation.
- Protocol: detection evaluation. Patient-level: n/a.
- Relevance: preprocessing (annotation/caliper handling; Method + Limitations).
- Limitation: detects calipers but does not inpaint them; caliper detection is dataset-specific.
- Citations: 7.

**C-24** — Lin, M., Weng, N., Mikolaj, K., Bashir, Z., Svendsen, M. B. S., Tolsgaard, M. G., Christensen, A. N., & Feragen, A. (2024). Shortcut learning in medical image segmentation. In *Medical Image Computing and Computer Assisted Intervention – MICCAI 2024* (Lecture Notes in Computer Science, vol. unknown, pp. 623–633). Springer Nature Switzerland. https://doi.org/10.1007/978-3-031-72111-3_59
- Type: conference (LNCS chapter). The LNCS volume number is not given in the Crossref record ("unknown"). Dataset: 3,775 fetal US images + 110 live-scan videos; also a skin-lesion task. Task: segmentation shortcut analysis.
- Method: compares models on test images with vs without annotations; mitigates by training on inpainted images (following Mikolaj et al.).
- Results: Table 1 and Table 2 (see Q3), read from arXiv v2 HTML.
- Protocol: 80/10/10 split; patient-level not stated in the material read.
- Relevance: preprocessing (justifies handling calipers; Discussion/Limitations).
- Limitation: fetal US and segmentation only, not breast classification.
- Citations: 21.

### Feature extraction

**C-6** — Haralick, R. M., Shanmugam, K., & Dinstein, I. (1973). Textural features for image classification. *IEEE Transactions on Systems, Man, and Cybernetics, SMC-3*(6), 610–621. https://doi.org/10.1109/TSMC.1973.4309314
- Type: journal. Task: texture features.
- Key idea: the gray-level co-occurrence matrix P(i,j | d, θ), i.e. normalized counts of gray-level pairs at offset (d, θ). The paper defines 14 statistics, for example contrast Σᵢⱼ (i−j)² p(i,j), angular second moment Σ p², correlation and entropy.
- Results: n/a.
- Relevance: feature extraction (GLCM equations; Method).
- Limitation: depends on quantization, distance and orientation choices (see C-16).
- Citations: 18,974.

**C-7** — Ojala, T., Pietikäinen, M., & Mäenpää, T. (2002). Multiresolution gray-scale and rotation invariant texture classification with local binary patterns. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 24*(7), 971–987. https://doi.org/10.1109/TPAMI.2002.1017623
- Type: journal. Task: texture features.
- Key idea: LBP_{P,R} = Σ_{p=0}^{P−1} s(g_p − g_c) 2^p, with s(x) = 1 if x ≥ 0; the paper also defines rotation-invariant "uniform" patterns LBP^{riu2}_{P,R}. A histogram of these patterns is the feature vector.
- Results: n/a.
- Relevance: feature extraction (second texture family; Method).
- Limitation: no verified BUS-specific evaluation found.
- Citations: 13,124.

**C-16** — Gómez, W., Pereira, W. C. A., & Infantosi, A. F. C. (2012). Analysis of co-occurrence texture statistics as a function of gray-level quantization for classifying breast ultrasound. *IEEE Transactions on Medical Imaging, 31*(10), 1889–1899. https://doi.org/10.1109/TMI.2012.2206398
- Type: journal. Dataset: 436 BUS images (217 carcinoma, 219 benign). Task: benign/malignant classification.
- Method: 22 GLCM statistics on the lesion's minimum bounding rectangle (6 quantization levels, 4 orientations, 10 distances); mRMR ranking; FLDA with incremental feature addition; AUC.
- Results (Abstract): averaged features gave AUC 0.81 (32 levels, 109 features); non-averaged features gave AUC 0.87 (17–24 features); contrast and correlation at 90° and d > 5 were the key features.
- Protocol: not stated in the abstract. Patient-level: not stated.
- Relevance: feature extraction + selection (GLCM parameter choice; mRMR usage on BUS). Cite in Method and Discussion.
- Limitation: single center; only abstract read.
- Citations: 222.

**C-19** — Gómez-Flores, W., & Hernández-López, J. (2020). Assessment of the invariance and discriminant power of morphological features under geometric transformations for breast tumor classification. *Computer Methods and Programs in Biomedicine, 185*, Article 105173. https://doi.org/10.1016/j.cmpb.2019.105173
- Type: journal. Dataset: 2,054 BUS images + 892 mammograms. Task: benign/malignant classification.
- Method: 39 morphological features (region-based and boundary-based); rotation/scale augmentation to test invariance; LDA; AUC and relative difference.
- Results (Abstract): see Q1. BUS combined ACC 0.88, SEN 0.81, SPE 0.91.
- Protocol: not stated in the abstract. Patient-level: not stated.
- Relevance: feature extraction (which shape features to use; Method + Discussion).
- Limitation: only abstract read; LDA only.
- Citations: 29.

### Feature selection

**C-8** — Peng, H., Long, F., & Ding, C. (2005). Feature selection based on mutual information criteria of max-dependency, max-relevance, and min-redundancy. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 27*(8), 1226–1238. https://doi.org/10.1109/TPAMI.2005.159
- Type: journal.
- Key idea: incremental selection max_{x_j ∈ X∖S} [ I(x_j; c) − (1/|S|) Σ_{x_i∈S} I(x_j; x_i) ] (MID form), shown to approximate max-dependency.
- Results: n/a.
- Relevance: feature selection (method 1; Method).
- Limitation: mutual information estimation for continuous features needs discretization or density estimates.
- Citations: 9,236.

**C-9** — Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. *Journal of the Royal Statistical Society Series B: Statistical Methodology, 58*(1), 267–288. https://doi.org/10.1111/j.2517-6161.1996.tb02080.x
- Type: journal. The container title is as given by Crossref; the 1996 print name was *Journal of the Royal Statistical Society: Series B (Methodological)*, so pick one consistently for APA.
- Key idea: minimize Σ(yᵢ − Σⱼ βⱼxᵢⱼ)² subject to Σ|βⱼ| ≤ t (equivalently, add a λ‖β‖₁ penalty), which drives some coefficients exactly to zero. For classification, use the L1-penalized logistic variant and cite C-9 for the principle.
- Results: n/a.
- Relevance: feature selection (method 2).
- Limitation: tends to pick one feature from a correlated group.
- Citations: 42,725.

**C-10** — Guyon, I., Weston, J., Barnhill, S., & Vapnik, V. (2002). Gene selection for cancer classification using support vector machines. *Machine Learning, 46*(1–3), 389–422. https://doi.org/10.1023/A:1012487302797
- Type: journal.
- Key idea: SVM-RFE trains a linear SVM, ranks features by wᵢ², removes the lowest-ranked feature(s), and repeats.
- Results: n/a.
- Relevance: feature selection (wrapper method 3).
- Limitation: linear-kernel ranking; computational cost.
- Citations: 8,641.

### Classification and imbalance

**C-11** — Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. *Journal of Artificial Intelligence Research, 16*, 321–357. https://doi.org/10.1613/jair.953
- Type: journal.
- Key idea: synthetic minority sample x_new = xᵢ + λ(x_{nn} − xᵢ), with λ ~ U(0,1) and x_{nn} one of the k nearest minority neighbours.
- Results: n/a.
- Relevance: classification (imbalance; must be inside the training-fold pipeline, per project rule 2).
- Limitation: can create overlapping samples near the class boundary.
- Citations: 29,187.

**C-12** — Cortes, C., & Vapnik, V. (1995). Support-vector networks. *Machine Learning, 20*(3), 273–297. https://doi.org/10.1007/BF00994018
- Type: journal.
- Key idea: soft-margin SVM, min ½‖w‖² + C Σξᵢ subject to yᵢ(w·xᵢ + b) ≥ 1 − ξᵢ, ξᵢ ≥ 0; kernels give non-linear boundaries.
- Results: n/a.
- Relevance: classification (classifier 1).
- Limitation: needs scaling and tuning of C/γ.
- Citations: 31,693.

**C-13** — Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324
- Type: journal.
- Key idea: an ensemble of trees grown on bootstrap samples with random feature subsets at each split; prediction by majority vote; out-of-bag error estimate.
- Results: n/a.
- Relevance: classification (classifier 2).
- Limitation: impurity-based importances are biased.
- Citations: 128,496.

**C-14** — Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785–794). ACM. https://doi.org/10.1145/2939672.2939785
- Type: conference. My Crossref extraction printed only the main title "XGBoost"; the subtitle "A Scalable Tree Boosting System" is the published subtitle as commonly cited, so confirm it on the ACM DL page.
- Key idea: regularized objective Σ l(yᵢ, ŷᵢ) + Σ_k Ω(f_k), with Ω(f) = γT + ½λ‖w‖², optimized by a second-order (gradient/Hessian) additive tree boosting.
- Results: n/a.
- Relevance: classification (classifier 3).
- Limitation: many hyperparameters, so it risks overfitting on ~1.9k samples unless validation-tuned.
- Citations: 53,634.

### Application studies (benign vs malignant breast US, handcrafted features + ML)

**C-17** — Gómez Flores, W., Pereira, W. C. A., & Infantosi, A. F. C. (2015). Improving classification performance of breast lesions on ultrasonography. *Pattern Recognition, 48*(4), 1125–1136. https://doi.org/10.1016/j.patcog.2014.06.006
- Type: journal. Metadata verified in Crossref. **Content not read**: the abstract was inaccessible (see Q1 Gaps), so dataset, method, results and protocol are all unknown.
- Relevance: likely central for morphology + texture feature evaluation and selection by the BUS-BRA authors' group; get the full text.
- Citations: 93 (Crossref); OpenAlex 114; Semantic Scholar 105.

**C-18** — Rodríguez-Cristerna, A., Gómez-Flores, W., & de Albuquerque Pereira, W. C. (2018). A computer-aided diagnosis system for breast ultrasound based on weighted BI-RADS classes. *Computer Methods and Programs in Biomedicine, 153*, 33–40. https://doi.org/10.1016/j.cmpb.2017.10.004
- Type: journal. Dataset: 1,128 biopsy-proven lesions (781 benign, 347 malignant) with BI-RADS 2–5. Task: benign/malignant classification (plus 3-class weighted BI-RADS).
- Method: random forest trained on BI-RADS-weighted classes vs on pathological classes.
- Results (Abstract): see Q2.
- Protocol: not stated in the abstract. Patient-level: not stated.
- Relevance: classification (RF on BUS; class-imbalance handling; Related work).
- Limitation: BI-RADS is used in the target definition, which conflicts with our rule 4 if adapted; feature set not described in the abstract.
- Citations: 30.

**C-20** — Shan, J., Alam, S. K., Garra, B., Zhang, Y., & Ahmed, T. (2016). Computer-aided diagnosis for breast ultrasound using computerized BI-RADS features and machine learning methods. *Ultrasound in Medicine & Biology, 42*(4), 980–988. https://doi.org/10.1016/j.ultrasmedbio.2015.11.016
- Type: journal. Dataset: 283 pathology-proven lesions. Task: benign/malignant classification.
- Method: computerized BI-RADS lexicon features; bottom-up wrapper selection; DT, ANN, RF, SVM.
- Results (Abstract): SVM AUC 0.84 / accuracy 77.7%; RF accuracy 78.5% / AUC 0.83.
- Protocol: 10-fold CV. Patient-level: not stated.
- Relevance: feature extraction + selection + classification (closest analogue to our pipeline; Related work + Discussion).
- Limitation: small dataset; selection nesting not stated.
- Citations: 136.

**C-21** — Wu, W.-J., & Moon, W. K. (2008). Ultrasound breast tumor image computer-aided diagnosis with texture and morphological features. *Academic Radiology, 15*(7), 873–880. https://doi.org/10.1016/j.acra.2008.01.010
- Type: journal. Dataset: 210 images (120 benign, 90 malignant). Task: benign/malignant classification.
- Method: level-set segmentation; autocovariance texture + solidity; SVM.
- Results (Abstract): ACC 92.86%, SEN 94.44%, SPE 91.67%.
- Protocol: not stated in the abstract. Patient-level: not stated (likely the same one-image-per-patient database as C-23; inference).
- Relevance: feature extraction (solidity + texture) and classification (SVM).
- Limitation: small, older, single-system data.
- Citations: 55.

**C-22** — Alvarenga, A. V., Infantosi, A. F. C., Pereira, W. C. A., & Azevedo, C. M. (2012). Assessing the combined performance of texture and morphological parameters in distinguishing breast tumors in ultrasound images. *Medical Physics, 39*(12), 7350–7358. https://doi.org/10.1118/1.4766268
- Type: journal. Dataset: size not in the abstract. Task: benign/malignant classification.
- Method: LDA on combinations of up to 5 morphological + texture parameters.
- Results (Abstract): about 85% correct with nrv, con, std, R, asm(i); nrv was the best single parameter.
- Protocol: not stated in the abstract. Patient-level: not stated.
- Relevance: feature extraction (convex-hull-based shape + GLCM).
- Limitation: exhaustive small-subset search, so there is an optimistic-bias risk.
- Citations: 25.

**C-23** — Chang, R.-F., Wu, W.-J., Moon, W. K., & Chen, D.-R. (2005). Automatic ultrasound segmentation and morphology based diagnosis of solid breast tumors. *Breast Cancer Research and Treatment, 89*(2), 179–185. https://doi.org/10.1007/s10549-004-2043-z
- Type: journal. Dataset: 210 images, one per patient (ATL HDI 3000). Task: segmentation + benign/malignant classification.
- Method: level-set segmentation; 6 morphological features; SVM.
- Results (Abstract): ACC 90.95%, SEN 88.89%, SPE 92.5%, PPV 89.89%, NPV 91.74%.
- Protocol: CV scheme not stated in the abstract. **Patient-level: yes by design** (one image per patient).
- Relevance: feature extraction (morphology rationale: scanner independence).
- Limitation: single scanner; seminal but older.
- Citations: 170.

**C-26** — Cheng, H. D., Shan, J., Ju, W., Guo, Y., & Zhang, L. (2010). Automated breast cancer detection and classification using ultrasound images: A survey. *Pattern Recognition, 43*(1), 299–317. https://doi.org/10.1016/j.patcog.2009.05.012
- Type: journal (survey). Metadata verified; **content not read**.
- Relevance: background citation for the classical BUS CAD pipeline (preprocessing → segmentation → features → selection → classification); Introduction.
- Citations: 624.

(IDs C-1 to C-26 are all used; C-15 to C-26 were numbered in the order they were verified.)

---

## Unverified / excluded

- **Mikolaj, K., Lin, M., Bashir, Z., Svendsen, M. B. S., Tolsgaard, M., Nymark, A., & Feragen, A. (2023). Removing confounding information from fetal ultrasound images.** arXiv:2303.13918.
  - What was checked: arXiv metadata only. A Crossref title search found no peer-reviewed version.
  - Content: inpainting of text/calipers in fetal US.
  - Status: preprint; it could be cited only as a preprint, if at all. Its content is only known via C-24, which cites it.
- **Zhang, Y., Jiang, N., Xie, Z., Cao, J., & Teng, Y. Ultrasonic image's annotation removal: A self-supervised Noise2Noise approach.** arXiv:2307.04133.
  - Crossref also lists *AI Medicine*, 1(1), 2024, DOI 10.53941/aim.2024.100004 (pages unknown), and a Research Square preprint, DOI 10.21203/rs.3.rs-3826717/v1.
  - Excluded because the venue's peer-review standing was not assessed, and the US body part (reportedly thyroid in a search snippet) and results were not read from the paper.
- **Byra et al. (2017), "Added value of morphological features to breast lesion diagnosis in ultrasound", arXiv:1706.01855.** Surfaced in a search; no peer-reviewed version was found or verified. It was also the only (secondary) source describing C-17's conclusions, so those claims are not used.
- **Michailovich, O. V., & Tannenbaum, A. (2006). Despeckling of medical ultrasound images. *IEEE Transactions on Ultrasonics, Ferroelectrics, and Frequency Control, 53*(1), 64–78. https://doi.org/10.1109/TUFFC.2006.1588392**
  - Metadata verified in Crossref (364 citations), but the content was not read and it is not breast-specific.
  - Usable as a general despeckling citation only after reading.
- **PMC7547332**, "A benign and malignant breast tumor classification method via efficiently combining texture and morphological features on ultrasound images". Seen in search results; not verified. It appears to be in a Hindawi journal; check for retraction/predatory concerns before any use. Excluded.
