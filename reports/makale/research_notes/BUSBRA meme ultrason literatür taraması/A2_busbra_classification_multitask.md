# BUS-BRA: benign/malignant classification and multi-task (segmentation + classification) studies, 2023–2026

**How the search was done (2026-12-07).** The BUS-BRA dataset paper was checked against Crossref: Gómez-Flores, W., Gregorio-Calas, M. J., & Coelho de Albuquerque Pereira, W. (2024). BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems. *Medical Physics, 51*(4), 3110–3123. https://doi.org/10.1002/mp.16812. It was published online on 2023-11-08. The DOI given in the brief is correct. Its citation count is 194 on Crossref and 267 on OpenAlex (OpenAlex ID W4388491525). The Semantic Scholar citations endpoint returned 234 citing records. I filtered these by title for classification, multi-task, BI-RADS, device and feature terms (about 110 candidates), then read abstracts for about 30 of them through the Semantic Scholar batch API, Crossref and Europe PMC. Every included record was checked against Crossref metadata. Full text was read where it was open access (MDPI, PMC). OpenAlex's `cites:` listing could not be used because the anonymous daily API budget was exhausted ("Rate limit exceeded … Insufficient budget"), so the enumeration rests on Semantic Scholar alone. ScienceDirect (403) and IEEE Xplore (empty page) blocked automated fetching.

Notes on terms used below:
- Citation counts come from Semantic Scholar (S2) or Crossref (CR) as of 2026-12-07.
- "Patient-level" means no patient appears in more than one of train, validation and test. The official BUS-BRA folds are patient-level by design.

---

## Q1. Which peer-reviewed studies (2023–2026) run benign/malignant classification or multi-task experiments on BUS-BRA, and what are their methods, results and protocols?

### Takeaway
Ten studies were confirmed (records below). Their protocols vary widely:
- **Official 5-fold patient-level partitions:** one study (AC-1).
- **Explicitly patient-level single split:** one study (AC-2).
- **Claims patient-level splitting but treats every BUS-BRA image as a separate patient:** one study (AC-3).
- **Random or unstated splits:** the rest.

The headline numbers move in step with protocol rigour. Full-frame CNNs on the official folds reach an AUROC of about 0.83–0.87. Studies that use ground-truth-mask ROIs with random image-level splits claim AUC 0.99–1.00 or accuracy around 98%.

### Cited Findings

