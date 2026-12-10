# B/F/G/M: Public breast US datasets, recent reviews, clinical background, leakage/shortcut methodology

Compiled 2026-12-07. How each source was checked:
- **Bibliographic fields:** every DOI was resolved against Crossref (`api.crossref.org/works/<DOI>`). Title, authors, venue, volume, issue and pages below are copied from that record. For ACRIN 6666 and J-START, Crossref gives an incomplete author list, so the authors come from the PubMed/Europe PMC record.
- **Content:** where an open-access copy existed, I read the full text through Europe PMC (`fullTextXML`). Otherwise I read only the abstract (Europe PMC, PubMed or Semantic Scholar), and each record says which.
- **Citation counts:** C = Crossref `is-referenced-by-count`, S2 = Semantic Scholar, E = Europe PMC, all as of 2026-12-07. The counts are approximate and differ between databases.
- **Scope:** BUS-BRA papers are left out on purpose; another researcher covers them in A1/A2.

---

## Q1. What known issues do BUSI and UDIAT Dataset B (and other public breast US datasets) have that BUS-BRA addresses?

### Takeaway
BUSI, the most cited breast US dataset, has documented problems in peer-reviewed sources:
- About 19% of its images are duplicates, and 8 lesions appear in both the benign and malignant folders.
- More than 8% of images show the axilla rather than the breast.
- Burned-in calipers, text, Doppler boxes and needles are common.
- There are no patient IDs, although 780 images come from 600 patients.
- Its labels are not stated to be biopsy-proven.

UDIAT Dataset B is small (163 images, one device). Peer-reviewed sources document duplicates and calipers in Dataset B as well. BUS-BRA's biopsy-proven labels, patient IDs, official patient-level folds and multiple devices answer these problems directly. However, BUS-BRA images also contain burned-in calipers and text, so the shortcut risk remains (see Q4).

### Source records

**B-1: BUSI**
- **APA:** Al-Dhabyani, W., Gomaa, M., Khaled, H., & Fahmy, A. (2020). Dataset of breast ultrasound images. *Data in Brief, 28*, Article 104863. https://doi.org/10.1016/j.dib.2019.104863
- **Type:** journal (data article).
- **Dataset / task:** BUSI; classification, detection and segmentation.
- **Content (full text read via Europe PMC, PMC6906728):**
  - Images were collected in 2018 at Baheya Hospital, Cairo, on LOGIQ E9 and LOGIQ E9 Agile systems, from 600 women aged 25–75.
  - The original 1,100 DICOM images were reduced to 780 PNGs (average size about 500×500), which were cropped with a photo-cropping tool.
  - Masks were drawn freehand in MATLAB.
  - Labels: "Special radiologists at Baheya hospital reviewed and checked all images" (§2.2). **Biopsy or histopathology confirmation is not mentioned anywhere.**
  - No patient identifiers are released; files are named by class and number (§2.3).
- **Key figures:**
  - "The number of patients is 600 female patients. The dataset consists of 780 images" (§1 Data).
  - Table 1 reads Benign **487**, Malignant 210, Normal 133, Total 780. This is internally inconsistent, because 487+210+133 = 830. The letter (B-2) counts 437 benign images, and 437+210+133 = 780.
- **Protocol / patient-level split:** not applicable (data article, no experiments).
- **Relevance:** Related Work (dataset comparison table); Introduction (lack of patient IDs and biopsy labels in earlier datasets).
- **Limitation:**
  - No patient IDs.
  - Label source not stated.
  - Image counts in Table 1 are inconsistent.
- **Citations:** C 2440; E 544.

**B-2: Letter documenting BUSI defects**
- **APA:** Pawłowska, A., Karwat, P., & Żołek, N. (2023). Letter to the Editor. Re: "[Dataset of breast ultrasound images by W. Al-Dhabyani, M. Gomaa, H. Khaled & A. Fahmy, Data in Brief, 2020, 28, 104863]". *Data in Brief, 48*, Article 109247. https://doi.org/10.1016/j.dib.2023.109247
- **Type:** journal letter to the editor (Data in Brief).
- **Dataset / task:** BUSI; data-quality audit.
- **Content (full text read via Europe PMC, PMC10293973):**
  - The authors compared all image pairs with an affine-matching function in Mathematica, then checked every image visually.
  - They list every duplicate, axilla image, needle image and annotated image in their Appendix B and in a supplementary CSV.
- **Key figures (from §2 Details, Tables 2–3):**
  - **Duplicates:** "155 images … are copies of other images in the dataset accounting for 19% of the total collection." In total, 235 duplicated items are listed in Table B1.
  - **Conflicting masks:** duplicate images often have markedly different masks (Fig. 1).
  - **Label conflicts:** 8 lesions appear in **both the benign and malignant** sets (Table B2), and 2 images are duplicated between benign and normal.
  - **Questionable labels:** "at least 19 images (more than 2%)" have a questionable class.
  - **Axilla images:** 70 images (more than 8%) show the axilla, not the breast (benign 28, malignant 15, normal 27).
  - **Needles:** at least 7 images show a biopsy needle.
  - **Burned-in annotations (Table 2):** text 126, overlay text on the tumour 16, measurement (caliper) 127, Doppler 11, pictogram 15. The letter notes these "often overlap the region of the lesion introducing significant disruptions … especially in machine learning when measurements point tumor directly."
  - **Usable images:** cleaning leaves at most 529 images, or 399 without in-image annotations.
- **Leakage statement (§3 Suggestions):** with a random split, "the same image in the testing and training subsets would bias the outcomes. This could potentially inflate the model performance … due to information leakage."
- **Protocol:** not applicable.
- **Relevance:**
  - Introduction / Related Work: why BUS-BRA was chosen over BUSI.
  - Method: justifies the patient-level split and our caliper/text handling.
  - Results discussion: comparing our results with BUSI-based results.
- **Limitation:** this is a letter, not a full article. It does not measure how much the defects inflate published results.
- **Citations:** C 26; E 6.

