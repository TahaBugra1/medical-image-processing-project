# E: Deep learning classification of breast ultrasound lesions (transfer learning and multi-task segmentation + classification)

Scope: benign vs malignant classification of breast US with CNNs / transfer learning, multi-task (seg + cls) models, and the foundational and statistical references for our Method section. BUS-BRA-based studies, segmentation architectures and classical feature/selection methods are excluded because other researchers cover them.

Verification method (applies to every record in the main list): bibliographic fields were checked against the Crossref REST API record (`https://api.crossref.org/works/<DOI>`) and, for biomedical papers, against the PubMed record (E-utilities efetch). The EfficientNet record was checked on the PMLR proceedings page. Numbers come from the paper's own abstract (via PubMed) or from the full text where noted. "Abstract only" means I could not read the full text. Citation counts are Crossref `is-referenced-by-count` values retrieved on 2026-12-07. They are only approximate (Europe PMC gave 11 for E-10, Crossref gave 81).

Overall: 16 records verified (10 application/multi-task + 6 foundational/statistical) plus 1 dataset reference (E-17, BUSI). This is more than the 8–11 target because the brief asked for 3 foundational and 3 statistical references in addition to the application studies. Priority core: E-1, E-2, E-3, E-4, E-5 (application); E-8, E-9, E-10 (multi-task); E-11 to E-16 (Method). E-6, E-7 are optional extras.

---

## Q1. How do end-to-end CNNs compare with handcrafted-feature + ML pipelines on breast US where both are reported?

### Takeaway
In the verified studies that report both, deep features from an ImageNet-pretrained CNN beat handcrafted features. The best results come from **fusing** deep and handcrafted features, not from either alone. On small datasets (a few hundred images), pretrained CNN features with feature selection and an SVM matched or beat end-to-end fine-tuning. This supports our plan to compare a classical pipeline (handcrafted + deep features → selection → SVM/RF) with an end-to-end CNN.