#### AC-1: Ramollari et al. (2026), cross-dataset benchmark on the official BUS-BRA 5-fold partitions
- **APA 7:** Ramollari, E., Vajjhala, N. R., Kumar, R., Ramchandani, K., Mahraj, R., & Hussain, K. (2026). Breast ultrasound classification under cross-dataset shift: A multi-seed benchmark of convolutional networks, a vision transformer, and a self-supervised foundation model. *Algorithms, 19*(11), 1011. https://doi.org/10.3390/a19111011 — [Crossref record](https://api.crossref.org/works/10.3390/a19111011)
- **Type:** journal article (MDPI, open access). **Citations:** 0 (CR).
- **Datasets:** BUS-BRA for development (1,875 images). BUSI as the external test set (645 benign/malignant images after removing normal images and two label-conflicting duplicates).
- **Task:** binary benign/malignant classification, plus external transfer and calibration.
- **Method:** ResNet-50, EfficientNet-B0, ViT-B/16 and self-supervised DINOv2 were fine-tuned under one shared recipe:
  - full frame resized to 224×224 without keeping the aspect ratio, ImageNet normalization;
  - augmentation with horizontal flip, ±10° rotation, small translation and scaling, brightness and contrast;
  - inverse-frequency class weights and no resampling;
  - AdamW for 30 epochs, checkpoint chosen by validation macro-F1, temperature scaling fitted on validation, threshold fixed at 0.5.

  A DINOv2 lesion-crop ablation was run on one seed only. — [Full text, §3.1–3.3](https://www.mdpi.com/1999-4893/19/11/1011)
- **Protocol:**
  - The five **official BUS-BRA folds** each serve once as test. The remaining folds are split 85/15 into train and validation at the case level. Three seeds per fold give 15 runs per model.
  - A second protocol uses repeated case-grouped 70/15/15 hold-out splits.
  - **Patient-level: yes**, via the official folds. The paper groups images by "case" and does not state outright that a case equals a patient.
- **Results** (full text §4.1, Tables 3–4; mean ± SD over 5 folds):
  - ResNet-50: AUROC 0.865 ± 0.025, AUPRC 0.774 ± 0.043, balanced accuracy 0.775 ± 0.024, MCC 0.559 ± 0.044, Brier 0.136 ± 0.012.
  - EfficientNet-B0: AUROC 0.835 ± 0.044.
  - ViT-B/16: AUROC 0.826 ± 0.031.
  - DINOv2 (full frame): AUROC 0.544 ± 0.024. It did not fit its training data.
  - External BUSI AUROC: ResNet-50 0.843 ± 0.015, ViT 0.827 ± 0.011, EfficientNet-B0 0.813 ± 0.010.
  - External BUSI, ResNet-50: sensitivity 0.785, specificity 0.731.
  - DINOv2 crop ablation (seed-42 hold-out, Table 10): BUS-BRA AUROC rose from 0.498 to 0.855 and sensitivity from 0.193 to 0.852.
  - Accuracy, sensitivity, specificity and F1 on the official folds are in Table 4 and Table S5, which did not render in my fetch, so I have not extracted them.
- **Relevance:** This is the closest match to our protocol and the best fair comparison baseline for our end-to-end CNN.
  - Results discussion: compare our mean ± std AUC with it directly.
  - Method: justifies using the official folds and validation-only threshold selection.
- **Main limitation:**
  - Full-frame input only, and 224×224 resizing distorts the aspect ratio.
  - Only one external cohort.
  - The crop ablation uses a single seed and ground-truth crops.
  - The paper was too long to read in full (210k characters), so the authors' own limitations section (§5.7) was only partly read.

#### AC-2: Shawareb & Owda (2026), mask-conditioned EfficientNet-B3 (image plus lesion mask as a 4th channel)
- **APA 7:** Shawareb, N. I. A. A.-L., & Owda, A. Y. (2026). A mask-conditioned deep-learning framework with quantitatively evaluated attention for benign–malignant classification of breast ultrasound images. *Diseases, 14*(12), 447. https://doi.org/10.3390/diseases14120447 — [Crossref record](https://api.crossref.org/works/10.3390/diseases14120447)
- **Type:** journal article (MDPI, open access). **Citations:** 0 (CR).
- **Datasets:** BUS-BRA (1,875 images, 1,064 patients). BUSI as the external set.
- **Task:** benign/malignant classification. Segmentation is used only as an automatic-mask input.
- **Method:** EfficientNet-B3 takes the RGB image and the lesion mask as a 4th channel.
  - Input: ROI crop around the bounding box with a 0.3 margin, resized to 300×300.
  - Imbalance handling: weighted sampler, class weights, focal loss (γ = 2) and label smoothing.
  - Ablations: ROI-only over three seeds, zeroed mask, perturbed masks, and automatic masks from a U-Net with an EfficientNet-B3 encoder.
  - The operating point is selected on validation. — [Full text §3](https://www.mdpi.com/2079-9721/14/12/447)
- **Protocol:** a single **patient-level 70/15/15 split** (seed 42); the authors checked that no patient crosses splits. **Patient-level: yes.** The official folds were not used. The BUS-BRA test set has 285 images (197 benign, 88 malignant).
- **Results:**
  - Main model (Abstract; §4.2, Tables 6–7): accuracy 0.870 (95% CI 0.816–0.917), AUC 0.903 (0.844–0.952), sensitivity 0.739, specificity 0.929.
  - Mask-guided vs ROI-only (Table 4): AUC 0.900 vs 0.903, ΔAUC −0.004 (CI −0.026 to +0.019), p = 0.77.
  - Zeroed mask: AUC 0.847.
  - Automatic mask (Table 10): the U-Net reached Dice 0.912 on BUS-BRA, and classification AUC fell to 0.849 (Δ −0.054). After fine-tuning on a mix of expert and predicted masks, AUC was 0.877.
  - Sensitivity targets of 90% and 95% set on validation were missed on test: 0.773 and 0.875 (Table 8).
  - BI-RADS breakdown of errors (Discussion, descriptive only): 11 of the 12 malignant lesions labelled BI-RADS 2–3 were missed; 0 of 26 BI-RADS 5 lesions were missed.
- **Relevance:** This is the strongest direct evidence for our segmentation → classification pipeline.
  - On BUS-BRA, the mask channel adds nothing over a lesion ROI crop.
  - Errors in an automatic segmentation carry over into classification AUC.
  - The BI-RADS error breakdown is a ready template for our subgroup analysis.
  - Where to cite: Method (ROI input), Results discussion, Related Work.
- **Main limitation:**
  - A single split, so the CIs reflect test sampling only and say nothing about split variance.
  - Headline results use expert masks.
  - The BI-RADS analysis is descriptive, with no statistics.

#### AC-3: Wang (2026), patient-leakage-aware benchmark across four public datasets
- **APA 7:** Wang, L. (2026). Breast ultrasound AI under dataset shift: A patient-leakage-aware benchmark. *Diagnostics, 16*(10), 1537. https://doi.org/10.3390/diagnostics16101537 — [Crossref record](https://api.crossref.org/works/10.3390/diagnostics16101537)
- **Type:** journal article (MDPI). **Citations:** 4 (S2).
- **Datasets:** BUSI, BUS-UCLM, BUS-BRA, BrEaST.
- **Task:** benign/malignant classification. Normal images are excluded from the main endpoint.
- **Method:** EfficientNet-B0 (224 px) and ViT-B/16 (384 px), both ImageNet-pretrained.
  - Inputs: whole image versus a lesion-centred ROI taken from annotation bounding boxes with a 12% margin.
  - Analyses: pairwise cross-dataset tests, temperature scaling, and a margin sensitivity check at 0, 10, 12 and 20%. — [Full text §2.2](https://www.mdpi.com/2075-4418/16/10/1537)
- **Protocol:** patient-level 70/10/20 internal splits with five seeds. Cross-dataset runs split the source 85/15 and test on the whole target dataset. The official folds were not used.
  - **Patient-level: claimed yes, effectively no for BUS-BRA.** The paper reports 1,875 unique patient identifiers for BUS-BRA's 1,875 images and calls this "near image-level" granularity (Fig. 2, Table 2). BUS-BRA actually has 1,064 patients, so its "patient-level" BUS-BRA split probably let the same patient appear in different splits.
- **Results:**
  - All datasets pooled (Abstract): internal → external mean AUROC fell from 0.801 to 0.719, and balanced accuracy from 0.723 to 0.635.
  - ROI vs whole image (Abstract): mean external AUROC rose from 0.666 to 0.805 and balanced accuracy from 0.594 to 0.713.
  - Best external setting (Table 4): trained on BUS-BRA, tested on BUSI: ViT-ROI AUROC 0.905 / balanced accuracy 0.815; CNN-ROI 0.896 / 0.815.
  - Internal results for BUS-BRA alone were not visible in the text I read.
  - Margin analysis (Table 6): no significant difference between margins.
  - Calipers or annotation marks are not discussed.
- **Relevance:**
  - Supports ROI cropping (Preprocessing) and cross-dataset generalization (Discussion).
  - Its patient-ID problem is a cautionary example for our Method section.
- **Main limitation:**
  - The BUS-BRA patient-ID handling described above.
  - Architecture and resolution are confounded.
  - No duplicate screening.
  - Sensitivity, specificity and F1 are not reported in the visible text.

#### AC-4: Nastase et al. (2024), intra-lesion (erosion) vs peri-lesional (dilation) tissue with transfer learning
- **APA 7:** Nastase, I.-N. A., Moldovanu, S., Biswas, K. C., & Moraru, L. (2024). Role of inter- and extra-lesion tissue, transfer learning, and fine-tuning in the robust classification of breast lesions. *Scientific Reports, 14*(1), 22754. https://doi.org/10.1038/s41598-024-74316-5 — [Crossref record](https://api.crossref.org/works/10.1038/s41598-024-74316-5). Crossref splits the first author as family name "Nastase", given names "Iulia-Nela Anghelache". The article byline reads "Iulia-Nela Anghelache Nastase".
- **Type:** journal article. **Citations:** 20 (S2); PMID 39354128, PMCID PMC11448494.
- **Datasets:** BUS-BRA for training and testing. BUSI as the unseen test set.
- **Task:** benign/malignant classification.
- **Method:** The lesion region from the ground-truth masks is either eroded (intra-lesional tissue only) or dilated (lesion plus a peri-lesional rim). Both use a 10-px disk, and images are resized to 160×160. MobileNetV2, VGG16 and EfficientNet-B7 are used with transfer learning and fine-tuning. — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC11448494/)
- **Protocol:** **random 70/30 train/test**; "the images were randomly assigned to training and test sets". There is no validation set and no k-fold. **Patient-level: no (image-level).** The fine-tuning hyper-parameters are reported inconsistently across sections.
- **Results** (full text; values given in the text, figures not tabulated):
  - AUC with dilation on the BUS-BRA test set: VGG16 0.954, EfficientNet-B7 0.994, MobileNetV2 0.8974.
  - On BUSI, VGG16 and EfficientNet-B7 reach an AUC of 1.00 (Abstract).
  - Eroded input on BUSI (Table 3): accuracy 0.9406 (MobileNetV2), 0.9312 (VGG16), 0.9593 (EfficientNet-B7).
  - No mean ± SD; single runs.
- **Relevance:** Supports the idea that peri-lesional context in the ROI carries diagnostic information (ROI cropping stage; Related Work). It is also an example of inflated results from image-level splits and ground-truth-mask ROIs (Discussion).
- **Main limitation:**
  - Image-level random split.
  - ROIs are built from expert masks at test time.
  - No validation set.
  - Single runs.
  - Internal inconsistencies in the reported settings.

#### AC-5: Yang, Wang & Sui (2025), NMTNet multi-task network for joint segmentation and classification
- **APA 7:** Yang, X., Wang, Y., & Sui, L. (2025). NMTNet: A multi-task deep learning network for joint segmentation and classification of breast tumors. *Journal of Imaging Informatics in Medicine, 38*(6), 3548–3567. https://doi.org/10.1007/s10278-025-01440-7 — [Crossref record](https://api.crossref.org/works/10.1007/s10278-025-01440-7)
- **Type:** journal article. **Citations:** 11 (S2); PMID 39971818, PMCID PMC12701106.
- **Datasets:** "BUD", a pooled ultrasound set of 3,593 images:
  - BUSI (647 lesion images)
  - **BUS-BRA (1,875 images: 1,268 benign, 607 malignant)**
  - BUS_UC (811)
  - BUET_BUSD (260)

  The paper also uses a breast MRI set. — [PMC full text, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12701106/)
- **Task:** multi-task segmentation plus benign/malignant classification.
- **Method:** A shared ResNet18 encoder feeds a U-shaped segmentation branch with a lesion-region-enhancement (LRE) module. A multi-scale fusion channel refinement (MFCR) module sits on the encoder. A fine-grained classification branch reuses the segmentation features. The loss weight λ = 0.7 was set by hand.
- **Protocol:** 8:1:1 train/validation/test on the pooled set; five-fold CV is reported separately. **Patient-level: not stated.** The official BUS-BRA folds were not used, and no results are given for BUS-BRA alone.
- **Results** (pooled BUD, single split):
  - Segmentation (Table 2): Dice 90.30%, Jaccard 84.70%.
  - Classification (Table 5): accuracy 87.50%, precision 87.62%, recall 87.01%, F1 87.54%. Specificity and AUC are not reported. No SD.
  - Ablation (Table 9): backbone 84.44%, + MFCR 85.28%, + MFCR + segmentation branch 85.28%, + MFCR + classification branch 85.83%, full NMTNet 87.50%.
- **Relevance:** This is the only peer-reviewed multi-task study found that includes BUS-BRA data. The ablation suggests a small gain from reusing segmentation features (+1.67 pp accuracy). Cite in Related Work for multi-task models.
- **Main limitation:**
  - Pooled datasets with no BUS-BRA-only result.
  - Split level not stated.
  - No SD, AUC or specificity.
  - The headline λ matches the test results in Table 10, so selection on the test set cannot be ruled out.

#### AC-6: Kinalioglu (2026), device-specific conformal reliability (leave-one-device-out on BUS-BRA)
- **APA 7:** Kinalioglu, I. H. (2026). Device-specific conformal reliability under scanner-level acquisition shift in breast ultrasound CAD. *Medical Engineering & Physics, 147*(10), 105009. https://doi.org/10.1088/1873-4030/aeb029 — [Crossref record](https://api.crossref.org/works/10.1088/1873-4030/aeb029). Crossref lists IOP Publishing as the publisher.
- **Type:** journal article. **Citations:** 2 (S2). **Abstract only.**
- **Dataset and task:** BUS-BRA; benign/malignant classification under scanner shift, using conformal prediction.
- **Method:** Three conformal procedures and an abstention baseline were tested on leave-one-device-out partitions of BUS-BRA with EfficientNet-B0, ResNet-50 and ConvNeXt-Tiny. Robustness was checked with a patient-cluster bootstrap and patient-aggregated analyses. — [Abstract via Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1088/1873-4030/aeb029?fields=title,abstract)
- **Protocol:** source splits are patient-disjoint, and so are the target calibration and test partitions. **Patient-level: yes.**
- **Results** (Abstract; EfficientNet-B0 Mondrian conformal prediction at α = 0.05):
  - Malignant set-miss rate: 0.004 on GE Logiq 7, 0.002 on GE Logiq 5, **0.244 on Toshiba** (patient-cluster 95% CI 0.140–0.359).
  - Recalibrating on 10 Toshiba target samples lowered the Toshiba miss rate to 0.057, but abstention rose to 0.603.
  - The abstract does not report AUC or accuracy.
- **Relevance:** The only study found that analyses **per device** within BUS-BRA. The Toshiba images behave differently. Cite in Discussion (device subgroup) and in Method if we stratify by device.
- **Main limitation:** Only the abstract was read. The focus is coverage and reliability, not discrimination metrics.

#### AC-7: Trang et al. (2024), node-based graph convolutional network on SLIC superpixels
- **APA 7:** Trang, K., Ting, F. F., Vuong, B. Q., & Ting, C.-M. (2024). Node-based graph convolutional network with SLIC method for breast cancer ultrasound images classification. *IEEE Access, 12*, 171036–171054. https://doi.org/10.1109/ACCESS.2024.3488188 — [Crossref record](https://api.crossref.org/works/10.1109/ACCESS.2024.3488188)
- **Type:** journal article. **Citations:** 6 (S2). **Abstract only**, because IEEE Xplore returned an empty page.
- **Datasets:** BUSI and BUS-BRA ("BUSBRA").
- **Method:** SLIC superpixels become graph nodes, linked by colour similarity and spatial proximity. A multi-layer GCN classifies the nodes, and a voting rule over nodes gives the image label. — [Abstract via Semantic Scholar](https://www.semanticscholar.org/search?q=Node-Based%20Graph%20Convolutional%20Network%20With%20SLIC%20Method)
- **Protocol:** **unknown**. **Patient-level: not stated.**
- **Results** (Abstract): accuracy **98.40% on BUS-BRA** and 98.73% on BUSI.
- **Relevance:** An example of a very high reported figure on BUS-BRA. Use with caution in Related Work.
- **Main limitation:** The protocol could not be checked. The number is far above patient-level baselines (compare AC-1), which suggests image-level splitting or leakage, but this is unconfirmed.

#### AC-8: Al-Tam et al. (2026), ensemble of ViT and DeiT transformers, including BI-RADS classification on BUS-BRA
- **APA 7:** Al-Tam, R. M., Al-Hejri, A. M., Hashim, F. A., Narangale, S. M., Al-Antari, M. A., & Alzakari, S. A. (2026). An interpretable ensemble transformer framework for breast cancer detection in ultrasound images. *Diagnostics, 16*(4), 622. https://doi.org/10.3390/diagnostics16040622 — [Crossref record](https://api.crossref.org/works/10.3390/diagnostics16040622)
- **Type:** journal article (MDPI). **Citations:** 13 (S2).
- **Datasets:** BUSI for development; BrEaST, **BUS-BRA** and BUSI_WHU.
- **Tasks:** binary and 3-class classification, plus BI-RADS 2–5 classification on BUS-BRA.
- **Method:** DeiT and ViT features are fused by concatenation, with preprocessing, augmentation and Grad-CAM. The model is benchmarked against VGG16, ResNet50, DenseNet201, Swin and BEiT. — [Full text](https://mdpi.com/2075-4418/16/4/622)
- **Protocol:** §4.5 says each dataset was split 80/20 into train and test, yet the abstract calls these results "external validation". **Patient-level: not stated.** The BUSI protocol is also described inconsistently: 80/20 in one place, 5-fold in another.
- **Results** (Abstract; Tables 6–7):
  - BUS-BRA binary: accuracy 86.77%, AUC 85.90%.
  - BUS-BRA BI-RADS 2–5: accuracy 76.68%, AUC 84.59%.
  - Sensitivity, specificity and F1 for BUS-BRA did not appear in the text I read.
- **Relevance:** Transformer baseline for Related Work. Shows that predicting BI-RADS from the image is harder than predicting pathology.
- **Main limitation:**
  - Contradictory protocol descriptions.
  - BUS-BRA class counts are inconsistent: 1,286 + 607 = 1,893, not 1,875.
  - No SD.

#### AC-9: Hebboul et al. (2026), multi-centre generalization and patient-level data leakage
- **APA 7:** Hebboul, A., Maalem, S., Kahil, M. S., & Derdour, M. (2026). Multi-center generalization in breast ultrasound deep learning: Patient-level data leakage and cross-dataset evaluation. In *2026 8th International Conference on Pattern Analysis and Intelligent Systems (PAIS)* (pp. 1–8). IEEE. https://doi.org/10.1109/PAIS69842.2026.11605242 — [Crossref record](https://api.crossref.org/works/10.1109/PAIS69842.2026.11605242)
- **Type:** conference paper. **Citations:** 0. **Abstract only.**
- **Datasets:** nine public breast ultrasound datasets, with BUS-BRA named in the abstract.
- **Method:** nine architectures compared: ViT, DINO, Swin, MaxViT, CoAtNet, ConvNeXt, EfficientNetV2, FastViT and others.
- **Protocol:** image-level and patient-level splitting are compared directly. **Patient-level: both (compared).**
- **Results** (Abstract):
  - "Image-level splitting inflates performance relative to patient-level splitting."
  - Multi-centre training improves cross-dataset robustness by +24.11%, but external results reach only 75–78%.
  - "A single well-designed multi-scanner dataset (BUS-BRA) can rival multi-dataset pooling."
  - BUS-BRA-specific numbers are not in the abstract. — [Abstract via Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/PAIS69842.2026.11605242?fields=title,abstract)
- **Relevance:** Direct support for our patient-level splitting rule (Method).
- **Main limitation:** Only the abstract was read; the leakage gap was not quantified there.

#### AC-10: Pang et al. (2025), B3CD: joint prediction of BI-RADS and pathology
- **APA 7:** Pang, X., Li, Z., Lv, J., Ge, R., Wu, Z., & Gao, F. (2025). BI-RADS boosted breast cancer diagnosis with masked pretraining on imbalanced ultrasound data. In *2025 IEEE International Conference on Multimedia and Expo (ICME)* (pp. 1–6). IEEE. https://doi.org/10.1109/ICME59968.2025.11208978 — [Crossref record](https://api.crossref.org/works/10.1109/ICME59968.2025.11208978)
- **Type:** conference paper. **Citations:** 2 (S2). **Abstract only.**
- **Datasets:** GDPH&SYSUCC, **BUSBRA**, Breast-Lesions-USG.
- **Method:** Two task-specific networks, one for BI-RADS and one for pathology, are fused with dual spatial attention. Backbones are initialized with masked pretraining, and the BI-RADS branch uses a balanced cross-entropy loss. Code: github.com/AiArt-Gao/B3CD. — [Abstract via Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/ICME59968.2025.11208978?fields=title,abstract)
- **Protocol and results:** not in the abstract. The GitHub page states no protocol.
- **Relevance:** Uses BI-RADS as a **training label**, not as an input. This contrasts with our rule 4 (BI-RADS is never an input). Cite in Discussion as an alternative use of BI-RADS.
- **Main limitation:** No numbers or protocol could be verified.

#### Extra verified BUS-BRA use with no numbers in the abstract (cross-device)
- Wang, H., Zhang, S., Kong, W., Shao, W., Zhang, D., & Wan, P. (2026). Learning generalizable representations across heterogeneous acquisition environments for breast ultrasound diagnosis. *Computerized Medical Imaging and Graphics, 134*, 102799. https://doi.org/10.1016/j.compmedimag.2026.102799 — [Crossref record](https://api.crossref.org/works/10.1016/j.compmedimag.2026.102799).
  - The abstract names "the public BUSBRA dataset" and a private dataset.
  - Method: multimodal large language models infer latent "acquisition-style" environments, which are then used to suppress style shortcuts.
  - The abstract claims higher AUC and accuracy than compared methods but gives no figures. ScienceDirect could not be fetched.
  - Status: verified bibliographically; results not extracted. Possible Discussion citation for cross-device effects.

### Inferences
- BUS-BRA classification results are **stratified by protocol**:
  - Patient-level, full image: AUROC about 0.83–0.87 (AC-1).
  - Patient-level, expert-mask ROI: AUC about 0.90 (AC-2).
  - Image-level or unstated, often with ground-truth ROIs: AUC 0.95–1.00 or accuracy around 98% (AC-4, AC-7).

  Our patient-level 5-fold results should be compared with AC-1 and AC-2, not with AC-4 or AC-7.
- Only one study (AC-1) uses the official folds and reports mean ± SD over folds. Following our CLAUDE.md protocol therefore puts us in a small, defensible minority.

### Gaps
- The OpenAlex citing-works list was not enumerated because the API budget was exhausted. Works indexed by OpenAlex but not by Semantic Scholar may be missing; OpenAlex counts 267 citations against S2's 234 records.
- I could not extract official-fold sensitivity, specificity or F1 for AC-1 (Table 4 did not render), BUS-BRA-only internal results for AC-3, or any numbers for AC-6, AC-7, AC-9, AC-10 or the HAE-BUS paper beyond their abstracts.
- No study was found that publishes handcrafted features + SVM/RF results on BUS-BRA with a verified protocol. The candidates in the "Unverified" list below do not confirm BUS-BRA in their abstracts.

#### Unverified: likely relevant, but use of BUS-BRA (or the results) could not be confirmed
| Title | DOI | Reason |
|---|---|---|
| Perales-García, M. A., & Gómez-Flores, W. (2024). Genetic programming for feature construction in breast ultrasound tumor classification. *2024 GMEPE/PAHCE*, pp. 1–6, IEEE | 10.1109/GMEPE/PAHCE62423.2024.10534649 | Handcrafted morphological and texture features with GP feature construction. Accuracy 87% with 4 constructed features, versus 87–88% for feature selection and 82–84% for two deep networks (abstract). The abstract does not name the dataset; it cites BUS-BRA and the last author is BUS-BRA's first author. IEEE full text not accessible. Very relevant to our feature-selection stage if BUS-BRA is confirmed. |
| Gómez-Flores, W. (2026). Constructing GLCM-based texture feature expressions using genetic programming for breast tumor classification. *Applied Soft Computing, 203*, 116027 | 10.1016/j.asoc.2026.116027 | Handcrafted GLCM texture features. No abstract available (S2 null, ScienceDirect 403). |
| Gómez-Flores, W., Motta, P. C., & Pereira, W. C. A. (2026). Assessing image-adjusting configurations for breast tumor classification in ultrasound images using convolutional neural networks. *2026 23rd CCE*, pp. 1–6, IEEE | 10.1109/CCE72160.2026.11735004 | Abstract: RadImageNet-pretrained CNNs; a tumour ROI "consistently outperforms" the full image; ROI-masked input (surrounding pixels set to zero) "generally improve[s]" both benign/malignant and BI-RADS 2–5 classification. No numbers or dataset named in the abstract; authors are BUS-BRA's creators. Highly relevant to ROI cropping if confirmed. |
| Motta, P. C., de Moura Junior, N. N., Silva, B. R. S., & de Albuquerque Pereira, W. C. (2025). A novel curriculum sampling method for hard observations classification in breast cancer ultrasound. *2025 GMEPE/PAHCE*, pp. 1–5, IEEE | 10.1109/GMEPE/PAHCE65777.2025.11002817 | Abstract: accuracy 86.14 ± 3.02, sensitivity 86.46 ± 2.84, specificity 85.99 ± 4.00, F1 80.26 ± 3.67. The dataset is not named (BUS-BRA authors' group). |
| Yang, J., Zheng, S., Zhu, J., & Jiang, C. (2026). Multi-task learning with orthogonal feature disentanglement for breast tumor segmentation and classification in ultrasound images. *Biomedical Signal Processing and Control, 120*, 110234 | 10.1016/j.bspc.2026.110234 | Multi-task study that cites BUS-BRA. No abstract retrievable (ScienceDirect 403, S2 null). |
| Nissar, I., Alam, S., & Masood, S. (2026). SwinEff-AttentionNet: A dual hybrid model for breast image segmentation and classification using multiple ultrasound modality. *Biomedical Signal Processing and Control, 112*, 108795 | 10.1016/j.bspc.2025.108795 | Multi-task study, 34 citations (S2). Abstract not retrievable, so the datasets could not be confirmed. |
| Agrawalla, R., Bhati, A., Pushpalatha, M., & Poornima, S. (2026). Segmentation-guided multi-stream classification of breast ultrasound images using deep learning. *2026 CONIT*, IEEE | 10.1109/CONIT69683.2026.11621537 | Bibliographic details from S2 only (not checked in Crossref). Segmentation-guided classification. Abstract says BUS-BRA was used for external evaluation but gives no BUS-BRA numbers. |
| Johnny, S., Atabonfack, B. L., Alagbe, I., & Gueye, A. (2026). Prompt-free SAM-based multi-task framework for breast ultrasound lesion segmentation and classification. arXiv | 10.48550/arXiv.2601.05498 | Preprint. Headline results are on PRECISE 2025 (Dice 0.887, accuracy 92.3%, 80/20 split). A web-search snippet suggests BUS-BRA is in a pooled training set; not confirmed. |
| Do-Tran, N.-T., Le, N.-H.-L., & Huang, C.-C. UI-Styler (WACV 2026) | 10.1109/WACV61042.2026.00271 | Cross-device style transfer for classification and segmentation. The abstract does not name BUS-BRA. |

---

## Q2. Which methods (handcrafted + ML, CNN/transfer learning, transformers, multi-task) appear on BUS-BRA, and which used the official patient-level folds versus random image-level splits?

### Takeaway
On BUS-BRA, ImageNet-pretrained CNNs and transformers with transfer learning dominate. One multi-task network uses BUS-BRA, but only as part of a pooled dataset. Handcrafted and genetic-programming feature pipelines come almost entirely from the BUS-BRA authors' own group, and their use of BUS-BRA could not be confirmed. Among the verified studies:
- official folds: 1 (AC-1);
- explicit patient-level: AC-2 and AC-6;
- patient-level comparison as the research question: AC-9;
- image-level or unstated: AC-4, AC-5, AC-7, AC-8;
- AC-3 states patient-level but effectively split by image.

### Cited Findings
- **CNN and transfer learning, official folds:** ResNet-50, EfficientNet-B0 and ViT-B/16 on the official 5 folds × 3 seeds. — [Ramollari et al., 2026](https://doi.org/10.3390/a19111011)
- **CNN with a mask channel, patient-level 70/15/15:** EfficientNet-B3. — [Shawareb & Owda, 2026](https://doi.org/10.3390/diseases14120447)
- **CNN with morphological ROI, random 70/30 image split:** MobileNetV2, VGG16, EfficientNet-B7. — [Nastase et al., 2024](https://doi.org/10.1038/s41598-024-74316-5)
- **Transformer ensemble (DeiT + ViT), 80/20 split:** level not stated. — [Al-Tam et al., 2026](https://doi.org/10.3390/diagnostics16040622)
- **Graph network (SLIC + GCN):** protocol unknown. — [Trang et al., 2024](https://doi.org/10.1109/ACCESS.2024.3488188)
- **Multi-task segmentation + classification (NMTNet):** pooled BUS-BRA/BUSI/BUS_UC/BUET 8:1:1, level not stated. — [Yang et al., 2025](https://doi.org/10.1007/s10278-025-01440-7)
- **BUS-BRA patient-ID mishandling:** Wang's benchmark counts 1,875 unique patient identifiers for BUS-BRA ("near image-level"). — [Wang, 2026](https://www.mdpi.com/2075-4418/16/10/1537); this conflicts with the 1,064 patients described in [the BUS-BRA dataset record](https://doi.org/10.1002/mp.16812), as quoted in [Shawareb & Owda, 2026](https://www.mdpi.com/2079-9721/14/12/447).
- **Leakage evidence:** image-level splitting inflates performance compared with patient-level splitting, across nine datasets including BUS-BRA. — [Hebboul et al., 2026](https://doi.org/10.1109/PAIS69842.2026.11605242)
- **Handcrafted and GP features** (dataset unconfirmed): GP-constructed features reach 87% accuracy with 4 features, against 82–84% for two deep networks. — [Perales-García & Gómez-Flores, 2024](https://doi.org/10.1109/GMEPE/PAHCE62423.2024.10534649) (abstract)

### Inferences
- Our hybrid comparison (handcrafted + deep features → feature selection → SVM/RF against end-to-end CNN on official folds) fills a visible gap: no verified BUS-BRA study does this under the official patient-level folds.
- When citing BUS-BRA results we must tag each with its protocol. A table column for "split level" would be persuasive for reviewers and for the instructor's evaluation.
- Our pipeline should group by patient ID from the BUS-BRA metadata. The patient ID cannot be inferred from the image filename index alone, which is the mistake AC-3 appears to make.

### Gaps
- No verified BUS-BRA study uses mRMR, LASSO or ANOVA feature selection with SVM or RF.
- I could not confirm whether the Gómez-Flores group's GP and handcrafted studies use the official folds.

---

## Q3. What is the best reported classification performance on BUS-BRA, and how comparable is it?

### Takeaway
The highest figures are AUC 0.994 with dilated ground-truth ROIs in an image-level split (AC-4) and accuracy 98.40% with an unknown protocol (AC-7). Neither is comparable to a patient-level setup. The most credible ceilings are AUROC 0.865 ± 0.025 for full-frame images on the official folds (AC-1) and AUC 0.903 with expert-mask ROIs on a patient-level split (AC-2).

### Cited Findings
- AUC 0.994 (EfficientNet-B7) and 0.954 (VGG16) on the BUS-BRA test set with dilated ROIs; random image-level 70/30 split, single run. — [Nastase et al., 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11448494/)
- Accuracy 98.40% on BUS-BRA (abstract; protocol unknown). — [Trang et al., 2024](https://doi.org/10.1109/ACCESS.2024.3488188)
- ResNet-50, official folds: AUROC 0.865 ± 0.025, balanced accuracy 0.775 ± 0.024. — [Ramollari et al., 2026, Tables 3–4](https://www.mdpi.com/1999-4893/19/11/1011)
- Expert-mask ROI, patient-level: AUC 0.903 (95% CI 0.844–0.952), accuracy 0.870, sensitivity 0.739, specificity 0.929. — [Shawareb & Owda, 2026](https://www.mdpi.com/2079-9721/14/12/447)
- 80/20 split, level not stated: accuracy 86.77%, AUC 85.90%. — [Al-Tam et al., 2026](https://doi.org/10.3390/diagnostics16040622)

### Inferences
- A realistic target for our patient-level 5-fold pipeline is AUC of roughly 0.85–0.90. Clearly higher results would call for a leakage check.
- Sensitivity is the weak point: 0.739 at the accuracy-oriented threshold in AC-2. Reporting sensitivity and specificity at a validation-chosen threshold matters.

### Gaps
- Official-fold sensitivity, specificity and F1 from AC-1 Table 4 were not extracted.

---

## Q4. Does multi-task learning or lesion-ROI input improve classification on BUS-BRA? (also: cross-device, calipers, BI-RADS subgroups)

### Takeaway
- **ROI input helps clearly** over the full image (AC-3 externally; AC-1's DINOv2 single-seed ablation).
- **Adding the mask on top of an ROI crop does not help** on BUS-BRA (AC-2).
- **Multi-task gains on BUS-BRA are unproven.** The only evidence is a +1.67 pp accuracy ablation on a pooled dataset, without SD (AC-5).
- **Device matters:** the Toshiba subset behaves differently (AC-6).
- **Calipers and annotation marks:** no verified BUS-BRA study addresses them.
- **BI-RADS subgroups:** only a descriptive breakdown exists (AC-2).

### Cited Findings
- ROI vs whole image (pooled external): mean AUROC 0.666 → 0.805, balanced accuracy 0.594 → 0.713. Trained on BUS-BRA, tested on BUSI, ViT-ROI reached AUROC 0.905. — [Wang, 2026](https://doi.org/10.3390/diagnostics16101537)
- DINOv2 full frame vs lesion crop on BUS-BRA (seed 42): AUROC 0.498 → 0.855. The authors call this "mechanistic evidence" only. — [Ramollari et al., 2026, Table 10](https://www.mdpi.com/1999-4893/19/11/1011)
- Mask channel vs ROI-only on BUS-BRA: ΔAUC −0.004 (p = 0.77). With automatic U-Net masks (Dice 0.912), AUC fell from 0.903 to 0.849. — [Shawareb & Owda, 2026](https://www.mdpi.com/2079-9721/14/12/447)
- NMTNet ablation on pooled data including BUS-BRA: + classification branch 85.83% → full model reusing segmentation features 87.50%. Adding the segmentation branch alone gave no gain (85.28% → 85.28%). — [Yang et al., 2025, Table 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC12701106/)
- Peri-lesional dilation improved AUC over raw images (image-level split). — [Nastase et al., 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11448494/)
- Leave-one-device-out on BUS-BRA: malignant miss rate 0.244 on Toshiba versus 0.002–0.004 on the GE devices. — [Kinalioglu, 2026](https://doi.org/10.1088/1873-4030/aeb029)
- BI-RADS breakdown of errors: 11 of 12 malignant BI-RADS 2–3 lesions missed; 0 of 26 BI-RADS 5 missed. — [Shawareb & Owda, 2026](https://www.mdpi.com/2079-9721/14/12/447)
- Predicting BI-RADS 2–5 from the image is harder than benign/malignant: accuracy 76.68% vs 86.77% on BUS-BRA. — [Al-Tam et al., 2026](https://doi.org/10.3390/diagnostics16040622)

### Inferences
- Our ROI cropping step is well supported. With predicted masks, expect an AUC drop of about 0.05 compared with expert masks (AC-2). Reporting both expert-mask and predicted-mask classification would be a strong, honest analysis.
- A per-device subgroup table (with Toshiba called out) and a BI-RADS subgroup table would add new or rarely reported analyses on BUS-BRA.

### Gaps
- **Calipers and annotation marks:** no verified study on BUS-BRA addresses them; this was not mentioned in AC-3, and nothing appeared in the citing-title screen.
- **Multi-task on BUS-BRA alone:** no patient-level study with a single-task control was found.
- **HAE-BUS (CMIG 2026) and UI-Styler cross-device results:** not extracted.

#### Handoff (out of scope: dataset paper baselines and segmentation-only BUS-BRA studies seen in the citation list)
- BUS-BRA dataset paper: 10.1002/mp.16812
- MulFF-Net (IEEE TIM 2025), segmentation with radiomic applications: 10.1109/TIM.2025.3566814
- DAUS-Net, scanner-agnostic segmentation (Ultrasonic Imaging 2025): 10.1177/01617346251388454
- PCA for cross-dataset generalizability in BUS segmentation (2025): 10.48550/arXiv.2505.23587
- SAMUSA: SAM 2 for ultrasound annotation (2025): 10.1007/978-3-032-05141-7_49
- CMT-BUSNet (Diagnostics 2026): 10.3390/diagnostics16081203
- Wavelet-transformer hybrid segmentation (BSPC 2026): 10.1016/j.bspc.2025.109305
- ASFCP-Net (BSPC 2026): 10.1016/j.bspc.2025.109124
- Dual-domain enhanced network (ESWA 2026): 10.1016/j.eswa.2026.132176
- Auxiliary-data governance in BUS segmentation (JIIM 2026): 10.1007/s10278-026-02226-1
- Appearance-aware robustness probes for external BUS segmentation (Med Eng Phys 2026): 10.1088/1873-4030/ae9ff7

These were not checked for BUS-BRA use; the titles come from the S2 citing list only.