**B-3: UDIAT Dataset B**
- **APA:** Yap, M. H., Pons, G., Martí, J., Ganau, S., Sentís, M., Zwiggelaar, R., Davison, A. K., & Martí, R. (2018). Automated breast ultrasound lesions detection using convolutional neural networks. *IEEE Journal of Biomedical and Health Informatics, 22*(4), 1218–1226. https://doi.org/10.1109/JBHI.2017.2731873
- **Type:** journal.
- **Dataset / task:** private Dataset A and public Dataset B; lesion detection.
- **Content (abstract only; IEEE full text not accessible):**
  - The paper compares Patch-based LeNet, U-Net and transfer-learned FCN-AlexNet against four conventional detectors: Radial Gradient Index, Multifractal Filtering, Rule-based Region Ranking and Deformable Part Models.
  - Dataset B "will be made available for research purposes."
- **Key figures (Abstract):**
  - "Dataset A comprises 306 (60 malignant and 246 benign) images and Dataset B comprises 163 (53 malignant and 110 benign) images." The two datasets were acquired "from two different ultrasound systems."
  - Results are reported as TPF, FPs per image and F-measure. I did not record the numbers because I read only the abstract.
- **Label source:** not readable from the primary abstract. The BrEaST paper (B-4, Table 1) lists the 163-case "Breast Ultrasound Lesions Dataset" as histopathologically confirmed ("yes"), with diagnoses 65 cysts, 39 fibroadenomas, 40 IDC, 4 DCIS, 2 ILC, 2 papillomas, 3 lymph nodes, 1 lymphoma and 7 unknown, from 1 device. This is a secondary peer-reviewed source.
- **Device:** secondary arXiv papers name the device as Siemens ACUSON Sequoia C512 with a 17L5 HD probe at UDIAT, Sabadell. **I could not verify this in the primary paper.** Mark it as unverified, or cite a page you have read yourself.
- **Patient IDs / number of patients:** not stated in the abstract (**unknown**).
- **Protocol / patient-level split:** not stated (abstract only).
- **Relevance:** Related Work (dataset table); Introduction (earlier public datasets are small and single-device).
- **Limitation:**
  - Small and single-device.
  - Released for detection.
  - Number of patients unknown.
- **Citations:** C 1019; S2 997.

**B-4: BrEaST**
- **APA:** Pawłowska, A., Ćwierz-Pieńkowska, A., Domalik, A., Jaguś, D., Kasprzak, P., Matkowski, R., Fura, Ł., Nowicki, A., & Żołek, N. (2024). Curated benchmark dataset for ultrasound based breast lesion analysis. *Scientific Data, 11*(1), Article 148. https://doi.org/10.1038/s41597-024-02984-z
- **Type:** journal (data descriptor).
- **Dataset / task:** BrEaST; detection, segmentation and classification.
- **Content (full text read via Europe PMC, PMC10830496):**
  - Images were collected from 256 patients in Poland in 2019–2022 by five radiologists.
  - Four device families: Hitachi (L441), Esaote 6150 (LA523), Samsung RS85 (L3–12A), and Philips Affiniti 70 G / EPIQ 5 G.
  - Lesions are annotated freehand, with BI-RADS category and BI-RADS features. A core needle biopsy was done when malignancy was suspected.
  - The textual patient ID was permanently removed from the images.
- **Key figures:**
  - "The dataset consists of 256 breast scans collected from 256 patients" (Abstract).
  - "154 benign tumors, 98 malignancies and 4 normal breasts" (Background).
  - "all cases confirmed by follow-up care or core needle biopsy result" (Abstract).
- **Assessment of earlier datasets (Background, Table 1):**
  - It calls BUSI's 780 images flawed: "more than 40% have significant defects: duplicated images, sometimes classified differently, axilla images instead of breast images, presence of measurement markers or Color Doppler region of interest."
  - Its Table 1 "Remarks" list issues for every earlier dataset:
    - OASBUD: a duplicated image (30NH = 31NH).
    - The 163-image UDIAT set: a duplicated image (Case-177 = Case-210), a missing tumour annotation and measurement markers (Case-1), a missing B-mode image (Case-170), and a visible biopsy needle (Case-227).
    - BUSI: duplicates, axilla images, annotations in images, measurement markers and Colour Doppler boxes.
  - Table 1 also states that histopathological confirmation is "not stated" for BUSI and "yes" for the 163-case UDIAT set.
  - Background adds that inter-observer agreement in BI-RADS assessment "ha[s] been reported as poor … or at most moderate."
- **Protocol / patient-level split:** not applicable (data descriptor).
- **Relevance:**
  - Related Work (dataset table).
  - Introduction (the defects of earlier datasets motivate curated sets such as BUS-BRA).
  - Results discussion (possible external-validation dataset, 256 patients, multiple devices).
- **Limitation:**
  - Small (256 images).
  - Has only 4 normal cases.
  - Its authors also wrote B-2, so the critique comes from the same group (potential bias).
- **Citations:** C 138; E 41.

**B-5: OASBUD**
- **APA:** Piotrzkowska-Wróblewska, H., Dobruch-Sobczak, K., Byra, M., & Nowicki, A. (2017). Open access database of raw ultrasonic signals acquired from malignant and benign breast lesions. *Medical Physics, 44*(11), 6105–6109. https://doi.org/10.1002/mp.12538
- **Type:** journal.
- **Dataset / task:** OASBUD; raw radio-frequency (RF) data for quantitative US and CAD.
- **Content (abstract only):**
  - RF echoes were recorded at the Institute of Oncology, Warsaw, between 11/2013 and 10/2015 on an Ultrasonix SonixTouch Research scanner with an L14-5/38 probe.
  - There are two orthogonal scans per lesion, plus a region of interest (ROI), BI-RADS category and class.
- **Key figures (Abstract):**
  - "52 malignant and 48 benign breast lesions recorded in a group of 78 women."
  - "All malignant lesions were histologically assessed by core needle biopsy. In the case of benign lesions, part of them was histologically assessed and another part was observed over a 2-year period."