### Cited Findings
- **E-4 Antropova, Huynh & Giger (2017), Medical Physics.** The paper pools low- to mid-level features from a pretrained CNN (VGG19) and fuses them with handcrafted radiomic CADx features. It is tested on US (1,125 lesions), DCE-MRI and FFDM. The US fusion AUC is 0.90 (se = 0.01) (Abstract). CNN (max-pool) features alone reach AUC 0.87 (se = 0.01) (Table 2, full text). The handcrafted-only AUC appears only graphically (Fig. 5 / Fig. 6, no number in the text). Classifiers were compared with DeLong tests and Bonferroni-Holm correction (Section 5, Fig. 5 caption). Protocol: 5-fold CV, evaluated per patient. The US set is described as "1125 unique breast lesions (patients)" (Sec. 2.B), so it has one lesion per patient. Whether the folds were split by patient is not stated explicitly, but this design makes the folds patient-disjoint. Input was ROIs (2,393 ROIs; 967 benign / 158 malignant lesions, Table 1). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/28681390/); [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5646225/); [DOI](https://doi.org/10.1002/mp.12453)
- **E-5 Daoud et al. (2020), Sensors.** Features from all VGG19 convolution blocks ("CONV" features) with mRMR + backward-elimination selection and an RBF-SVM reach mean accuracy 94.2%, sensitivity 93.3% and specificity 94.9% (Abstract). Combining CONV with handcrafted morphological features gives 96.1% / 95.7% / 96.3% (Abstract). The abstract states that CONV and CONV+morphological "outperform the handcrafted texture and morphological features as well as the fine-tuned VGG19 model". The per-method numbers are in Table 5, which is an image I could not extract, so only the ranking is verified. Performance of the CONV features "degrades substantially when the features selection algorithm is not applied" (Abstract). External test on 163 UDIAT images (Dataset B): CONV reaches 93.3% accuracy, 90.7% sensitivity, 94.5% specificity; CONV+morphological reaches 95.1%, 94.4%, 95.4% (Sec. 3.4, text). Protocol: 10-fold CV on 380 images from 380 patients ("For each patient, one BUS image was acquired"), biopsy-proven labels, input = tumor bounding box + 30 px margin. — [PubMed](https://pubmed.ncbi.nlm.nih.gov/33265900/); [MDPI full text](https://www.mdpi.com/1424-8220/20/23/6838); [DOI](https://doi.org/10.3390/s20236838)
- **E-2 Byra et al. (2019), Medical Physics.** On the small public sets the method is deep features from an ImageNet CNN fed to an SVM (10-fold case-based CV, inner 5-fold CV for SVM hyperparameters). It reaches AUC 0.893 on UDIAT (FC features + matching layer) and 0.881 on OASBUD (Table 2, full text). The abstract gives "around 0.890" for these datasets. — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8544811/); [DOI](https://doi.org/10.1002/mp.13361)
- **E-6 Moon et al. (2020), CMPB (abstract only).** The abstract motivates its CNN ensemble by saying that "handcrafted features are hard to design" in conventional CAD. It reports no head-to-head handcrafted baseline in the abstract. — [PubMed](https://pubmed.ncbi.nlm.nih.gov/32007839/)

### Inferences
- E-4 and E-5 both show that **fusion > deep-only > handcrafted-only**. This matches the hypothesis behind our classical pipeline and gives a published precedent for adding deep features to handcrafted ones.
- E-5 suggests that with ~400 images, deep features + feature selection + SVM can beat end-to-end fine-tuning. BUS-BRA (1,875 images) is larger, so the end-to-end CNN may close this gap. We should not assume either direction and should test it with DeLong (as E-4 did).
- Both E-4 and E-5 apply feature selection. E-5 explicitly does selection inside CV, but the abstract does not say whether selection was nested (fit on training folds only). We should cite our nested-pipeline design as a methodological strength.

### Gaps
- I found no verified breast-US study in scope that compares a modern end-to-end CNN (e.g., EfficientNet/ResNet fine-tuned) with a handcrafted radiomics pipeline on the same patient-level folds with significance testing. E-5's numeric Table 5 values could not be extracted (table is an image).
- E-4's handcrafted-only US AUC is shown only in a figure, so I did not report a number.

---

## Q2. Does multi-task (segmentation + classification) learning improve classification?

### Takeaway
All three verified multi-task studies report that joint segmentation + classification beats single-task counterparts. The size of the gain varies widely: about +2.5 percentage points accuracy on a 2D public set (E-9), "close to 15%" on a curated BUSI (E-10), and a qualitative improvement on 3D ABUS (E-8). All numbers below are abstract-level. The evidence is positive but comes from small datasets and single-site evaluations.

### Cited Findings
- **E-8 Zhou et al. (2021), Medical Image Analysis.** An encoder-decoder segmentation sub-network is combined with a lightweight multi-scale classification sub-network. Iterative training refines feature maps using probability maps from previous iterations. On 170 3D ABUS volumes from 107 patients, the abstract says the multi-task framework "improves tumor segmentation and classification over the single-task learning counterparts". No numbers are given in the abstract (abstract only). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/33676100/); [DOI](https://doi.org/10.1016/j.media.2020.101918)
- **E-9 Zhang et al. (2021), IJCARS (SHA-MTL).** A dense CNN encoder and an upsampling decoder are connected by attention-gated (soft attention) units, with hard attention to the lesion. Versus the single-task model, classification accuracy rose by 2.45% and F1 by 3.82%; segmentation sensitivity rose by 2.27% and Dice by 1.19% (Abstract). Protocol: "cross-validation experiments" on "a public BUS image dataset". The dataset is not named in the abstract (abstract only). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/34254225/); [DOI](https://doi.org/10.1007/s11548-021-02445-7)
- **E-10 Aumente-Maestro, Díez & Remeseiro (2025), CMPB.** This is an end-to-end multi-task framework. The authors analyzed BUSI, identified irregularities including duplicated images, and built a duplicate-detection algorithm to curate the data. The multi-task model shows "improvements close to 15% in segmentation and classification" over single-task approaches, with "statistically significant enhancements" over the state of the art (Abstract). It also trains on non-tumor images, unlike many prior works (abstract only; the ScienceDirect full text returned HTTP 403). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/39647406/); [DOI](https://doi.org/10.1016/j.cmpb.2024.108540)

### Inferences
- If our CNN shares an encoder with the U-Net segmentation branch, E-8 to E-10 justify trying a multi-task variant. In the article it would be a secondary or optional experiment. The expected gain is modest (a few points) on a 2D dataset.
- E-10's BUSI duplicate finding is a strong argument in our Introduction/Discussion for using BUS-BRA with its official patient-level folds.

### Gaps
- I could not read the full texts of E-8, E-9 or E-10. Absolute AUC/accuracy values, the dataset name in E-9, and whether splits were patient-level are unknown. The number of BUSI duplicates found by E-10 is unknown. A second-hand summary cited "450 consistent images", but I did not take it from the paper itself, so I am not reporting it.

---

## Q3. Does using the lesion ROI vs the whole image affect classification performance?

### Takeaway
Most classic transfer-learning studies classify **radiologist-provided ROI crops**: E-1, E-2, E-4 and E-5 all crop around the lesion with a margin. Large-scale systems (E-3) use whole images. The verified literature contains no clean, controlled ROI-vs-whole-image ablation. There are two indirect signals. E-6 reports that "more image information improves the prediction performance". E-7's heatmaps found that the mass itself was not the region the CNN relied on.

### Cited Findings
- **E-1 Han et al. (2017):** input is "semi-automatically segmented lesions"; "target regions of interest (ROIs) were selected by radiologists", which the authors list as a limitation (Abstract). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/28753132/)
- **E-2 Byra et al. (2019):** images were "cropped with a fixed exterior margin of 30 pixels using the region of interest (ROI) provided by the radiologist" (Methods, full text). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8544811/)
- **E-5 Daoud et al. (2020):** ROI = smallest box containing the tumor + 30 px on each side (Methods, full text). — [MDPI](https://www.mdpi.com/1424-8220/20/23/6838)
- **E-6 Moon et al. (2020):** the method fuses "different image content representations". The abstract concludes that "different image content representations ... affect the prediction performance", "more image information improves the prediction performance", and "the tumor shape feature can improve the diagnostic effect" (Abstract; the controlled comparison is in the full text, which I could not read). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/32007839/)
- **E-7 Tanaka et al. (2019):** heat maps indicated that "the breast masses themselves were not detected by the CNN as important regions for correct mass classification" (Abstract). — [PubMed](https://pubmed.ncbi.nlm.nih.gov/31645021/)
- **E-3 Shen et al. (2021):** the system works on whole (cropped-to-breast) B-mode and Doppler images at breast/exam level, not on lesion ROIs (Methods, full text). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8463596/)

### Inferences
- Classifying a lesion ROI with a margin (as E-2/E-5 do) is the standard. It is compatible with our pipeline, where the segmentation output or GT mask defines the ROI. A margin keeps the posterior acoustic features (below the lesion) and the lesion boundary, which our CLAUDE.md rule 6 treats as diagnostic.
- E-7 shows that CNNs may rely on peri-lesional context. This is a reason to (a) include a margin and (b) inspect our model with Grad-CAM (E-12).
- A small ROI-crop vs whole-image ablation on BUS-BRA would be a genuine contribution, because the verified literature lacks a controlled comparison.

### Gaps
- I found no full-text-verified, controlled ROI vs whole-image comparison on breast US. E-6's comparison exists, but I could read only its abstract.

---

## Q4. Which studies report patient-level splits, and how large is the gap when they don't?

### Takeaway
Only E-3 (Shen 2021) states an explicit patient-disjoint split ("Each patient was included in only one of the three sets"). E-2, E-4 and E-5 are patient-disjoint **by construction** (one lesion/image per patient). E-1, E-6 (on BUSI), E-7 and the multi-task studies do not state it in the material I could read. E-1 and E-7 use multiple images per patient or mass, so leakage is possible unless the split is by patient. E-7 at least classifies at the mass level. I found **no verified breast-US study that quantifies** the performance gap between image-level and patient-level splitting.

### Cited Findings
| ID | Patient-level split? | Evidence |
|---|---|---|
| E-1 Han 2017 | not stated (abstract only); 7,408 images from 5,151 patients, so multiple images per patient | [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/28753132/) |
| E-2 Byra 2019 | yes, by construction: 882 masses, "one mass per patient", single train/val/test split 582/150/150; UDIAT/OASBUD use 10-fold "case-based" CV | [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8544811/) |
| E-3 Shen 2021 | **yes, explicit**: "Each patient was included in only one of the three sets"; internal test = 44,755 exams / 25,003 patients | [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8463596/) |
| E-4 Antropova 2017 | effectively yes: 1,125 lesions = patients, evaluated "by patient", 5-fold CV; fold-by-patient not stated explicitly | [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5646225/) |
| E-5 Daoud 2020 | effectively yes: one image per patient (380/380), 10-fold CV | [MDPI](https://www.mdpi.com/1424-8220/20/23/6838) |
| E-6 Moon 2020 | not stated (abstract only); BUSI has no patient IDs | [PubMed](https://pubmed.ncbi.nlm.nih.gov/32007839/) |
| E-7 Tanaka 2019 | not stated in abstract; multiple views per mass, classification is at mass level, independent test set of 154 masses | [PubMed](https://pubmed.ncbi.nlm.nih.gov/31645021/) |
| E-8 Zhou 2021 | not stated in abstract (170 volumes / 107 patients) | [PubMed](https://pubmed.ncbi.nlm.nih.gov/33676100/) |
| E-9 Zhang 2021 | not stated (abstract only) | [PubMed](https://pubmed.ncbi.nlm.nih.gov/34254225/) |
| E-10 Aumente-Maestro 2025 | patient IDs not available in BUSI; the authors detected and removed **duplicated images** to reduce bias | [PubMed](https://pubmed.ncbi.nlm.nih.gov/39647406/) |

### Inferences
- Duplicates in BUSI (E-10) and multi-image-per-patient datasets without stated patient-level splitting (E-1) make it hard to compare high published accuracies across studies. Our use of BUS-BRA's official patient-level folds avoids this, and the article should say so explicitly.
- Studies with very high reported accuracy on BUSI (e.g., E-6: 94.62% accuracy, AUC 0.9711) should be presented cautiously in Related Work for this reason.

### Gaps
- **Size of the leakage gap:** I found no peer-reviewed breast-US study that quantifies image-level vs patient-level inflation. The search surfaced an OCT study (Tampu et al., "Inflation of test accuracy due to data leakage in deep learning-based classification of OCT images", arXiv 2202.12267) reporting MCC inflation of 0.07–0.43. I did **not** verify its peer-reviewed version, and it is a different modality, so it is in the Unverified list below. A 2026 *Diagnostics* "patient-leakage-aware benchmark" also appeared in search, but it uses BUS-BRA (out of scope) and I did not verify it.

---

## Verified source records

Format for each record: ID · APA 7 reference · DOI · type · dataset · task · method · results (with source location) · protocol / patient-level · relevance · limitation · citations (Crossref, 2026-12-07).

### Application studies (CNN / transfer learning)

**E-1**
- **APA:** Han, S., Kang, H.-K., Jeong, J.-Y., Park, M.-H., Kim, W., Bang, W.-C., & Seong, Y.-K. (2017). A deep learning framework for supporting the classification of breast lesions in ultrasound images. *Physics in Medicine & Biology, 62*(19), 7714–7728. https://doi.org/10.1088/1361-6560/aa82ec
- **Type:** journal · **Dataset:** private (Samsung / Korea), 7,408 images, 5,151 patients, 4,254 benign / 3,154 malignant, biopsy-proven · **Task:** classification
- **Method:** GoogLeNet trained on semi-automatically segmented lesion ROIs (radiologist-selected), with histogram equalization, cropping and margin augmentation. Trained with and without augmentation.
- **Results (Abstract):** AUC > 0.9 for both variants; accuracy ≈ 0.90, sensitivity 0.86, specificity 0.96.
- **Protocol / patient-level:** split not described in abstract; **not stated** (abstract only).
- **Relevance:** Introduction / Related Work: early large-scale CNN on breast US.
- **Limitation:** ROIs require radiologist localization; split protocol not visible.
- **Citations:** 328.

**E-2**
- **APA:** Byra, M., Galperin, M., Ojeda-Fournier, H., Olson, L., O'Boyle, M., Comstock, C., & Andre, M. (2019). Breast mass classification in sonography with transfer learning using a deep convolutional neural network and color conversion. *Medical Physics, 46*(2), 746–755. https://doi.org/10.1002/mp.13361
- **Type:** journal · **Dataset:** private (882 masses, UCSD) + UDIAT Dataset B (163 images) + OASBUD (100 masses) · **Task:** classification
- **Method:** ImageNet-pretrained CNN (VGG19) with transfer learning, comparing deep features + classifier against fine-tuning. Introduces a trainable "matching layer" that converts grayscale US to RGB to make better use of ImageNet weights. Compared with 4 radiologists using BI-RADS.
- **Results:** main test set (150 cases), best = fine-tuning + matching layer: AUC 0.936 ± 0.019, acc 0.887 ± 0.028, sens 0.848 ± 0.039, spec 0.897 ± 0.035 (Table 1). Radiologists' AUC ranged 0.806–0.882 (Abstract). UDIAT: AUC 0.893 / acc 0.840 / sens 0.851 / spec 0.834 (FC features + ML, Table 2). OASBUD: AUC 0.881 (Table 2). Color conversion increased AUC for every transfer method (Abstract).
- **Protocol / patient-level:** single train/val/test split (582/150/150) with one mass per patient, so **yes by construction**. UDIAT/OASBUD: 10-fold case-based CV.
- **Relevance:** Method (grayscale → 3-channel for ImageNet encoders, a design choice we also make); Related Work; Results discussion (UDIAT benchmark).
- **Limitation:** small test set (150); radiologist ROI required; single split on main set.
- **Citations:** 230.

**E-3**
- **APA:** Shen, Y., Shamout, F. E., Oliver, J. R., Witowski, J., Kannan, K., Park, J., Wu, N., Huddleston, C., Wolfson, S., Millet, A., Ehrenpreis, R., Awal, D., Tyma, C., Samreen, N., Gao, Y., Chhor, C., Gandhi, S., Lee, C., Kumari-Subaiya, S., . . . Geras, K. J. (2021). Artificial intelligence system reduces false-positive findings in the interpretation of breast ultrasound exams. *Nature Communications, 12*(1), Article 5645. https://doi.org/10.1038/s41467-021-26023-2
- **Type:** journal · **Dataset:** NYU Breast Ultrasound Dataset (288,767 exams, 5,442,907 B-mode + Doppler images, 143,203 patients); external BUSI · **Task:** breast-level malignancy classification
- **Method:** weakly supervised deep network on whole US images, aggregated to breast/exam level with pathology-derived labels. Retrospective reader study with 10 radiologists. External validation on BUSI.
- **Results (Abstract):** test AUROC 0.976 on 44,755 exams (95% CI 0.972–0.980, Results). Reader study: AI AUROC 0.962 vs radiologists 0.924 ± 0.02. With AI assistance, false-positive rate fell by 37.3% and requested biopsies by 27.8% at the same sensitivity.
- **Protocol / patient-level:** **yes, explicit** ("Each patient was included in only one of the three sets", Results/Datasets).
- **Relevance:** Introduction (clinical motivation: US false positives); Related Work (state-of-the-art scale); Discussion (patient-disjoint best practice).
- **Limitation:** single institution for development; uses whole images and exam-level labels, so not directly comparable to lesion-ROI studies; private data.
- **Citations:** 265.

**E-4**
- **APA:** Antropova, N., Huynh, B. Q., & Giger, M. L. (2017). A deep feature fusion methodology for breast cancer diagnosis demonstrated on three imaging modality datasets. *Medical Physics, 44*(10), 5162–5171. https://doi.org/10.1002/mp.12453
- **Type:** journal · **Dataset:** private US (1,125 lesions/patients; 967 benign / 158 malignant) + DCE-MRI + FFDM · **Task:** classification
- **Method:** low- to mid-level features are pooled from pretrained VGG19 and fused with handcrafted radiomic CADx features. SVM classifiers (hyperparameters set by inner 5-fold grid search). Compared with DeLong tests and Bonferroni-Holm correction.
- **Results:** US fusion AUC 0.90 (se 0.01) (Abstract); deep features alone AUC 0.87 (se 0.01) (Table 2); fusion significantly better than previous CADx (Abstract).
- **Protocol / patient-level:** 5-fold CV, evaluated by patient. One lesion per patient, so **effectively yes**; explicit fold-by-patient not stated.
- **Relevance:** Related Work and Results discussion (handcrafted vs deep vs fusion); Method (DeLong usage precedent).
- **Limitation:** strong class imbalance (158 malignant); handcrafted-only AUC only in a figure; single institution.
- **Citations:** 351.

**E-5**
- **APA:** Daoud, M. I., Abdel-Rahman, S., Bdair, T. M., Al-Najar, M. S., Al-Hawari, F. H., & Alazrai, R. (2020). Breast tumor classification in ultrasound images using combined deep and handcrafted features. *Sensors, 20*(23), Article 6838. https://doi.org/10.3390/s20236838
- **Type:** journal (MDPI, open access) · **Dataset:** private Jordan University Hospital (380 images / 380 patients; 217 benign / 163 malignant, biopsy) + external UDIAT Dataset B (163 images) · **Task:** classification
- **Method:** deep features are extracted from pretrained VGG19 at six levels. Two-phase selection (mRMR ranking + backward elimination) is followed by an RBF-SVM. Deep features are combined with handcrafted texture and morphological features. Baseline: fine-tuned VGG19.
- **Results:** CONV features: acc 94.2%, sens 93.3%, spec 94.9%. CONV+morphological: 96.1% / 95.7% / 96.3% (Abstract). Both beat handcrafted-only and fine-tuned VGG19 (Abstract; per-method numbers in Table 5, not extractable). External UDIAT: CONV+morph acc 95.1%, sens 94.4%, spec 95.4% (Sec. 3.4).
- **Protocol / patient-level:** 10-fold CV; one image per patient, so **effectively yes**.
- **Relevance:** **Most directly analogous to our classical pipeline** (deep + handcrafted → selection → SVM). Related Work, Method, Results discussion.
- **Limitation:** small dataset; no AUC values in text; requires a manual ROI.
- **Citations:** 54.

**E-6** (optional extra)
- **APA:** Moon, W. K., Lee, Y.-W., Ke, H.-H., Lee, S. H., Huang, C.-S., & Chang, R.-F. (2020). Computer-aided diagnosis of breast ultrasound images using ensemble learning from convolutional neural networks. *Computer Methods and Programs in Biomedicine, 190*, Article 105361. https://doi.org/10.1016/j.cmpb.2020.105361
- **Type:** journal · **Dataset:** private SNUH (1,687 tumors: 953 benign / 734 malignant) + BUSI · **Task:** classification
- **Method:** an ensemble of VGGNet, ResNet and DenseNet trained on fused images that combine different image-content representations (e.g., tumor shape and surrounding information).
- **Results (Abstract):** private: acc 91.10%, sens 85.14%, spec 95.77%, precision 94.03%, F1 89.36%, AUC 0.9697. BUSI: acc 94.62%, sens 92.31%, spec 95.60%, precision 90%, F1 91.14%, AUC 0.9711. Note: the abstract says "697 tumors including 437 benign, 210 malignant and 133 normal", and those counts add up to 780. The inconsistency is in the abstract itself.
- **Protocol / patient-level:** **not stated** (abstract only).
- **Relevance:** Related Work (ensembles, BUSI benchmark); Q3 (image-content representation affects performance).
- **Limitation:** abstract-level information only; BUSI duplicates/no patient IDs (see E-10).
- **Citations:** 241.

**E-7** (optional extra)
- **APA:** Tanaka, H., Chiu, S.-W., Watanabe, T., Kaoku, S., & Yamaguchi, T. (2019). Computer-aided diagnosis system for breast ultrasound images using deep learning. *Physics in Medicine & Biology, 64*(23), 235013. https://doi.org/10.1088/1361-6560/ab5093
- **Type:** journal · **Dataset:** private multicenter (JABTS trial), 1,536 masses (897 malignant / 639 benign), pathology-confirmed · **Task:** classification
- **Method:** an ensemble of fine-tuned VGG19 and ResNet152 trained on balanced, augmented data. Mass-level classification aggregates all views of a mass. Heat maps are used for interpretability.
- **Results (Abstract):** independent test (154 masses, 77/77): sensitivity 90.9% (95% CI 84.5–97.3), specificity 87.0% (79.5–94.5), AUC 0.951 (0.916–0.987).
- **Protocol / patient-level:** independent test set at mass level; patient-level **not stated** in abstract.
- **Relevance:** Related Work; Discussion of Grad-CAM-type explanations (CNN focused outside the mass).
- **Limitation:** balanced test set does not reflect prevalence; abstract only.
- **Citations:** 118.

### Multi-task (segmentation + classification)

**E-8**
- **APA:** Zhou, Y., Chen, H., Li, Y., Liu, Q., Xu, X., Wang, S., Yap, P.-T., & Shen, D. (2021). Multi-task learning for segmentation and classification of tumors in 3D automated breast ultrasound images. *Medical Image Analysis, 70*, Article 101918. https://doi.org/10.1016/j.media.2020.101918
- **Type:** journal · **Dataset:** private 3D ABUS, 170 volumes / 107 patients · **Task:** joint segmentation + classification
- **Method:** a shared framework with an encoder-decoder segmentation sub-network and a lightweight multi-scale classification sub-network. Iterative training refines feature maps using probability maps from earlier iterations, to handle fuzzy boundaries.
- **Results (Abstract):** improves both segmentation and classification over single-task counterparts. **No numeric values in the abstract** (abstract only).
- **Protocol / patient-level:** not stated (abstract only).
- **Relevance:** Related Work (multi-task rationale), Discussion.
- **Limitation:** 3D ABUS, not 2D handheld US; small cohort.
- **Citations:** 347.

**E-9**
- **APA:** Zhang, G., Zhao, K., Hong, Y., Qiu, X., Zhang, K., & Wei, B. (2021). SHA-MTL: Soft and hard attention multi-task learning for automated breast cancer ultrasound image segmentation and classification. *International Journal of Computer Assisted Radiology and Surgery, 16*(10), 1719–1725. https://doi.org/10.1007/s11548-021-02445-7
- **Type:** journal · **Dataset:** "a public BUS image dataset" (name not given in abstract) · **Task:** joint segmentation + binary classification
- **Method:** a dense CNN encoder and an upsampling decoder linked by attention-gated (soft attention) units, plus hard attention to the lesion region. The classification head shares the encoder.
- **Results (Abstract):** versus single-task, accuracy +2.45% and F1 +3.82% (classification); sensitivity +2.27% and Dice +1.19% (segmentation).
- **Protocol / patient-level:** cross-validation; patient-level **not stated** (abstract only).
- **Relevance:** Related Work; supports an optional multi-task variant sharing our U-Net encoder.
- **Limitation:** only relative gains reported in abstract; dataset unnamed in abstract.
- **Citations:** 77.

**E-10**
- **APA:** Aumente-Maestro, C., Díez, J., & Remeseiro, B. (2025). A multi-task framework for breast cancer segmentation and classification in ultrasound imaging. *Computer Methods and Programs in Biomedicine, 260*, Article 108540. https://doi.org/10.1016/j.cmpb.2024.108540
- **Type:** journal (epub Dec 2024; issue March 2025) · **Dataset:** BUSI, curated (duplicates removed) · **Task:** joint segmentation + classification (including non-tumor images)
- **Method:** an end-to-end multi-task network that exploits correlations between the classification and segmentation tasks. Includes a systematic analysis of BUSI irregularities and an algorithm for detecting duplicated images.
- **Results (Abstract):** "improvements close to 15% in segmentation and classification" over single-task approaches; statistically significant gains over the state of the art.
- **Protocol / patient-level:** BUSI has no patient IDs; de-duplication used instead. Details unknown (abstract only; full text returned 403).
- **Relevance:** Related Work (multi-task); **Introduction/Discussion: data-quality and leakage problems in BUSI**, which motivate using BUS-BRA with patient-level folds.
- **Limitation:** abstract-level numbers only; BUSI-only.
- **Citations:** 81 (Crossref; Europe PMC reports 11).

### Foundational references (Method)

**E-11**
- **APA:** Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. In K. Chaudhuri & R. Salakhutdinov (Eds.), *Proceedings of the 36th International Conference on Machine Learning* (Vol. 97, pp. 6105–6114). PMLR. https://proceedings.mlr.press/v97/tan19a.html
- **DOI:** none (PMLR) · **Type:** conference · **Verified:** PMLR page metadata (title, authors, pages 6105–6114, vol. 97, editors Chaudhuri & Salakhutdinov).
- **Relevance:** Method: backbone of the end-to-end CNN classifier.

**E-12**
- **APA:** Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. In *2017 IEEE International Conference on Computer Vision (ICCV)* (pp. 618–626). IEEE. https://doi.org/10.1109/ICCV.2017.74
- **Type:** conference · **Verified:** Crossref. **Citations:** 21,317.
- **Relevance:** Method / Results: visual explanation of CNN decisions (cf. E-7's finding that CNNs attend outside the mass).

**E-13**
- **APA:** Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K., & Fei-Fei, L. (2009). ImageNet: A large-scale hierarchical image database. In *2009 IEEE Conference on Computer Vision and Pattern Recognition* (pp. 248–255). IEEE. https://doi.org/10.1109/CVPR.2009.5206848
- **Type:** conference · **Verified:** Crossref (authors listed there as "Kai Li" and "Li Fei-Fei"). **Citations:** 50,607.
- **Relevance:** Method: pretraining source for transfer learning.

### Statistical evaluation references (Method)

**E-14**
- **APA:** DeLong, E. R., DeLong, D. M., & Clarke-Pearson, D. L. (1988). Comparing the areas under two or more correlated receiver operating characteristic curves: A nonparametric approach. *Biometrics, 44*(3), 837–845. https://doi.org/10.2307/2531595
- **Type:** journal · **Verified:** Crossref (title, authors, Biometrics 44(3), Sept 1988). **Note:** the Crossref record lists only the start page "837". The end page 845 is the commonly cited value but was **not confirmed from a primary record here**; check on JSTOR before final submission. **Citations:** 21,247.
- **Relevance:** Method: comparing correlated AUCs of the classical pipeline vs the CNN on the same test cases. E-4 used it the same way.

**E-15**
- **APA:** Youden, W. J. (1950). Index for rating diagnostic tests. *Cancer, 3*(1), 32–35. https://doi.org/10.1002/1097-0142(1950)3:1<32::AID-CNCR2820030106>3.0.CO;2-3
- **Type:** journal · **Verified:** Crossref. **Citations:** 7,994.
- **Relevance:** Method: picking the threshold on validation folds via J = sensitivity + specificity − 1.

**E-16**
- **APA:** McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika, 12*(2), 153–157. https://doi.org/10.1007/BF02295996
- **Type:** journal · **Verified:** Crossref. **Citations:** 4,510.
- **Relevance:** Method: paired comparison of two classifiers' errors on the same cases at the chosen threshold.

### Dataset reference (supplementary; for citing BUSI when discussing E-3, E-6, E-9, E-10)

**E-17**
- **APA:** Al-Dhabyani, W., Gomaa, M., Khaled, H., & Fahmy, A. (2020). Dataset of breast ultrasound images. *Data in Brief, 28*, Article 104863. https://doi.org/10.1016/j.dib.2019.104863
- **Type:** journal (data article) · **Verified:** Crossref. **Citations:** 2,440. Shen et al. (E-3) describe BUSI as collected from 600 patients in Cairo, Egypt (E-3 full text).
- **Relevance:** Related Work / Discussion (most-used public breast-US set; no patient IDs; duplicates per E-10).

---

## Unverified (not for the main list)

- **Tampu, I. E., et al. (2022?) "Inflation of test accuracy due to data leakage in deep learning-based classification of OCT images"** (seen as arXiv 2202.12267 in search). It reports MCC inflation of 0.07–0.43 from improper splitting. *Reason:* the peer-reviewed venue/DOI was not checked against a primary record, and it is an OCT (out-of-modality) study. If cited for the leakage argument, verify first.
- **"Breast Ultrasound AI Under Dataset Shift: A Patient-Leakage-Aware Benchmark"** (Diagnostics, 2026, per search snippet). *Reason:* not verified, and it uses BUS-BRA (out of scope for this researcher; flag to the BUS-BRA researcher).
- **Daoud et al. (2020) Table 5 numeric values** and **E-10 duplicate counts / curated-set size** (a second-hand source said "450 consistent images"). *Reason:* not readable from the primary source; do not report.
- **DeLong et al. (1988) end page 845.** *Reason:* not present in the Crossref record; confirm on JSTOR.
