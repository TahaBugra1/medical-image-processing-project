# A1: The BUS-BRA dataset paper and BUS-BRA lesion segmentation studies

Research date: 2026-12-07. Methods: Crossref metadata for every DOI listed here. Citation lists from the Semantic Scholar Graph API (234 citing works) for DOI 10.1002/mp.16812. OpenAlex resolved the work (W4388491525, cited_by_count = 267), but its `cites:` list hit the anonymous daily rate limit, so candidates come from Semantic Scholar only. Full texts were read where they were open access: Frontiers, the MDPI/Europe PMC XML and arXiv HTML. Elsewhere only the abstract was read, and each record says which. Dataset composition was also checked directly against the official BUS-BRA CSV files (Zenodo v1.0) already present on the project machine (`C:/data/BUSBRA/BUSBRA/bus_data.csv`, `5-fold-cv.csv`, `10-fold-cv.csv`).

---

## Q1. What exactly does the BUS-BRA paper report (composition, devices, BI-RADS, folds, baseline methods and results, and where)?

### Takeaway
The BUS-BRA paper (Medical Physics 51(4):3110–3123, online 8 Nov 2023, issue April 2024) is **closed access**. We could verify its composition, protocol and baseline *methods* from the abstract, the authors' GitHub code and the official CSV files. We could **not** read the paper's baseline *numbers* (Dice / AUC tables). Someone on the team with Wiley institutional access must take those numbers from the PDF before we cite any of them.