- **Masks:** an ROI is provided, not a pixel-accurate expert mask (according to the abstract).
- **Protocol:** not applicable.
- **Relevance:** Related Work (dataset table, as an RF-domain dataset).
- **Limitation:**
  - Raw RF data, not B-mode images.
  - Very small.
  - Single device.
- **Citations:** C 116; E 44.

**B-6: BUSIS**
- **APA:** Zhang, Y., Xian, M., Cheng, H.-D., Shareef, B., Ding, J., Xu, F., Huang, K., Zhang, B., Ning, C., & Wang, Y. (2022). BUSIS: A benchmark for breast ultrasound image segmentation. *Healthcare, 10*(4), 729. https://doi.org/10.3390/healthcare10040729
- **Type:** journal (MDPI). The PMC XML labels the article type "Review", but it is a benchmark study.
- **Dataset / task:** BUSIS; segmentation benchmark.
- **Content (full text read via Europe PMC, PMC9025635):**
  - 562 B-mode images from women aged 26–78, collected at 3 Chinese hospitals on 5 device types: GE VIVID 7 and LOGIQ E9, Hitachi EUB-6500, Philips iU22, and Siemens ACUSON S2000 (§3.2).
  - Ground truth: three radiologists delineate each tumour, the result is combined by majority voting, and a fourth senior radiologist adjusts it (§3.2).
  - The paper compares 16 segmentation methods with 7 metrics.
- **Key figures (Abstract):** "most deep learning-based approaches achieved high dice similarity coefficient values (DSC ≥ 0.90)". Motivation: earlier methods were "assessed using relatively small private datasets with different quantitative metrics."
- **Label source / patients:** benign/malignant labels and biopsy confirmation are **not stated**. The number of patients is **not stated**.
- **Protocol / patient-level split:** the exact train/test protocol was not checked (**not stated** in what I read).
- **Relevance:** Related Work (segmentation benchmarks; inconsistent evaluation practice).
- **Limitation:**
  - Segmentation only.
  - Label source and patient count unknown.
- **Citations:** C 72; E 40.

**B-7 (optional, supporting): public ultrasound dataset catalogue**
- **APA:** Alsharid, M., Guo, X., Men, Q., Saha, P., Mishra, D., Ahuja, R., Ouyang, C., & Noble, J. A. (2025). On the public dissemination and open sourcing of ultrasound resources, datasets and deep learning models. *npj Digital Medicine, 8*(1), Article 777. https://doi.org/10.1038/s41746-025-02162-4
- **Type:** journal.
- **Content (abstract only):** catalogues and scores public ultrasound datasets (SonoDQS) and models (SonoMQS).
- **Key figures (Abstract):** "We identified 72 public ultrasound datasets"; "56 open-source models"; "A plurality of the datasets are of similar quality, corresponding to bronze (fifth tier)."
- **Relevance:** Introduction (scarcity and uneven quality of public US data).
- **Limitation:**
  - Not breast-specific.
  - Breast-specific scores not checked (abstract only).
- **Citations:** C 5.

### Cited Findings
- BUSI has 780 images from 600 women, collected on LOGIQ E9 systems, with labels checked by radiologists. Biopsy confirmation is not mentioned, and no patient IDs are released. — [Al-Dhabyani et al., 2020](https://doi.org/10.1016/j.dib.2019.104863)
- BUSI's Table 1 lists 487 benign images, which conflicts with its stated total of 780. The audit letter counts 437. — [Al-Dhabyani et al., 2020](https://doi.org/10.1016/j.dib.2019.104863); [Pawłowska et al., 2023](https://doi.org/10.1016/j.dib.2023.109247)
- 19% of BUSI images (155) are copies. 8 lesions appear in both the benign and malignant sets. 70 images show the axilla. Caliper measurements appear in 127 images and text in 126. Cleaning leaves at most 529 images (399 without annotations). — [Pawłowska et al., 2023](https://doi.org/10.1016/j.dib.2023.109247)
- Random splitting of BUSI can put the same image in both train and test and "inflate the model performance … due to information leakage." — [Pawłowska et al., 2023](https://doi.org/10.1016/j.dib.2023.109247)
- UDIAT Dataset B has 163 images (53 malignant, 110 benign), acquired on a different system from Dataset A (306 images). — [Yap et al., 2018](https://doi.org/10.1109/JBHI.2017.2731873)
- A peer-reviewed table reports that the 163-case UDIAT set is histopathologically confirmed and single-device. It also documents a duplicated image (Case-177 = Case-210), measurement markers, a missing annotation and a visible biopsy needle. — [Pawłowska et al., 2024 (BrEaST), Table 1](https://doi.org/10.1038/s41597-024-02984-z)
- BrEaST has 256 images from 256 patients (154 benign, 98 malignant, 4 normal) on 4 device families, all confirmed by biopsy or follow-up, with BI-RADS features. — [Pawłowska et al., 2024](https://doi.org/10.1038/s41597-024-02984-z)
- OASBUD has 100 lesions (52 malignant, 48 benign) from 78 women, as raw RF data. Malignant lesions are biopsy-proven; some benign lesions are confirmed only by 2-year follow-up. — [Piotrzkowska-Wróblewska et al., 2017](https://doi.org/10.1002/mp.12538)
- BUSIS has 562 images from 3 hospitals and 5 device types, with masks from 3 radiologists plus a senior adjudicator. Most deep learning methods reach DSC ≥ 0.90. — [Zhang et al., 2022](https://doi.org/10.3390/healthcare10040729)

### Inferences
- **No patient-level splits for BUSI.** BUSI has more images than patients (780 vs 600) and no IDs. A patient-level split is therefore impossible on BUSI, and image-level random splits can leak same-patient images and even identical images. This inference rests on B-1 and B-2; no paper we found measures the size of the leakage on BUSI with patient IDs.
- **What BUS-BRA's design fixes.** Biopsy-proven labels, patient IDs, official patient-level folds and 4 devices address the documented weaknesses: BUSI's unstated label source, duplicates and missing IDs, and Dataset B's small size and single device. The BUS-BRA figures (1,875 images, 1,064 patients) come from the project brief and the A1 notes; cite them from Gómez-Flores et al. (2024), https://doi.org/10.1002/mp.16812, after checking them there.
- **The caliper problem.** BUS-BRA does not remove the problem of burned-in calipers and text that B-2 documents for BUSI. Our article should state how calipers and text are handled (masking, inpainting or cropping), or at least run a shortcut check (see Q4).

### Gaps
- I could not read the UDIAT Dataset B primary full text (IEEE paywall). For Dataset B, the device, the number of patients and the label source are verified only via secondary sources (BrEaST Table 1 for histopathology; arXiv papers for the device).
- BUSIS label source, patient count and split protocol were not found in the passages I read.
- I found no peer-reviewed study that directly measures performance inflation from BUSI duplicates. An arXiv preprint (2508.17768) reports Dice falling after deduplication, but it is a recent preprint with unknown citation impact, so I left it out (see the Unverified list under Q4).

---

## Q2. What do recent (2020–2026) reviews identify as open problems in breast US CAD?

### Takeaway
Reviews from 2021 to 2026 agree on the main problems:
- small, single-centre, retrospective datasets;
- poor generalization across devices and centres (domain shift);
- inadequate external validation, which leads to overestimated performance;
- interpretability and explainability (XAI) needs;
- operator dependence and annotation variability;
- inconsistent evaluation on private data.

None of the reviews I read names patient-level splitting explicitly as a gap. That point has to be cited from the leakage literature (Q4) and the BUSI letter (B-2).

### Source records

**F-1: Afrin et al. (2023)**
- **APA:** Afrin, H., Larson, N. B., Fatemi, M., & Alizad, A. (2023). Deep learning in different ultrasound methods for breast cancer, from diagnosis to prognosis: Current trends, challenges, and an analysis. *Cancers, 15*(12), 3139. https://doi.org/10.3390/cancers15123139
- **Type:** journal review.
- **Content (full text read via Europe PMC, PMC10296633):**
  - Reviews deep learning on B-mode, elastography and other US modes, covering papers from 2017 to February 2023.
  - Of about 130 papers screened, 59 primary studies were included.
  - A table lists, for each study, the models, hyperparameters, stated limitations and metrics, including Dice on BUSI and UDIAT.
- **Key statements (Discussion):**
  - "the most common limitation is a small dataset."
  - "Using single-center samples is another commonly mentioned limitation due to its effect on making the model less generalizable."
  - "Most of the studies were retrospective."
  - Samples can be class-imbalanced.
  - "Variation exists in the results due to the involvement of more than one radiologist."
  - Abstract: US "has the highest sensitivity for diagnosing breast masses, but it shows increased false negativity due to its high operator dependency."
- **Relevance:** Introduction and Related Work (open problems).
- **Limitation:**
  - Narrative review, not a systematic one.
  - The abstract's "second-leading cause of mortality" claim is not sourced from GLOBOCAN in what I read.
- **Citations:** C 47; S2 44.

**F-2: Ma et al. (2026)**
- **APA:** Ma, T., Wang, Z., Dong, J., Cheng, Y., Zhao, H., & Cui, X. (2026). Ultrasound-based artificial intelligence for breast lesion classification. *Frontiers in Oncology, 16*, Article 1759194. https://doi.org/10.3389/fonc.2026.1759194
- **Type:** journal narrative review.
- **Content (full text read via Europe PMC, PMC12979176):** covers AI for breast US classification, including radiomics, CNNs, generative AI, XAI and commercial CAD, with a focus on clinical translation.
- **Key statements:**
  - Abstract: "pervasive methodological limitations, such as small sample sizes, retrospective single-center designs, and inadequate external validation, that often lead to overestimation of real-world AI performance."
  - Body:
    - "AI models trained on data from one institution often experience significant performance degradation when applied to data from another, due to differences in ultrasound machine vendors, imaging protocols, operator techniques, and patient population characteristics."
    - "device differences, inconsistent annotations, and non-standardized acquisition can all lead to reduced diagnostic accuracy."
    - Manual ROI selection "introduces operator-dependent variability."
    - Non-mass lesions "represent 15–20% of breast malignancies but are often overlooked in AI studies."
  - XAI limitations: Grad-CAM "can only locate spatial regions and cannot quantify feature contribution."
  - Abstract: US "efficacy can be limited by operator dependency and interpretive variability."
- **Relevance:** Introduction (open problems); Discussion (generalization, XAI, limitations of our single-dataset study).
- **Limitation:**
  - Narrative review.
  - Very recent; C 6.

**F-3: Ilesanmi et al. (2021)**
- **APA:** Ilesanmi, A. E., Chaumrattanakul, U., & Makhanov, S. S. (2021). Methods for the segmentation and classification of breast ultrasound images: A review. *Journal of Ultrasound, 24*(4), 367–382. https://doi.org/10.1007/s40477-020-00557-5
- **Type:** journal review.
- **Content (abstract only; Europe PMC full text failed):** reviews conventional and semantic (deep) BUS segmentation methods and classification methods, and examines "popular datasets used to evaluate BUS images."
- **Key figures:** none quantitative in the abstract.
- **Relevance:** Related Work (a methods taxonomy that spans classical and deep approaches, matching our classical-vs-CNN comparison).
- **Limitation:** I read the abstract only, so the specific gaps it lists are unknown. Read the full text before citing it for any specific claim.
- **Citations:** C 42.

The supporting surveys B-6 (BUSIS) and B-7 (Alsharid) also apply here:
- BUSIS motivation: earlier BUS segmentation methods were "assessed using relatively small private datasets with different quantitative metrics, which results in a discrepancy in performance comparison."
- Alsharid: 72 public US datasets, most of mid or low quality.

### Cited Findings
- Small datasets are the most common stated limitation in deep learning breast US studies, followed by single-centre samples, retrospective designs, class imbalance and inter-radiologist variation. — [Afrin et al., 2023](https://doi.org/10.3390/cancers15123139)
- Small samples, retrospective single-centre designs and inadequate external validation "often lead to overestimation of real-world AI performance." — [Ma et al., 2026](https://doi.org/10.3389/fonc.2026.1759194)
- Cross-institution performance drops because of vendor, protocol, operator and population differences (domain shift). Multicentre studies show that device differences and inconsistent annotations reduce accuracy. — [Ma et al., 2026](https://doi.org/10.3389/fonc.2026.1759194)
- Explainability is a research priority. Grad-CAM localizes regions but cannot quantify feature contributions. — [Ma et al., 2026](https://doi.org/10.3389/fonc.2026.1759194)
- Evaluation on small private datasets with different metrics prevents objective comparison of BUS segmentation methods. — [Zhang et al., 2022](https://doi.org/10.3390/healthcare10040729)
- BrEaST notes that models "often underperform when they are tested on datasets collected using different devices at different sites due to domain shift." — [Pawłowska et al., 2024](https://doi.org/10.1038/s41597-024-02984-z)

### Inferences
- BUS-BRA lets us address some of these gaps directly:
  - **Small data:** 1,064 patients, among the larger public breast US sets.
  - **Device heterogeneity:** 4 devices, which also allows a per-device subgroup analysis.
  - **Evaluation consistency:** official folds and mean ± std across 5 folds.
- It does not address external validation, since all data are from a single dataset and institution as described by BUS-BRA (check this against A1). State this as a limitation. BrEaST or BUSI could serve as optional external tests, with BUSI's caveats.
- **Patient-level splitting as a gap.** Our patient-level emphasis is best justified by B-2 plus M-2, M-3 and M-4, not by these reviews.

### Gaps
- I did not find a 2024–2026 *systematic* (PRISMA) review dedicated to breast US segmentation and classification that I could verify in full text. A 2026 review by Fu et al. in *Advanced Ultrasound in Diagnosis and Therapy* appeared in search results (62 studies; Dice 0.79–0.91), but I did not verify it against a primary record, so it is not included.
- The Al-Karawi et al. (2024) *Tomography* review (https://doi.org/10.3390/tomography10050055) covers mammography and US together. I found it but did not read it, so it is not included.
- I could not see F-3's specific gaps (abstract only).

---

## Q3. What are the exact current global breast cancer figures, and what is the clinical role and what are the limitations of breast US?

### Takeaway
GLOBOCAN 2022 (Bray et al., 2024, CA Cancer J Clin) reports in its **Abstract** that female breast cancer accounts for **11.6% of all new cancer cases** (second after lung, 12.4%) and **6.9% of cancer deaths** (fourth). It is the most frequent cancer in women for both cases and deaths. The IARC follow-up paper (Kim et al., 2025, Nature Medicine) gives the absolute figures in its **Abstract**: "**2.3 million new cases and 670,000 deaths** from female breast cancer occurred in 2022."

Two trials establish the case for supplemental US screening:
- **ACRIN 6666:** in women with dense breasts, adding US raises cancer yield and AUC, but also false positives; the PPV of biopsy recommendations is 8.9% for US.
- **J-START:** adjunctive US raises sensitivity (91.1% vs 77.0%) but lowers specificity (87.7% vs 91.4%).

Inter-observer agreement on the BI-RADS final category is only fair (κ = 0.28).

### Source records

**G-1: GLOBOCAN 2022**
- **APA:** Bray, F., Laversanne, M., Sung, H., Ferlay, J., Siegel, R. L., Soerjomataram, I., & Jemal, A. (2024). Global cancer statistics 2022: GLOBOCAN estimates of incidence and mortality worldwide for 36 cancers in 185 countries. *CA: A Cancer Journal for Clinicians, 74*(3), 229–263. https://doi.org/10.3322/caac.21834
- **Type:** journal.
- **Content (abstract only; the Wiley full text returned 403):** IARC estimates for 2022 across 185 countries and 36 cancers.
- **Key figures (Abstract):**
  - "close to 20 million new cases of cancer … alongside 9.7 million deaths."
  - Incidence: lung 12.4%, "followed by cancers of the female breast (11.6%)."
  - Mortality: lung 18.7%, colorectal 9.3%, liver 7.8%, "female breast (6.9%)."
  - "Breast cancer and lung cancer were the most frequent cancers in women and men, respectively (both cases and deaths)."
- **Absolute breast counts:** the exact Table 1 counts (e.g., 2,308,897 cases and 665,684 deaths) are **not verified**. Secondary sources give conflicting unrounded death counts (665,684 vs 666,103). Do not quote unrounded numbers unless you read Table 1 yourself.
- **Relevance:** first sentence of the Introduction.
- **Citations:** C 26,061; S2 40,198.

**G-2: IARC breast cancer update**
- **APA:** Kim, J., Harper, A., McCormack, V., Sung, H., Houssami, N., Morgan, E., Mutebi, M., Garvey, G., Soerjomataram, I., & Fidler-Benaoudia, M. M. (2025). Global patterns and trends in breast cancer incidence and mortality across 185 countries. *Nature Medicine, 31*(4), 1154–1162. https://doi.org/10.1038/s41591-025-03502-3
- **Type:** journal.
- **Content (abstract only):** uses GLOBOCAN 2022, CI5plus and the WHO mortality database to analyse current and 2050 burden and 10-year trends.
- **Key figures (Abstract):**
  - "Globally, 2.3 million new cases and 670,000 deaths from female breast cancer occurred in 2022."
  - "By 2050, new cases and deaths will have increased by 38% and 68%, respectively."
- **Relevance:** Introduction (absolute numbers with a peer-reviewed source).
- **Citations:** C 1416.

**G-3: ACRIN 6666**
- **APA:** Berg, W. A., Blume, J. D., Cormack, J. B., Mendelson, E. B., Lehrer, D., Böhm-Vélez, M., Pisano, E. D., Jong, R. A., Evans, W. P., Morton, M. J., Mahoney, M. C., Larsen, L. H., Barr, R. G., Farria, D. M., Marques, H. S., Boparai, K., & ACRIN 6666 Investigators. (2008). Combined screening with ultrasound and mammography vs mammography alone in women at elevated risk of breast cancer. *JAMA, 299*(18), 2151–2163. https://doi.org/10.1001/jama.299.18.2151
- **Pages caveat:** Crossref lists the first page only (2151) and only Berg as author. The authors are taken from PubMed/Europe PMC. **The end page 2163 is unverified; write "2151–" or check it.**
- **Type:** journal (multicentre trial).
- **Content (abstract only):** 2,809 women with heterogeneously or extremely dense breast tissue at elevated risk, recruited at 21 sites, received both mammography and physician-performed US in randomized order, with masked readers. The reference standard (pathology plus 12-month follow-up) was available for 2,637 women.
- **Key figures (Abstract):**
  - Diagnostic yield rose from 7.6 per 1000 (mammography) to 11.8 per 1000 (combined); supplemental yield 4.2 per 1000 (95% CI 1.1–7.2).
  - AUC rose from 0.78 to 0.91.
  - Of 12 US-only cancers, 11 (92%) were invasive, median size 10 mm.
  - PPV of biopsy recommendation: mammography 22.6%; **US 8.9% (21/235)**; combined 11.2%.
  - Conclusion: US "will also substantially increase the number of false positives."
- **Relevance:** Introduction (role of US in dense breasts; false positives and benign biopsies motivate CAD).
- **Citations:** C 1316; E 965.

**G-4: J-START**
- **APA:** Ohuchi, N., Suzuki, A., Sobue, T., Kawai, M., Yamamoto, S., Zheng, Y.-F., Shiono, Y. N., Saito, H., Kuriyama, S., Tohno, E., Endo, T., Fukao, A., Tsuji, I., Yamaguchi, T., Ohashi, Y., Fukuda, M., Ishida, T., & J-START investigator groups. (2016). Sensitivity and specificity of mammography and adjunctive ultrasonography to screen for breast cancer in the Japan Strategic Anti-cancer Randomized Trial (J-START): A randomised controlled trial. *The Lancet, 387*(10016), 341–348. https://doi.org/10.1016/S0140-6736(15)00774-6
- **Type:** journal (randomized controlled trial).
- **Content (abstract only):** 72,998 women aged 40–49 were randomized to mammography plus US (n = 36,859) or mammography alone (n = 36,139).
- **Key figures (Abstract):**
  - Sensitivity 91.1% (95% CI 87.2–95.0) vs 77.0% (70.3–83.7), p = 0.0004.
  - Specificity 87.7% (87.3–88.0) vs 91.4% (91.1–91.7). The p-value was truncated in the record I read.
  - "Adjunctive ultrasonography increases sensitivity and detection rate of early cancers."
- **Relevance:** Introduction.
- **Citations:** C 567.

**G-5: BI-RADS inter-observer variability**
- **APA:** Lazarus, E., Mainiero, M. B., Schepps, B., Koelliker, S. L., & Livingston, L. S. (2006). BI-RADS lexicon for US and mammography: Interobserver variability and positive predictive value. *Radiology, 239*(2), 385–391. https://doi.org/10.1148/radiol.2392042127
- **Type:** journal.
- **Content (abstract only):** 5 radiologists retrospectively reviewed 94 biopsied lesions in 91 women (30 malignant, 68% benign), using BI-RADS 4th edition.
- **Key figures (Abstract):**
  - US descriptor κ: orientation 0.61, shape 0.66, boundary 0.69, margin 0.40, **posterior acoustic features 0.40**, echo pattern 0.29.
  - **Final assessment category κ = 0.28 (fair).**
  - PPV: 4a 6%, 4b 15%, 4c 53%, 5 91%.
- **Relevance:**
  - Introduction (operator and reader variability motivates CAD).
  - Method (why BI-RADS is not used as an input; the moderate agreement on posterior features is also relevant to our no-vertical-flip rule).
- **Limitation:**
  - Uses the older 4th edition.
  - Small sample.
  - Includes mammography lesions; the final-category κ is pooled across US and mammography (as I read the abstract).
- **Citations:** C 417.

### Cited Findings
- Female breast cancer accounts for 11.6% of new cancer cases and 6.9% of cancer deaths in 2022. It is the most frequent cancer in women for both cases and deaths. — [Bray et al., 2024, Abstract](https://doi.org/10.3322/caac.21834)
- In 2022 there were 2.3 million new female breast cancer cases and 670,000 deaths. By 2050, cases are projected to rise 38% and deaths 68%. — [Kim et al., 2025, Abstract](https://doi.org/10.1038/s41591-025-03502-3)
- Adding US to mammography in dense-breasted high-risk women yields 4.2 additional cancers per 1000 and raises AUC from 0.78 to 0.91. The PPV of US-prompted biopsy is 8.9%, so false positives increase substantially. — [Berg et al., 2008](https://doi.org/10.1001/jama.299.18.2151)
- Adjunctive US increased sensitivity from 77.0% to 91.1% but reduced specificity from 91.4% to 87.7% (RCT, n = 72,998). — [Ohuchi et al., 2016](https://doi.org/10.1016/S0140-6736(15)00774-6)
- Inter-observer agreement on the BI-RADS final category is fair (κ = 0.28). For US posterior acoustic features and margin, agreement is moderate (κ = 0.40). — [Lazarus et al., 2006](https://doi.org/10.1148/radiol.2392042127)
- Breast US "efficacy can be limited by operator dependency and interpretive variability." — [Ma et al., 2026](https://doi.org/10.3389/fonc.2026.1759194). Breast US has "increased false negativity due to its high operator dependency." — [Afrin et al., 2023](https://doi.org/10.3390/cancers15123139)

### Inferences
- **Suggested Introduction chain:**
  1. Disease burden (G-1, G-2).
  2. Value of US in dense breasts (G-3, G-4).
  3. Its cost: false positives, low biopsy PPV, reader variability (G-3, G-5).
  4. Hence the motivation for objective CAD (F-1, F-2).
- **Lazarus κ and our BI-RADS rule.** The low κ also supports excluding BI-RADS as an input. It is a subjective reader judgment, and it is also close to the label, which is the main leakage argument.

### Gaps
- The exact absolute breast cancer counts in Bray et al. (2024), Table 1, are not verified (paywall/403). Use the percentages from Bray et al. (2024) and "2.3 million / 670,000" from Kim et al. (2025). Alternatively, read Table 1 of Bray et al. directly before quoting 2,308,897 or 665,684.
- I read the ACRIN 6666 and J-START abstracts only. The JAMA end page could not be verified from Crossref.
- I did not search for a peer-reviewed source on the benign biopsy rate in diagnostic (non-screening) breast US. The only biopsy-PPV evidence here is the screening PPV from ACRIN 6666.

---

## Q4. Do data leakage (image-level instead of patient-level splits) and shortcut learning bias or inflate medical imaging results?

### Takeaway
Yes, and the effect can be large:
- **Slice-level vs subject-level CV (brain MRI):** slice-level CV inflated accuracy by 29–55 percentage points. With random labels, it still gave about 96% accuracy, against 50% with subject-level splits.
- **Leakage across fields:** leakage, including duplicates, non-independent train/test samples and pre-processing or feature selection on the full data, affected 294 papers in 17 fields.
- **Medical imaging specifically:** repeated measurements of one patient split across train and test, and feature selection before CV, are documented failure modes.
- **Shortcut learning:** deep networks exploit spurious cues such as chest drains, dermatologist skin markings, and hospital- or source-specific features in COVID chest X-rays. These cues can survive even external validation.

Burned-in calipers in breast US are a direct analogue of these cues; B-2 notes that "measurements point tumor directly."

### Source records

**M-1: Geirhos et al. (2020)**
- **APA:** Geirhos, R., Jacobsen, J.-H., Michaelis, C., Zemel, R., Brendel, W., Bethge, M., & Wichmann, F. A. (2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence, 2*(11), 665–673. https://doi.org/10.1038/s42256-020-00257-z
- **Type:** journal (Perspective). Also available as arXiv:2004.07780.
- **Content (abstract only, via Semantic Scholar):** defines shortcuts as "decision rules that perform well on standard benchmarks but fail to transfer to more challenging testing conditions, such as real-world scenarios." It frames many deep learning failures as symptoms of shortcut learning and gives recommendations for model interpretation and benchmarking (out-of-distribution testing).
- **Protocol:** not applicable (Perspective).
- **Relevance:** Introduction or Method (why we control for calipers and text); Discussion (Grad-CAM checks).
- **Limitation:** conceptual paper, not specific to medical imaging.
- **Citations:** C 2341; S2 4328.

**M-2: Varoquaux & Cheplygina (2022)**
- **APA:** Varoquaux, G., & Cheplygina, V. (2022). Machine learning for medical imaging: Methodological failures and recommendations for the future. *npj Digital Medicine, 5*(1), Article 48. https://doi.org/10.1038/s41746-022-00592-y
- **Type:** journal (Perspective/review).
- **Content (full text read via Europe PMC, PMC9005663):**
  - Reviews failures across the publication lifecycle: dataset bias, evaluation noise, leakage, and incentives.
  - Analyses 8 Kaggle medical imaging challenges and finds that evaluation noise is often larger than the winner's margin. Only 2 of the 8 have a winner gap larger than the evaluation noise.
- **Key quotations (section "Improper evaluation procedures and leakage"):**
  - "incorrect implementations of this procedure can easily leak information, leading to overoptimistic results."
  - Examples: "performing feature selection on the full dataset, before cross-validation" (circular analysis), and "repeated measures of an individual are split across train and test set, the algorithm then learning to recognize the individual patient rather than markers of a condition."
  - "Overfitting by observer": tuning on CV performance effectively includes the test folds.
- **Key quotations (section "Datasets may be biased"):** spurious correlations such as "a chest drain" in pneumothorax X-rays and "markings placed by dermatologists next to the lesions."
- **Protocol:** not applicable (review of evidence).
- **Relevance:**
  - Method: justifies patient-level splits, feature selection inside the CV pipeline, and reporting mean ± std.
  - Discussion: comparisons with other papers.
- **Citations:** C 761; S2 296 (the counts differ between databases).

**M-3: Yagis et al. (2021)**
- **APA:** Yagis, E., Atnafu, S. W., García Seco de Herrera, A., Marzi, C., Scheda, R., Giannelli, M., Tessa, C., Citi, L., & Diciotti, S. (2021). Effect of data leakage in brain MRI classification using 2D convolutional neural networks. *Scientific Reports, 11*(1), Article 22544. https://doi.org/10.1038/s41598-021-01681-w
- **Type:** journal.
- **Datasets:** OASIS, ADNI, PPMI, and a local de-novo Parkinson's disease dataset (Versilia).
- **Task:** classification of Alzheimer's disease or Parkinson's disease vs healthy controls with 2D CNNs (two VGG variants and ResNet-18).
- **Content (full text read via Europe PMC, PMC8604922):** compares the same models under subject-level CV and slice-level CV.
- **Key figures (Abstract):**
  - Slice-level CV "erroneously boosted the average slice level accuracy on the test set by 30% on … OASIS, 29% on … ADNI, 48% on … PPMI and 55% on a local de-novo PD Versilia dataset."
  - With random labels: "about 96% of (erroneous) accuracy (slice-level split) and 50% accuracy (subject-level split)."
- **Key figures (Discussion):** inflation was 40–55% on smaller datasets, "in some cases from barely above chance level to about 99%." Its Tables 1–3 list published neuroimaging studies that used slice-level splits.
- **Protocol / patient-level:** both. The paper explicitly contrasts subject-level (yes) with slice-level (no).
- **Relevance:** Method (patient-level folds). In 2D breast US, several images per patient play the same role as slices per subject; this is an analogy, not a direct demonstration.
- **Limitation:** MRI slices are more correlated than separate US images of one lesion, so the size of the effect may not transfer.
- **Citations:** C 200; S2 201.

**M-4: Kapoor & Narayanan (2023)**
- **APA:** Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns, 4*(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
- **Type:** journal.
- **Content (full text read via Europe PMC, PMC10499856):**
  - Survey of leakage across 17 fields (294 papers).
  - An eight-type taxonomy, plus model info sheets as a remedy.
  - A case study of civil-war prediction.
- **Taxonomy items relevant to us:**
  - [L1.2] pre-processing (e.g., oversampling) on train and test together.
  - [L1.3] feature selection on train and test together.
  - [L1.4] duplicates in datasets.
  - [L2] illegitimate features, i.e. proxies of the outcome (our BI-RADS rule).
  - [L3.2] non-independence between train and test samples: "In the extreme (but unfortunately common) case, training and test samples come from the same people."
- **Key figures (Abstract):** "17 fields where leakage has been found, collectively affecting 294 papers."
- **Relevance:** Method. Directly supports CLAUDE.md rules 1–4: patient-level split, selection/scaler/SMOTE fitted inside folds, no BI-RADS input, test-set isolation.
- **Limitation:** not specific to imaging. The case study is not medical.
- **Citations:** C 2141.

**M-5: DeGrave et al. (2021)**
- **APA:** DeGrave, A. J., Janizek, J. D., & Lee, S.-I. (2021). AI for radiographic COVID-19 detection selects shortcuts over signal. *Nature Machine Intelligence, 3*(7), 610–619. https://doi.org/10.1038/s42256-021-00338-7
- **Type:** journal.
- **Content (abstract only, via Semantic Scholar):** applies XAI to COVID-19 chest X-ray models.
- **Key findings (Abstract):**
  - The models "rely on confounding factors rather than medical pathology … appear accurate, but fail when tested in new hospitals."
  - "evaluation of a model on external data is insufficient to ensure AI systems rely on medically relevant pathology."
- **Protocol:** within-source vs external-hospital testing. Patient-level status is **not stated** in the abstract.
- **Relevance:** Discussion (shortcut check with Grad-CAM; calipers and text as potential confounders).
- **Limitation:** chest X-ray, not US.
- **Citations:** C 601; S2 905.

### Cited Findings
- Shortcuts are decision rules that do well on benchmarks but fail under harder, real-world test conditions. — [Geirhos et al., 2020](https://doi.org/10.1038/s42256-020-00257-z)
- Splitting one individual's repeated measurements across train and test makes the model "recognize the individual patient rather than markers of a condition." Feature selection before CV leads to "overoptimistic results." — [Varoquaux & Cheplygina, 2022](https://doi.org/10.1038/s41746-022-00592-y)
- In only 2 of 8 Kaggle medical imaging challenges did the winner's margin exceed evaluation noise. — [Varoquaux & Cheplygina, 2022](https://doi.org/10.1038/s41746-022-00592-y)
- Slice-level CV inflated test accuracy by 29–55%. Random labels still gave about 96% accuracy with slice-level splits, against 50% with subject-level splits. — [Yagis et al., 2021](https://doi.org/10.1038/s41598-021-01681-w)
- Leakage has been found in 17 fields and 294 papers. Duplicates, non-independent samples and full-data pre-processing or feature selection are named leakage types. — [Kapoor & Narayanan, 2023](https://doi.org/10.1016/j.patter.2023.100804)
- COVID-19 chest X-ray models learned confounders that failed in new hospitals, and external validation alone did not reveal the shortcut. — [DeGrave et al., 2021](https://doi.org/10.1038/s42256-021-00338-7)
- In BUSI, caliper and measurement annotations "often overlap the region of the lesion … especially in machine learning when measurements point tumor directly." — [Pawłowska et al., 2023](https://doi.org/10.1016/j.dib.2023.109247)

### Inferences
- **Patient-level folds.** BUS-BRA has 1,875 images from 1,064 patients, so many patients contribute more than one image. M-3 and M-4 [L3.2] predict optimistic bias under image-level splits. We could add an ablation: the same model under image-level vs patient-level CV. That would turn this literature into a measured result on breast US. I found no published breast-US-specific measurement of this effect, so the ablation would also be a contribution.
- **Calipers as a shortcut.** Calipers in malignant or benign images may correlate with the label or point at the lesion. M-1, M-5 and B-2 support:
  - an ablation with and without caliper/text masking;
  - Grad-CAM checks that attention lies on the lesion, not on the markers.

### Gaps
I found no peer-reviewed study that quantifies caliper or annotation shortcut learning specifically in breast US. The evidence is indirect: B-2 for breast US, and Varoquaux & Cheplygina's dermatology-marker example.

#### Unverified / not included (with reason)
- **Fu et al. (2026), *Advanced Ultrasound in Diagnosis and Therapy***, a breast US segmentation and classification review (62 studies; Dice 0.79–0.91). It appeared only in a search-engine summary. I did not check the DOI or authors.
- **arXiv 2508.17768 (2025)**, "Towards Trustworthy Breast Tumor Segmentation in Ultrasound using Monte Carlo Dropout and Deep Ensembles…". Per the search summary, it reports a BUSI Dice of 0.7514 with duplicates vs about 0.71–0.72 after deduplication. It is a recent preprint, not verified and not highly cited, so excluded under the rules.
- **Al-Karawi et al. (2024), *Tomography* 10(5)**, "A Review of Artificial Intelligence in Breast Imaging", https://doi.org/10.3390/tomography10050055. The metadata exists in Europe PMC, but I did not read the content. It also mixes in mammography, which is out of scope.
- **Fujioka et al. (2020), *Diagnostics* 10(12), 1055**, https://doi.org/10.3390/diagnostics10121055. The Crossref metadata is verified, but I did not read the content. Usable if someone reads it.
- **Exact GLOBOCAN 2022 absolute breast counts** (2,308,897 cases; 665,684 or 666,103 deaths). These come only from secondary or aggregator sources, and those sources conflict. Not used.
- **UDIAT Dataset B device** (Siemens ACUSON Sequoia C512, 17L5 HD). Supported only by secondary arXiv papers, not the primary IEEE paper.
- **Zech et al. (2018), *PLoS Medicine*** (confounding across hospitals in chest X-ray). Not checked within the budget.