### AS-1: Dataset paper (record)
- **APA 7:** Gómez-Flores, W., Gregorio-Calas, M. J., & Coelho de Albuquerque Pereira, W. (2024). BUS-BRA: A breast ultrasound dataset for assessing computer-aided diagnosis systems. *Medical Physics, 51*(4), 3110–3123. https://doi.org/10.1002/mp.16812
  - Crossref fields: published-online 2023-11-08, published-print 2024-04, vol 51, issue 4, pages 3110-3123. Authors in Crossref: "Wilfrido Gómez‐Flores; Maria Julia Gregorio‐Calas; Wagner Coelho de Albuquerque Pereira". PMID 37937827. — [Crossref](https://api.crossref.org/works/10.1002/mp.16812)
  - Note: Crossref "issued" is 2023 (the online date). Semantic Scholar also lists the year as 2023. The authors' own GitHub citation and the Zenodo record give "vol. 51, no. 4, pp. 3110-3123, 2024". APA 7 uses the issue year (2024); "2023" also appears in some indexes.
- **Type:** journal (dataset paper). Open access: **no** (Europe PMC: "Subscription required"; Semantic Scholar openAccessPdf: CLOSED). The Wiley full-text page returned HTTP 403 to automated fetch.
- **Citation count (2026-12-07):** Crossref 194, Semantic Scholar 234, OpenAlex 267.
- **Dataset / task:** BUS-BRA; lesion segmentation + benign/malignant classification + BI-RADS classification.
- **Relevance:** mandatory citation (Zenodo licence condition). Cite it in the Introduction / Materials (dataset description), in the Method (official folds) and in the Results discussion (baseline comparison).
- **Main limitation for us:** the numeric baselines could not be verified (paywall).

### Cited Findings
**Composition (from the abstract, primary):**
- 1,875 anonymized images from 1,064 female patients, acquired with **four ultrasound scanners** during systematic studies at the National Institute of Cancer (INCA), Rio de Janeiro, Brazil — [Crossref abstract](https://api.crossref.org/works/10.1002/mp.16812)
- Biopsy-proven tumors: **722 benign and 342 malignant cases**. These are patient-level counts. — [Crossref abstract](https://api.crossref.org/works/10.1002/mp.16812)
- A senior ultrasonographer assigned BI-RADS categories 2–5 and also manually outlined the lesions to create the ground-truth segmentations. This was a single annotator. — [Crossref abstract](https://api.crossref.org/works/10.1002/mp.16812)
- 5-fold and 10-fold cross-validation partitions are provided "to standardize the training and test sets". An "evaluation framework is implemented to assess the performance of deep neural networks for segmenting and classifying breast lesions" — [Crossref abstract](https://api.crossref.org/works/10.1002/mp.16812)
- Format: images and reference masks are stored as PNG and the metadata as CSV. Suggested applications include lesion detection and segmentation, pathology and BI-RADS classification, despeckle filtering, contrast enhancement and feature engineering — [Crossref abstract](https://api.crossref.org/works/10.1002/mp.16812)

**Baseline methods (from the authors' official code repository; not the paper text):**
- Segmentation baseline: **DeepLabV3+ with ResNet18 and ResNet50 backbones**. Classification baselines: **ResNet18 and ResNet50** for (1) benign vs malignant and (2) BI-RADS 2–5. Implementation is MATLAB 2022b, and `RUNME.m` reproduces the experiments "using 5-fold cross-validation" — [GitHub wgomezf/BUS-BRA README](https://github.com/wgomezf/BUS-BRA)
- The code repository cites the paper as vol. 51, no. 4, pp. 3110-3123, 2024 — [GitHub README](https://github.com/wgomezf/BUS-BRA)

**Zenodo record:**
- Title "BUS-BRA: A Breast Ultrasound Dataset for Assessing Computer-aided Diagnosis Systems", version 1.0, CC BY 4.0. The archive is a single 133.9 MB `BUSBRA.zip`. "Any research originating from its usage is required to cite this paper" — [Zenodo 8231412](https://zenodo.org/records/8231412)

**Composition verified from the official CSV files (Zenodo v1.0, `bus_data.csv`, read locally):**
- 1,875 images; 1,064 patients (`Case`). By image: **benign 1,268 / malignant 607**. By patient: benign 722 / malignant 342, which matches the abstract.
- BI-RADS by image: 2 = 562, 3 = 463, 4 = 693, 5 = 157.
- Devices by image: GE Logiq 7 (10–14 MHz) = 902; GE Logiq 5 (10–12 MHz) = 809; Toshiba Aplio 300 (12–14 MHz) = 139; U-Systems (10–14 MHz) = 25.
- Image size: width 240–579 px, height 268–478 px (variable).
- `Side` column: left = 811, right = 811, single = 253. Read as 811 patients with two images and 253 with one image (2×811 + 253 = 1,875).
- Most frequent histologies: fibroadenoma 835, invasive ductal carcinoma 520, cyst 142, fibrocystic changes 106, invasive lobular carcinoma 42.
- CSV columns: ID, Case, Histology, Pathology, BIRADS, Device, Width, Height, Side, BBOX. There is **no pixel-spacing column**.

**Official split protocol, verified from `5-fold-cv.csv` / `10-fold-cv.csv`:**
- **Test folds are patient-level.** No patient appears in more than one test fold, in either the 5-fold or the 10-fold file (0 of 1,064 patients).
- 5-fold test sizes are 376 / 385 / 366 / 365 / 383 images. The benign share per fold is 0.672–0.684, so the folds are stratified by pathology. 10-fold sizes are 181–193.
- Each fold k has a `valid_k` column: NaN = test image (agrees exactly with `kFold == k`), 1 or 0 for the remaining images. About 1,200 images are 1 and about 300 are 0, so we read 0 as the validation subset (~20%). This reading is inferred from the counts.
- **Warning: the official inner train/validation split is NOT patient-level.** In every fold, 201–216 patients have one image marked 1 and the other marked 0. If we use `valid_k` as-is, patients leak between training and validation. This leakage affects early stopping, threshold and model selection, not the test estimate. Our project rule 1 therefore requires us to re-split validation by patient inside each training fold.

### Inferences
- The patient-level test folds (verified) make "official BUS-BRA 5-fold" results comparable across papers on the test side. Papers that use random image-level splits are not directly comparable.
- Our planned DeepLabV3+ arm matches the dataset authors' own segmentation baseline (DeepLabV3+ ResNet18/50, 5-fold). This gives a natural comparison point once the paper's numbers have been taken from the PDF.

### Gaps
- **Baseline numbers from the BUS-BRA paper (segmentation Dice/IoU for DeepLabV3+ R18/R50; classification AUC/accuracy for ResNet18/50; BI-RADS results) and their table locations could not be read:** the paper is paywalled, Wiley returns 403, and there is no OA copy (Europe PMC, Semantic Scholar). Secondary papers quote BUS-BRA numbers, but by our rules those numbers must not be used. **Action:** a team member with university access should download the PDF and record the tables.
- Also not verifiable without the PDF: the paper's own description of the device count per image, its annotation protocol details, and whether it describes the `valid_k` columns.

---

## Q2. Which studies actually run segmentation experiments on BUS-BRA (enumeration)?

### Takeaway
Of the 234 works citing BUS-BRA in Semantic Scholar, **25** have a title or abstract that mentions both BUS-BRA and segmentation. About 90 more are segmentation papers that cite it without naming it in the abstract, or that have no abstract in S2. We selected and verified 9 segmentation studies (AS-2 … AS-10). Only **one** of them (AS-3) states that it used the official BUS-BRA 5-fold partitions.

### Cited Findings
- The Semantic Scholar citations endpoint returned 234 citing papers for DOI:10.1002/mp.16812. Filtering title + abstract for "segment" + "BUS-BRA/BUSBRA" left 25 candidates — [S2 API](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1002/mp.16812/citations?fields=title,year,venue,externalIds,abstract&limit=1000)
- OpenAlex resolves the paper as W4388491525 (cited_by_count 267). The `filter=cites:` query failed because the anonymous daily budget was exhausted, so the candidate list relies on S2 — [OpenAlex](https://api.openalex.org/works/doi:10.1002/mp.16812)
- Selection: peer-reviewed venues first, then studies with a full text we could read, then studies with a stated BUS-BRA protocol. Each one is described under Q3.

### Inferences
- The BUS-BRA segmentation literature is mostly **2024–2026 and low-citation** (0–35 Crossref citations each). AS-2 (DDTransUNet, 35 citations) is the most-cited BUS-BRA-specific segmentation study we found.

### Gaps
- Studies whose abstracts do not mention BUS-BRA (e.g., EH-former, HTBE-Net, FABRF-Net, MulFF-Net, D-DDPM, HMU-Net, SDC-Net and many BSPC papers with no S2 abstract) may also report BUS-BRA results. We did not check their full texts (paywalled Elsevier/IEEE). They are candidates for a follow-up pass.

---

## Q3. Per-study records: architecture, protocol, Dice / IoU / HD95, cross-dataset tests

### Takeaway
Reported BUS-BRA Dice ranges from about **0.82 (plain U-Net, random split) to about 0.91 (nnU-Net v2 / LKCAU-Net)**. Only AS-3 uses the official folds. No study states a patient-level split *and* reports numbers we could verify, apart from AS-3, which uses the official patient-disjoint folds without realizing they are patient-disjoint. HD95 units are inconsistent (mm vs px).

### AS-2: DDTransUNet
- **APA 7:** Zhang, C., Wang, L., Wei, G., Kong, Z., & Qiu, M. (2024). A dual-branch and dual attention transformer and CNN hybrid network for ultrasound image segmentation. *Frontiers in Physiology, 15*, Article 1432987. https://doi.org/10.3389/fphys.2024.1432987 — [Crossref](https://api.crossref.org/works/10.3389/fphys.2024.1432987)
- **Type:** journal, open access. **Citations:** Crossref 35, S2 35. **Datasets:** TN3K (thyroid), BUS-BRA, CAMUS (echo). **Task:** segmentation.
- **Method:** DDTransUNet is a hybrid U-shaped network with two encoder branches: a Swin Transformer branch for global context and a CNN branch for local detail. It adds dual attention (Global Spatial Attention + Global Channel Attention) and a Cross Attention Fusion module that merges the two branches. Training: from scratch, 256×256 input, Adam (lr 1e-4, cosine schedule), batch 8, 200 epochs, BCE + Dice loss, V100 GPU — [Frontiers full text, Sec. 4.3](https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2024.1432987/full)
- **Results on BUS-BRA (Table 2; full text read):** DDTransUNet IoU 80.75%, Dice 88.23%, HD95 8.12 "mm", ACC 98.00%. Baselines in the same table: U-Net 79.33 / 87.00 / 10.10 / 97.94; UNet++ 79.02 / 86.74 / 11.69; ResUNet++ 79.30 / 86.90 / 10.41; UNeXt 77.31 / 85.28 / 11.31; TransUNet (R50-ViT) 79.94 / 87.08 / 9.11; TransUNet (ViT) 67.70 / 78.35 / 20.33; Swin-Unet 63.02 / 73.87 / 20.27; MTUNet 79.74 / 87.53 / 9.30; MISSFormer 75.85 / 84.16 / 11.07 (IoU / Dice / HD95) — [Frontiers full text, Table 2](https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2024.1432987/full)
- **Protocol:** a single split of 1,500 train / 375 test images (80/20). k-fold: no. Official folds: not stated. Patient-level: **not stated**. Single run, no std reported.
- **Relevance:** Related Work + Results discussion (a transformer-hybrid reference point; the U-Net baseline gives Dice 0.870 on a single split).
- **Main limitation:** single non-official split with no std. HD95 is given in "mm", but BUS-BRA provides no pixel spacing (no spacing column in the official CSV), so the unit is doubtful. The paper does not explicitly say every baseline was retrained under the same split.

### AS-3: CMT-BUSNet
- **APA 7:** Kutlu, H., & Çolak, C. (2026). CMT-BUSNet: Adaptive fusion-based triple-branch hybrid architecture for explainable breast ultrasound tumor segmentation. *Diagnostics, 16*(8), 1203. https://doi.org/10.3390/diagnostics16081203 — [Crossref](https://api.crossref.org/works/10.3390/diagnostics16081203)
- **Type:** journal (MDPI), open access (PMC13114669). **Citations:** Crossref 1, S2 2. **Datasets:** BUS-BRA (training, internal CV); BUSI (external, test only). **Task:** segmentation + XAI.
- **Method:** a CNN-anchored hierarchical encoder whose features go to parallel Mamba and Transformer branches. An Adaptive Feature Fusion Module fuses the branches, followed by a dense nested decoder and a boundary-aware composite loss. Input 256×256, AdamW (lr 1e-4), batch 16, at most 100 epochs, early stopping (patience 30), horizontal flip / ±15° rotation / affine augmentation. Nine architectures were trained under the same protocol; nnU-Net v2 was trained with its own self-configuring protocol — [Europe PMC full-text XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13114669/fullTextXML); [MDPI](https://www.mdpi.com/2075-4418/16/8/1203)
- **Results on BUS-BRA, 5-fold (Table 3; full text read).** Values are DSC (mean ± SD) / IoU / HD95 (px) / B-IoU:
  - CMT-BUSNet 0.9037 ± 0.0047 / 0.8348 / 10.07 / 0.6108
  - nnU-Net v2 0.9108 ± 0.0031 / 0.8462 / 13.54 / 0.5571
  - U-Net++ 0.9030 ± 0.0056 / 0.8335 / 9.64 / 0.5474
  - **U-Net 0.9007 ± 0.0060 / 0.8310 / 10.0 / 0.5433**
  - **DeepLabV3+ 0.8990 ± 0.0076 / 0.8267 / 9.49 / 0.5285**
  - Swin-UNet 0.8983 ± 0.0060 / 0.8271 / 10.04
  - SegNet 0.8808 ± 0.0054 / 0.8041 / 12.91
  - TransUNet 0.8778 ± 0.0061 / 0.8013 / 12.92
  - VM-UNet 0.8463 ± 0.0068 / 0.7579 / 16.84
  - Attention U-Net 0.8149 ± 0.0103 / 0.7120 / 36.41
  - Source: [Europe PMC XML, Table 3](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13114669/fullTextXML)
- **Cross-dataset (BUS-BRA → BUSI zero-shot, Sec. 4.8 / 5.3):** CMT-BUSNet DSC 0.6709 ± 0.0227, IoU 0.5733, HD95 37.22. nnU-Net v2 DSC 0.5579, HD95 208.47. U-Net DSC 0.5172; U-Net++ 0.4818; DeepLabV3+ 0.0978; Swin-UNet 0.0813; TransUNet 0.0625; VM-UNet 0.0564 — [MDPI full text](https://www.mdpi.com/2075-4418/16/8/1203)
- **Protocol:** "The standardized 5-fold cross-validation partitions provided by the dataset were used." Patient-level status: the paper says the folds are "image-disjoint; however, the dataset authors do not guarantee patient-level disjointness" — [Europe PMC XML, Sec. 3.1](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13114669/fullTextXML). **Our check contradicts this:** the official 5-fold test folds are patient-disjoint (Q1). So in practice the test side is **patient-level (yes)**. The paper does not describe how its inner validation set was built.
- **Relevance:** **the main comparison anchor for our Results discussion.** It uses the same official 5-fold protocol, reports mean ± SD, and includes both of our planned architectures (U-Net 0.9007, DeepLabV3+ 0.8990) under one shared protocol. Also cite it in the Method (official folds) and the Discussion (domain shift to BUSI).
- **Main limitation:** its dataset-description table (Table 2) contains errors. It lists BUS-BRA as benign 1,125 (60%) / malignant 750 (40%), but the official CSV has 1,268 / 607 images. It also says "multiple expert radiologists" annotated the masks, while the abstract of AS-1 names a single senior ultrasonographer, and gives image size "~500×500", while actual widths are 240–579 px. It does not report SDs for IoU or HD95 (95% CIs instead). The nnU-Net comparison is not protocol-matched. HD95 is in pixels after resizing to 256×256.

### AS-4: Mamba-based breast tumor segmentation (SAM-VMamba etc.)
- **APA 7:** Wei, W., Wu, J., & Shao, G. (2025). Research on breast tumor segmentation based on the Mamba architecture. *Frontiers in Oncology, 15*, Article 1672274. https://doi.org/10.3389/fonc.2025.1672274 — [Crossref](https://api.crossref.org/works/10.3389/fonc.2025.1672274)
- **Type:** journal, open access. **Citations:** Crossref 5, S2 5. **Datasets:** BUSI, BUS-BRA. **Task:** segmentation.
- **Method:** VMamba blocks are inserted into three base models (U-Net, U-Net++, DeepLabV3+) and into SAM, giving VM-UNet, VM-UNet++, Deep-VMamba and SAM-VMamba. SAM-VMamba is initialized from SAM ViT-B weights. Training: AdamW, cosine LR, batch 24, at most 100 epochs, 512×512 resolution stated for the efficiency comparison — [Frontiers full text](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2025.1672274/full)
- **Results on BUS-BRA (Table 4; full text read).** Values are Dice % / IoU %:
  - U-Net 82.10 / 73.52
  - U-Net++ 84.88 / 76.28
  - **DeepLabV3+ 86.43 / 77.98**
  - VM-UNet 85.69 / 77.19
  - SAM-Med2D 88.68 / 80.05
  - VM-UNet++ 86.35 / 78.01
  - Deep-VMamba 87.16 / 79.01
  - SAM-VMamba 90.25 / 82.54
  - No HD95 is reported. Source: [Frontiers full text, Table 4](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2025.1672274/full)
- **Protocol:** split ratio not stated; official folds not stated as used; patient-level **not stated**. Number of runs and std not reported.
- **Relevance:** Related Work and Results discussion. Here DeepLabV3+ (86.4) beats U-Net (82.1), the opposite of AS-3. This is a useful example of how protocol and implementation change the ranking.
- **Main limitation:** the split is not described and there is no variance. The Conclusion swaps the BUSI and BUS-BRA Dice values (it says 90.62 for BUS-BRA, but Table 4 gives 90.25). Use the Table 4 values.

### AS-5: DAUS-Net (cross-scanner domain generalization; BUS-BRA as an unseen test set)
- **APA 7:** Lee, S., Jung, D., Guezzi, N., Nam, S., & Yu, J. (2026). DAUS-Net: Toward ultrasound scanner-agnostic domain generalized robust and accurate segmentation. *Ultrasonic Imaging, 48*(3), 201–214. https://doi.org/10.1177/01617346251388454 (online 2025-12-25) — [Crossref](https://api.crossref.org/works/10.1177/01617346251388454)
- **Type:** journal. **Citations:** Crossref 2, S2 2. **Datasets:** "three public datasets acquired from different scanners", including BUS-BRA as an unseen test set. The other two are not named in the abstract. **Task:** segmentation (domain generalization).
- **Method:** a U-Net whose encoder layers apply Deep Frequency Filtering (DFF) in latent space. Batch normalization is replaced by instance normalization to remove style features — [abstract via S2](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/01617346251388454?fields=abstract)
- **Results (abstract only):** on the unseen BUS-BRA dataset, DAUS-Net Dice 0.76 vs conventional U-Net 0.61.
- **Protocol:** cross-dataset; BUS-BRA is never seen in training, so leakage cannot occur on it. Patient-level: not applicable (entirely external).
- **Relevance:** Introduction and Discussion (device/domain shift; BUS-BRA itself contains four scanners). Also supports a "limitations / future work" line about external validation.
- **Main limitation:** only the abstract was read (SAGE paywall; the GitHub repo shows only code). The source datasets and IoU/HD95 values are unknown.

### AS-6: TRAM-UNet
- **APA 7:** Zhou, J., & Sumi, C. (2025). TRAM-UNet: Transformer and region attention module based U-Net for breast ultrasound image segmentation. In *2025 47th Annual International Conference of the IEEE Engineering in Medicine and Biology Society (EMBC)* (pp. 1–4). IEEE. https://doi.org/10.1109/EMBC58623.2025.11253082 — [Crossref](https://api.crossref.org/works/10.1109/EMBC58623.2025.11253082)
- **Type:** conference. **Citations:** Crossref 3, S2 0. **Datasets:** BUS-BRA, BUSI, BLUI. **Task:** segmentation.
- **Method:** a U-Net with Transformer blocks and a Region Attention Module (RAM) for boundary refinement — abstract.
- **Results (abstract only):** average Dice on BUS-BRA **88.56 ± 0.91%** (BUSI 84.68 ± 1.20%, BLUI 83.96 ± 1.34%). It reports significant gains over U-Net and U-Net + Transformer — [abstract via S2 citations list](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1002/mp.16812/citations?fields=title,year,venue,externalIds,abstract&limit=1000)
- **Protocol:** the "±" implies repeated runs or folds, but the details are not in the abstract. Official folds and patient-level: **not stated** (abstract only).
- **Relevance:** Related Work (a 4-page conference paper); a mean ± std comparator.
- **Main limitation:** abstract only; IoU, HD95 and protocol unknown.

### AS-7: Swin-DeepLabV3
- **APA 7:** Cao Minh, T., Tan, H. M., Cao-van, K., Thong, N. H., Truong, S. D., Truong, T. N. M., Nguyen, D. T., & Huynh, T. A. (2026). Swin-DeepLabV3: Enhanced semantic segmentation through global-local feature fusion using Swin Transformer and atrous spatial pyramid pooling. *IEEE Access, 14*, 129256–129272. https://doi.org/10.1109/ACCESS.2026.3722618 — [Crossref](https://api.crossref.org/works/10.1109/ACCESS.2026.3722618)
- **Type:** journal (open access). **Citations:** Crossref 0, S2 1. **Datasets:** BUSI, BUS-B (Dataset B), BUS-BRA. **Task:** segmentation.
- **Method:** a hierarchical Swin Transformer encoder, an ASPP context module at the bottleneck, and a lightweight decoder with skip connections. This is a DeepLabV3-style design with a transformer backbone — abstract.
- **Results (abstract + authors' GitHub README):** best Dice on BUS-BRA **88.49%** (BUS-B 83.54%, BUSI 77.13%). No IoU or HD95 is given in the abstract or README — [GitHub](https://github.com/CaoMinhh/Swin-DeepLabV3)
- **Protocol:** "5-fold cross-validation protocol" (abstract). Official folds: not stated. Patient-level: not stated. The README's BUS-BRA preprocessing script writes a single `X_train/X_test` split with `--val-split 0.1`, which suggests a custom split rather than the official folds. This is an inference.
- **Relevance:** Related Work / Discussion for the **DeepLabV3+ arm** (ASPP-based model on BUS-BRA).
- **Main limitation:** the IEEE Xplore full text could not be fetched (page rendered empty). Baseline tables are not seen.

### AS-8: LKCAU-Net
- **APA 7:** Jiang, L., Zheng, Y., & Huang, A. (2026). LKCAU-Net: A large kernel coordinated attention U-Net for breast tumors segmentation in ultrasound images. *Ultrasonic Imaging*. Advance online publication. https://doi.org/10.1177/01617346261463796 — [Crossref](https://api.crossref.org/works/10.1177/01617346261463796) (online 2026-07-06; volume/issue/pages unknown)
- **Type:** journal. **Citations:** Crossref 1, S2 1. **Datasets:** BUSI, Dataset B, BUS-BRA, QAMEBI. **Task:** segmentation.
- **Method:** a deep U-Net with Large Kernel Coordinate Attention (LKCA) and an ASPP module for global-local multi-scale fusion — abstract.
- **Results (abstract only):** on BUS-BRA, Dice **0.9085**, Jaccard 0.8402, precision 0.9206, recall 0.9057, specificity 0.9964 (BUSI Dice 0.7973; Dataset B 0.8215; QAMEBI 0.8815).
- **Protocol:** not stated in the abstract (split, folds and patient-level all unknown). No std.
- **Relevance:** Related Work / Results discussion (the highest single-number Dice we found for a non-nnU-Net model, but with an unknown protocol).
- **Main limitation:** abstract only. The QAMEBI result (Jaccard 0.8770 alongside Dice 0.8815) is internally implausible: for a single mask, Jaccard = Dice/(2−Dice) ≈ 0.788. That suggests averaging or reporting inconsistencies, so treat its numbers cautiously.

### AS-9: Boundary-Interior Ratio (U-Net vs Vision Mamba vs VM-UNet)
- **APA 7:** Al-Hejri, A. M., Ghaban, W., Alshamrani, S. S., AlGhamdi, A. S., & Senan, E. M. (2026). Boundary-interior ratio: A spatially decomposed evaluation framework for CNN and mamba-based breast ultrasound segmentation. *Scientific Reports, 16*, Article 33867. https://doi.org/10.1038/s41598-026-68828-5 — [Crossref](https://api.crossref.org/works/10.1038/s41598-026-68828-5)
- **Type:** journal. **Citations:** Crossref 1, S2 1. **Datasets:** training pool of BUSI + BUS-BRA + BUS-UC (3,333 images); external tests on BrEaST, BLUI, BUS-UCLM (n = 748). **Task:** segmentation + evaluation metric.
- **Method:** compares U-Net (ResNet-34 encoder), Vision Mamba and VM-UNet. It introduces the Boundary-Interior Ratio (BIR) and a Grad-CAM-based BIAR, plus a four-variant ablation study — abstract.
- **Results (abstract only, pooled data, not BUS-BRA-specific):** U-Net internal Dice 0.874, external mean Dice 0.771. BIR: U-Net 0.683, VM-UNet 0.707, Vision Mamba 0.722. In the ablation, removing VSS blocks raised Dice from 0.777 to 0.832 and lowered HD95 from 18.75 to 12.61 px.
- **Protocol:** pooled multi-dataset training with external test sites. The internal split and patient-level status are not stated in the abstract.
- **Relevance:** Discussion (boundary vs interior evaluation; CNN U-Net still strong). It supports reporting HD95 alongside Dice.
- **Main limitation:** abstract only (nature.com redirected to a login). No BUS-BRA-specific numbers.

### AS-10: PCA for cross-dataset generalizability (preprint)
- **APA 7:** Schmidt, C., & Overhoff, H. M. (2025). *PCA for enhanced cross-dataset generalizability in breast ultrasound tumor segmentation* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2505.23587 — [arXiv](https://arxiv.org/abs/2505.23587)
- **Type:** **preprint** (arXiv v1, 29 May 2025). Semantic Scholar lists the venue as "Computer Science Research Notes", but the arXiv page gives no journal reference, so publication is unverified. **Citations:** S2 1. **Datasets:** Ardakani, BrEaST, BUS_UC, BUSI, BUSBRA, BUSI_WHU (3,983 images in total). **Task:** segmentation (cross-dataset).
- **Method:** each dataset is reconstructed with PCA (~90% variance retained) and U-Net models are trained on the 6 original and 6 PCA datasets. Each model is tested on the other five datasets — [arXiv HTML](https://arxiv.org/html/2505.23587)
- **Results involving BUS-BRA (Table 2, recall only; full text read via HTML):**
  - Internal BUS-BRA recall: 0.85 (original) vs 0.80 (PCA).
  - BUS-BRA → others, recall (original → PCA): Ardakani 0.77→0.76, BrEaST 0.70→0.72, BUS_UC 0.88→0.90, BUSI 0.67→0.68, BUSI_WHU 0.77→0.81.
  - Others → BUS-BRA, recall: Ardakani 0.63→0.65, BrEaST 0.48→0.66, BUS_UC 0.61→0.68, BUSI 0.54→0.64, BUSI_WHU 0.71→0.74.
  - Per-dataset Dice is not reported; only aggregate Dice (0.50 ± 0.06 → 0.58 ± 0.06 on the hardest pairs; abstract).
- **Protocol:** random 70/10/20 split (random_state 42); patient-level **not stated**. Their Table 1 lists BUSBRA as 722 benign + 342 malignant = 1,064, which equals the patient count, not the 1,875 images. They may have used one image per patient, but this is unclear.
- **Relevance:** Discussion (cross-dataset drop: models trained elsewhere reach only 0.48–0.71 recall on BUS-BRA).
- **Main limitation:** preprint; no per-dataset Dice; the column grouping was read from a flattened HTML table (check against the PDF before quoting).

### Cited Findings (cross-study summary)
- Official BUS-BRA 5-fold with mean ± SD, the most comparable to our protocol: U-Net 0.9007 ± 0.0060, DeepLabV3+ 0.8990 ± 0.0076, nnU-Net v2 0.9108 ± 0.0031 Dice — [AS-3 Table 3](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13114669/fullTextXML)
- With a single or undescribed split, U-Net on BUS-BRA ranges from 0.821 Dice ([AS-4 Table 4](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2025.1672274/full)) to 0.870 ([AS-2 Table 2](https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2024.1432987/full)). Under official 5-fold it reaches 0.901 ([AS-3](https://www.mdpi.com/2075-4418/16/8/1203)).

### Inferences
- The U-Net vs DeepLabV3+ ranking on BUS-BRA is **not stable across papers**. In AS-3 (identical protocol) U-Net is slightly ahead (0.9007 vs 0.8990, within one SD). In AS-4, DeepLabV3+ leads by 4.3 points. Our own controlled comparison on official patient-level folds is therefore a genuine contribution.
- A realistic target for a well-tuned U-Net or DeepLabV3+ on official BUS-BRA folds at 256×256 is **Dice ≈ 0.89–0.90**. Results far below this suggest a pipeline problem; results far above it (>0.92) would suggest leakage.
- HD95 should be reported in **pixels (at a stated resolution)**, because BUS-BRA has no pixel-spacing metadata.

### Gaps
- Full texts were not available for AS-5, AS-6, AS-7, AS-8 and AS-9, so their protocol details are abstract-level.
- No study we found explicitly re-splits the official folds' validation subset by patient, or comments on the `valid_k` leakage.

---

## Q4. What is the best reported BUS-BRA segmentation performance, and under which protocol?

### Takeaway
- **Best result under a verified, comparable protocol:** nnU-Net v2, Dice **0.9108 ± 0.0031** (IoU 0.8462, HD95 13.54 px) on the official 5-fold partitions. Among protocol-matched models, the best is CMT-BUSNet with 0.9037 ± 0.0047 (AS-3, Table 3).
- **Highest single number with an unknown protocol:** LKCAU-Net, Dice 0.9085 (AS-8, abstract only), and SAM-VMamba, Dice 0.9025 (AS-4, Table 4, split not described).

### Cited Findings
- nnU-Net v2: DSC 0.9108 ± 0.0031, IoU 0.8462, HD95 13.54, official BUS-BRA 5-fold. Self-configuring protocol: 1000 epochs, SGD, 384×320 input — [AS-3 Table 3 & Sec. 4.8](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13114669/fullTextXML)
- LKCAU-Net: Dice 0.9085, Jaccard 0.8402 on BUS-BRA, protocol not in abstract — [Crossref](https://api.crossref.org/works/10.1177/01617346261463796) / [S2 abstract](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1002/mp.16812/citations?fields=title,year,venue,externalIds,abstract&limit=1000)
- SAM-VMamba: Dice 90.25%, IoU 82.54% — [AS-4 Table 4](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2025.1672274/full)
- Best boundary metric under official folds: DeepLabV3+ HD95 9.49 px (AS-3 Table 3).

### Inferences
- The best-performing models are at about Dice 0.90–0.91. The gap between a plain U-Net (0.9007) and the best model is only about 1 Dice point under the same protocol. Our article should present its contribution as rigorous protocol plus the full pipeline (preprocessing → seg → features → classification), not as state-of-the-art segmentation.

### Gaps
- The BUS-BRA paper's own DeepLabV3+ R18/R50 baseline numbers are missing (paywall, see Q1). They would be the natural "official" reference point.

---

## Unverified (excluded from the main list)

- **ESAM2-BLS** — Guo, L., Zhang, H., & Ma, C. (2025). *Computerized Medical Imaging and Graphics, 126*, 102654. https://doi.org/10.1016/j.compmedimag.2025.102654 (Crossref verified). The abstract reports mean Dice 0.9077 and 0.8633 "in five-fold cross-validation across two datasets with over 1600 patients" but **does not name the datasets** ([Europe PMC abstract](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:41130123%20AND%20SRC:MED&format=json&resultType=core)). It cites BUS-BRA, but which value belongs to BUS-BRA could not be verified. Full text is paywalled.
- **Cross-Dataset Evaluation of the Lightweight YOLO Family for BUS Lesion Segmentation** — Diptho, R. A., Ghosh, P., Chowdhury, S. H., & Basak, S. (2026). *NDT, 4*(3), 28. https://doi.org/10.3390/ndt4030028. Crossref gives the container as "NDT"; Semantic Scholar calls it "Networked Digital Technologies". The venue's identity and scope could not be confirmed. The abstract describes training on a **patient-grouped BUS-BRA protocol** and an external test on BUS-UCLM (matched Dice 0.861–0.875). Internal BUS-BRA numbers are not in the abstract, and the full text was not read.
- **Appearance-aware robustness probes for strict external BUS segmentation** — Medical Engineering and Physics (2026), https://doi.org/10.1088/1873-4030/ae9ff7 (S2 metadata only, not Crossref-checked). BUS-BRA is used in training pools (including leave-BUS-BRA-out). It reports external IoU only, with no BUS-BRA test numbers.
- **UltraSam** (IJCARS 2025, https://doi.org/10.1007/s11548-025-03517-8) and other foundation-model works (UltraSAM3, TinyUSFM, etc.) include BUS-BRA in large pretraining corpora (US-43d). We did not verify whether they report BUS-BRA-specific test results.
- **Not checked (BUS-BRA usage unknown; abstracts absent from S2):** EH-former (Information Fusion 2024, 10.1016/j.inffus.2024.102430), HTBE-Net (Displays 2024, 10.1016/j.displa.2024.102753), FABRF-Net (Information Fusion 2025, 10.1016/j.inffus.2025.103299), MulFF-Net (IEEE TIM 2025, 10.1109/TIM.2025.3566814), D-DDPM (IEEE Access 2025, 10.1109/ACCESS.2025.3548128). All cite BUS-BRA (S2), but we could not confirm that they run BUS-BRA experiments.
- **Secondary-reported BUS-BRA paper baselines:** some secondary sources (e.g., a Portuguese SBCAS review surfaced by web search) summarize BUS-BRA results. Per our rules, these were not used for numbers.

## Handoff (classification-only / multi-task BUS-BRA studies, for the classification researcher)

Titles and DOIs come from Semantic Scholar metadata only. They were not individually verified.
- Externally Validated Breast Ultrasound Segmentation via Multi-task Learning with BI-RADS-Consistent Morphological Priors (2025, preprint) — arXiv:2511.15968
- Segmentation-Guided Multi-Stream Classification of Breast Ultrasound Images Using Deep Learning (2026, CONIT) — 10.1109/CONIT69683.2026.11621537
- Prompt-Free SAM-Based Multi-Task Framework for Breast Ultrasound Lesion Segmentation and Classification (2026, arXiv) — 10.48550/arXiv.2601.05498
- NMTNet: A Multi-task Deep Learning Network for Joint Segmentation and Classification of Breast Tumors (2025, J Imaging Inform Med) — 10.1007/s10278-025-01440-7 (BUS-BRA use unconfirmed)
- Multi-task learning with orthogonal feature disentanglement for breast tumor segmentation and classification in ultrasound (2026, BSPC) — 10.1016/j.bspc.2026.110234 (BUS-BRA use unconfirmed)
- Breast Ultrasound AI Under Dataset Shift: A Patient-Leakage-Aware Benchmark (2026, Diagnostics) — 10.3390/diagnostics16101537
- Multi-Center Generalization in Breast Ultrasound Deep Learning: Patient-Level Data Leakage and Cross-Dataset Evaluation (2026, PAIS) — 10.1109/PAIS69842.2026.11605242
- A Mask-Conditioned Deep-Learning Framework with Quantitatively Evaluated Attention for Benign–Malignant Classification of Breast Ultrasound Images (2026, Diseases) — 10.3390/diseases14120447
- Breast Ultrasound Classification Under Cross-Dataset Shift: A Multi-Seed Benchmark… (2026, Algorithms) — 10.3390/a19111011
- Device-specific conformal reliability under scanner-level acquisition shift in breast ultrasound CAD (2026, Med Eng Phys) — 10.1088/1873-4030/aeb029
- Role of inter- and extra-lesion tissue, transfer learning, and fine-tuning in the robust classification of breast lesions (2024, Scientific Reports) — 10.1038/s41598-024-74316-5
- Node-Based Graph Convolutional Network With SLIC Method for Breast Cancer Ultrasound Images Classification (2024, IEEE Access) — 10.1109/ACCESS.2024.3488188
- BI-RADS Boosted Breast Cancer Diagnosis With Masked Pretraining On Imbalanced Ultrasound Data (2025, ICME) — 10.1109/ICME59968.2025.11208978
- Learning generalizable representations across Heterogeneous Acquisition Environments for Breast Ultrasound Diagnosis (2026, CMIG) — 10.1016/j.compmedimag.2026.102799
- Speckle aware attention and multi scale pooling for robust breast ultrasound lesion classification across multiple benchmarks (2026, Discover AI) — 10.1007/s44163-026-02073-7
- An Interpretable Ensemble Transformer Framework for Breast Cancer Detection in Ultrasound Images (2026, Diagnostics) — 10.3390/diagnostics16040622
- Interpretable Deep Transfer Learning for Breast Ultrasound Cancer Detection: A Multi-Dataset Study (2025, arXiv) — 10.48550/arXiv.2509.05004
