# D — Deep learning segmentation architectures and breast-ultrasound lesion segmentation (non-BUS-BRA)

Scope: foundational segmentation architectures (U-Net, UNet++, Attention U-Net, DeepLabV3+, ResNet), segmentation metrics (Dice, IoU/Jaccard, Hausdorff/HD95), and 2018+ application studies of deep segmentation on breast US (BUSI, UDIAT Dataset B, private data). BUS-BRA studies, classification, multi-task models and classical methods are out of scope.

How these were verified (2026-12-07): every bibliographic field below comes from the Crossref record (`https://api.crossref.org/works/<DOI>`). Citation counts come from Crossref (`is-referenced-by-count`) and OpenAlex (`cited_by_count`), both read on 2026-12-07. Abstracts come from OpenAlex/arXiv. Full texts were read from arXiv PDFs (Abraham & Khan; Shareef et al.; Xue et al.), PMC (Byra et al., PMC8545275; Taha & Hanbury, PMC4533825) and PLOS (Zhuang et al.; Badawy et al.). A field I could not confirm in a primary record is marked "unknown". Accents in some author names show up garbled in Crossref (for example "Mart�"). Those are written with the spelling used in the papers' own reference lists, and each case is flagged.

---

## Q0. Which sources are verified, and what does each say? (source records D-1 … D-18)

### Takeaway
All 18 records below were matched to a Crossref, arXiv or publisher record. They cover the 7 foundational and metric sources, 2 dataset references (BUSI, UDIAT Dataset B) and 7 breast-US application studies, plus 2 weaker supporting studies. For SMU-Net (D-16) and AAU-Net (D-17) I could read only the abstract, so neither has a verified number.

### Cited Findings

#### Foundational architectures

**D-1 — U-Net**
- **APA 7:** Ronneberger, O., Fischer, P., & Brox, T. (2015). U-Net: Convolutional networks for biomedical image segmentation. In *Medical Image Computing and Computer-Assisted Intervention – MICCAI 2015* (Lecture Notes in Computer Science, pp. 234–241). Springer International Publishing. https://doi.org/10.1007/978-3-319-24574-4_28
- **DOI:** 10.1007/978-3-319-24574-4_28. **Type:** conference paper (LNCS book chapter). The LNCS volume number is not in the Crossref record, so it is "unknown". Secondary reference lists give 9351, but I did not confirm that from the primary record.
- **Dataset / task:** biomedical (microscopy) segmentation. It is cited here as the architecture, not for results.
- **Method:** symmetric encoder–decoder fully convolutional network. Skip connections concatenate same-resolution encoder features into the decoder.
- **Results:** not extracted, because this is an architecture citation (abstract not available from OpenAlex).
- **Relevance:** Introduction and Method, as one of our two compared architectures.
- **Limitation:** designed for microscopy and trained from scratch. Plain skip connections fuse only same-scale features. UNet++ (D-3) argues against exactly this.
- **Citations:** Crossref 66,382; OpenAlex 119,096.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1007/978-3-319-24574-4_28); [DOI](https://doi.org/10.1007/978-3-319-24574-4_28)

**D-2 — UNet++ (DLMIA 2018 workshop version)**
- **APA 7:** Zhou, Z., Rahman Siddiquee, M. M., Tajbakhsh, N., & Liang, J. (2018). UNet++: A nested U-Net architecture for medical image segmentation. In *Deep Learning in Medical Image Analysis and Multimodal Learning for Clinical Decision Support* (Lecture Notes in Computer Science, pp. 3–11). Springer International Publishing. https://doi.org/10.1007/978-3-030-00889-5_1
- **DOI:** 10.1007/978-3-030-00889-5_1. **Type:** conference/workshop paper (LNCS chapter). LNCS volume: unknown (not in the Crossref record).
- **Method:** nested, dense skip pathways between encoder and decoder, with deep supervision.
- **Relevance:** Related Work.
- **Citations:** Crossref 8,157; OpenAlex 14,142.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1007/978-3-030-00889-5_1)

**D-3 — UNet++ (IEEE TMI 2020, extended version; preferred citation)**
- **APA 7:** Zhou, Z., Siddiquee, M. M. R., Tajbakhsh, N., & Liang, J. (2020). UNet++: Redesigning skip connections to exploit multiscale features in image segmentation. *IEEE Transactions on Medical Imaging, 39*(6), 1856–1867. https://doi.org/10.1109/TMI.2019.2959609
- **DOI:** 10.1109/TMI.2019.2959609. **Type:** journal article.
- **Datasets:** six medical segmentation datasets (CT, MRI, EM). No ultrasound.
- **Method:** an efficient ensemble of U-Nets of varying depth that share one encoder and are trained with deep supervision. Skip connections are redesigned to aggregate features of different semantic scales, and the model can be pruned for faster inference.
- **Results (Abstract):** UNet++ "consistently outperforms the baseline models" across datasets and backbones, and "enhances segmentation quality of varying-size objects".
- **Relevance:** Related Work, as a U-Net variant we do not run.
- **Limitation:** no ultrasound evaluation. On breast US, GG-Net (D-15, Table 5) found UNet++ *below* U-Net on BUSI.
- **Citations:** Crossref 4,504; OpenAlex 5,300.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1109/TMI.2019.2959609); [OpenAlex abstract](https://api.openalex.org/works/doi:10.1109/TMI.2019.2959609)

**D-4 — Attention U-Net (preprint)**
- **Reference:** Oktay, O., Schlemper, J., Le Folgoc, L., Lee, M., Heinrich, M., Misawa, K., Mori, K., McDonagh, S., Hammerla, N. Y., Kainz, B., Glocker, B., & Rueckert, D. (2018). *Attention U-Net: Learning where to look for the pancreas* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1804.03999
- **Type:** **preprint** (arXiv:1804.03999; v1 11 Apr 2018, v3 20 May 2018). The arXiv comments field says it was accepted at MIDL'18 (revised version). I did not resolve a MIDL proceedings DOI. Pancreas CT task.
- **Relevance:** Related Work. Prefer D-5 as the peer-reviewed citation.
- **Citations:** not retrieved.
- **Note:** the DOI form `10.48550/arXiv.1804.03999` is arXiv's standard DOI scheme. I verified the arXiv abstract page, not the DataCite DOI itself.
- **Sources:** [arXiv](https://arxiv.org/abs/1804.03999)

**D-5 — Attention gated networks (peer-reviewed version of the attention-gate work)**
- **APA 7:** Schlemper, J., Oktay, O., Schaap, M., Heinrich, M., Kainz, B., Glocker, B., & Rueckert, D. (2019). Attention gated networks: Learning to leverage salient regions in medical images. *Medical Image Analysis, 53*, 197–207. https://doi.org/10.1016/j.media.2019.01.012
- **DOI:** 10.1016/j.media.2019.01.012. **Type:** journal article.
- **Datasets / task:** fetal ultrasound scan-plane classification, and segmentation on two 3D abdominal CT datasets.
- **Method:** attention gates (AGs) that can be added to U-Net or VGG. They learn to suppress irrelevant regions and highlight salient features, with little extra computation.
- **Results (Abstract):** AGs "consistently improve the prediction performance of the base architectures across different datasets and training sizes while preserving computational efficiency".
- **Relevance:** Related Work, for the attention variants used in breast US (D-12, D-14, D-17).
- **Limitation:** no breast US segmentation. Its segmentation results are on CT.
- **Citations:** Crossref 1,993; OpenAlex 2,360.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1016/j.media.2019.01.012); [OpenAlex abstract](https://api.openalex.org/works/doi:10.1016/j.media.2019.01.012)

**D-6 — DeepLabV3+**
- **APA 7:** Chen, L.-C., Zhu, Y., Papandreou, G., Schroff, F., & Adam, H. (2018). Encoder-decoder with atrous separable convolution for semantic image segmentation. In *Computer Vision – ECCV 2018* (Lecture Notes in Computer Science, pp. 833–851). Springer International Publishing. https://doi.org/10.1007/978-3-030-01234-2_49
- **DOI:** 10.1007/978-3-030-01234-2_49. **Type:** conference paper (LNCS chapter). LNCS volume: unknown (not in the Crossref record).
- **Dataset / task:** natural-image semantic segmentation. It is cited as an architecture.
- **Method:** a DeepLabV3 encoder (atrous convolution plus atrous spatial pyramid pooling for multi-scale context), with a simple decoder that refines object boundaries. It uses atrous depthwise-separable convolutions.
- **Results:** not extracted (architecture citation; abstract not available from OpenAlex).
- **Relevance:** Method, as our second compared architecture.
- **Limitation:** designed and benchmarked on natural images.
- **Citations:** Crossref 11,769; OpenAlex 24,833.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1007/978-3-030-01234-2_49)

**D-7 — ResNet (encoder backbone)**
- **APA 7:** He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. In *2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR)* (pp. 770–778). IEEE. https://doi.org/10.1109/CVPR.2016.90
- **DOI:** 10.1109/CVPR.2016.90. **Type:** conference paper.
- **Method:** residual learning. Layers learn residual functions with respect to their inputs, which makes very deep networks (up to 152 layers on ImageNet) easier to optimise.
- **Results (Abstract):** an ensemble reaches 3.57% top-5 error on the ImageNet test set (1st in ILSVRC 2015 classification). It gives a 28% relative improvement on COCO detection.
- **Relevance:** Method, as the encoder for both U-Net and DeepLabV3+ (ImageNet-pretrained).
- **Citations:** Crossref 183,161; OpenAlex 293,722.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1109/CVPR.2016.90); [OpenAlex abstract](https://api.openalex.org/works/doi:10.1109/CVPR.2016.90)

#### Segmentation metrics

**D-8 — Dice coefficient (original)**
- **APA 7:** Dice, L. R. (1945). Measures of the amount of ecologic association between species. *Ecology, 26*(3), 297–302. https://doi.org/10.2307/1932409
- **DOI:** 10.2307/1932409. **Type:** journal article.
- **Relevance:** Method (metrics).
- **Note:** I verified the metadata only and did not read the text.
- **Citations:** Crossref 10,198; OpenAlex 14,124.
- **Sources:** [Crossref](https://api.crossref.org/works/10.2307/1932409)

**D-9 — Metrics reference: Dice, Jaccard/IoU, Hausdorff and its quantile variant**
- **APA 7:** Taha, A. A., & Hanbury, A. (2015). Metrics for evaluating 3D medical image segmentation: Analysis, selection, and tool. *BMC Medical Imaging, 15*(1), Article 29. https://doi.org/10.1186/s12880-015-0068-x
- **DOI:** 10.1186/s12880-015-0068-x. **Type:** journal article (open access).
- **Content (full text, PMC4533825):** a review of 20 evaluation metrics, their properties and a selection protocol, plus an open-source tool (EvaluateSegmentation). Quotes:
  - "The Dice coefficient (DICE), also called the overlap index, is the most used metric in validating medical volume segmentations."
  - Jaccard and F-measure "provide the same ranking as the Dice coefficient", which follows from their equivalence relations.
  - "The HD is generally sensitive to outliers… it is not recommended to use the HD directly." The quantile method (Huttenlocher et al.) defines HD as "the q-th quantile of distances instead of the maximum, so that possible outliers are excluded". Its tool accepts e.g. `HD@0.9`.
  - Distance-based metrics are recommended when boundary accuracy matters, and the paper notes outlier and small-segment sensitivity.
- **Relevance:** Method (justification for Dice + IoU + HD95). Results discussion (Dice and IoU are monotonically related, so they rank models identically).
- **Limitation:** written for 3D volumes. "HD95" (the 95th percentile) is a specific choice of q that this paper does not prescribe.
- **Citations:** Crossref 2,829; OpenAlex 3,880.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1186/s12880-015-0068-x); [Europe PMC full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4533825/fullTextXML)

#### Dataset references (cite when quoting BUSI or Dataset B numbers)

**D-10 — UDIAT "Dataset B" origin paper**
- **APA 7:** Yap, M. H., Pons, G., Martí, J., Ganau, S., Sentís, M., Zwiggelaar, R., Davison, A. K., & Martí, R. (2018). Automated breast ultrasound lesions detection using convolutional neural networks. *IEEE Journal of Biomedical and Health Informatics, 22*(4), 1218–1226. https://doi.org/10.1109/JBHI.2017.2731873
- **Accent note:** Crossref garbles the accents. "Martí" and "Sentís" are taken from the reference lists of D-12 and D-14.
- **DOI:** 10.1109/JBHI.2017.2731873. **Type:** journal article.
- **Content (Abstract):** a **lesion detection** study (not segmentation) comparing Patch-based LeNet, U-Net and FCN-AlexNet transfer learning. Dataset A has 306 images (60 malignant, 246 benign). Dataset B has 163 images (53 malignant, 110 benign) and "will be made available for research purposes".
- **Relevance:** Related Work and Results discussion, as the dataset reference whenever Dataset B numbers (D-12, D-13, D-14) are quoted.
- **Limitation:** detection metrics only (TPF, FPs/image, F-measure).
- **Citations:** Crossref 1,019; OpenAlex 1,256.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1109/JBHI.2017.2731873); [OpenAlex abstract](https://api.openalex.org/works/doi:10.1109/JBHI.2017.2731873)

**D-11 — BUSI dataset**
- **APA 7:** Al-Dhabyani, W., Gomaa, M., Khaled, H., & Fahmy, A. (2020). Dataset of breast ultrasound images. *Data in Brief, 28*, Article 104863. https://doi.org/10.1016/j.dib.2019.104863
- **DOI:** 10.1016/j.dib.2019.104863. **Type:** journal article (data paper).
- **Content (Abstract):** three classes (normal, benign, malignant), intended for classification, detection and segmentation. The abstract gives no counts.
- **Counts (secondary, from D-15 §4.1):** "780 images from 600 female patients". D-15 gives the split as 437 benign, 210 [malignant], 133 normal. D-15 mistypes the second class as "benign masses".
- **Relevance:** Related Work and Results discussion.
- **Limitation:** see Q4. I found no statement that per-image patient IDs are distributed.
- **Citations:** Crossref 2,440; OpenAlex 3,210.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1016/j.dib.2019.104863); [OpenAlex abstract](https://api.openalex.org/works/doi:10.1016/j.dib.2019.104863)

#### Breast-US deep segmentation application studies

**D-12 — Abraham & Khan (2019): Focal Tversky loss + improved Attention U-Net**
- **APA 7:** Abraham, N., & Khan, N. M. (2019). A novel focal Tversky loss function with improved attention U-Net for lesion segmentation. In *2019 IEEE 16th International Symposium on Biomedical Imaging (ISBI 2019)* (pp. 683–687). IEEE. https://doi.org/10.1109/ISBI.2019.8759329
- **DOI:** 10.1109/ISBI.2019.8759329. **Type:** conference paper.
- **Dataset:** BUS 2017 Dataset B (UDIAT, 163 images "from different women"; average size 760×570), plus ISIC 2018 skin lesions.
- **Task:** binary lesion segmentation.
- **Method:** a focal Tversky loss (α=0.7, β=0.3, γ=4/3) that trades off precision and recall for small, imbalanced lesions. It is combined with an Attention U-Net that takes a multi-scale input image pyramid, with deep supervision.
- **Results (Table 1, arXiv v1 full text; 40 test images, mean ± sd):**
  - U-Net + Dice loss: DSC **0.547 ± 0.04**.
  - Attention U-Net + Dice loss: 0.615 ± 0.020.
  - Attention U-Net + multi-input + Tversky loss: 0.751 ± 0.042.
  - Attention U-Net + multi-input + focal Tversky loss: **0.804 ± 0.024** (precision 0.829, recall 0.817).
- **Abstract:** lesions occupy **4.84%** of the image area in BUS 2017. The method gives a +25.7% improvement over the standard U-Net.
- **Protocol:** resized to 128×128. 75/25 train–test split. "Ablation test results are recorded… with 5fold cross validation". No augmentation, no transfer learning.
- **Patient-level:** not stated. Each image is described as coming from a different woman, so an image-level split is de facto patient-disjoint (my inference).
- **Relevance:** Related Work and Results discussion (Dataset B baseline; small lesions and class imbalance; loss choice matters).
- **Limitation:**
  - Very small dataset (~120 train / 40 test images).
  - U-Net trained from scratch without augmentation, so the baseline is weak.
  - Numbers were read from arXiv v1 (1810.07842). The ISBI camera-ready version may differ.
  - The reported "attention + Dice loss < baseline"-type ordering is unstable at this sample size.
- **Citations:** Crossref 804; OpenAlex 1,192.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1109/ISBI.2019.8759329); [arXiv full text](https://arxiv.org/abs/1810.07842)

**D-13 — Byra et al. (2020): Selective-kernel U-Net, with external multi-center testing**
- **APA 7:** Byra, M., Jarosik, P., Szubert, A., Galperin, M., Ojeda-Fournier, H., Olson, L., O'Boyle, M., Comstock, C., & Andre, M. (2020). Breast mass segmentation in ultrasound with selective kernel U-Net convolutional neural network. *Biomedical Signal Processing and Control, 61*, Article 102027. https://doi.org/10.1016/j.bspc.2020.102027
- **DOI:** 10.1016/j.bspc.2020.102027. **Type:** journal article (author manuscript in PMC: PMC8545275).
- **Datasets:**
  - Development: 882 masses/images from UCSD (Siemens Acuson 59%, GE L9 21%, ATL HDI 20%).
  - External tests: UDIAT/Dataset B (163), OASBUD (100), BUSI (630, after removing multi-mass images).
- **Method:** a U-Net whose blocks use selective kernels. An attention mechanism fuses dilated and conventional convolutions, so the receptive field adapts to mass size.
- **Results:**
  - Internal test (Abstract/Table 1; 150 images): SK-U-Net mean Dice **0.826** vs U-Net **0.778**.
  - External, no fine-tuning (Table 2): UDIAT **0.780**, OASBUD **0.676**, BUSI **0.646**.
  - After fine-tuning (Table 2): 0.791 / 0.726 / 0.709.
  - Abstract: fine-tuning improved Dice by "~6%".
  - No IoU reported.
- **Protocol:** 632/100/150 train/val/test split with the class ratio preserved. 224×224 input with a 3×3 median filter. Trained from scratch (no ImageNet).
- **Patient-level:** not stated for the internal split. The external tests are inherently patient- and center-disjoint.
- **Relevance:**
  - Related Work and Results discussion: the strongest evidence of a cross-dataset/device generalisation drop.
  - Discussion: it states the problems (low contrast, speckle, size variation) and shows failure cases with "indistinct margins and posterior acoustic shadowing".
- **Limitation:** single train/test split (no CV, no std across folds). U-Net compared only internally. No pretraining.
- **Citations:** Crossref 311; OpenAlex 358.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1016/j.bspc.2020.102027); [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8545275/); [OpenAlex abstract](https://api.openalex.org/works/doi:10.1016/j.bspc.2020.102027)

**D-14 — Shareef, Xian & Vakanski (2020): STAN, small-tumor-aware network**
- **APA 7:** Shareef, B., Xian, M., & Vakanski, A. (2020). STAN: Small tumor-aware network for breast ultrasound image segmentation. In *2020 IEEE 17th International Symposium on Biomedical Imaging (ISBI)* (pp. 1–5). IEEE. https://doi.org/10.1109/ISBI45749.2020.9098691
- **DOI:** 10.1109/ISBI45749.2020.9098691. **Type:** conference paper. Crossref writes the title "Stan: Small Tumor-Aware Network…".
- **Datasets:**
  - BUSIS: 562 images from three hospitals and five scanners (GE VIVID 7, LOGIQ E9, Hitachi EUB6500, Philips iU22, Siemens ACUSON S2000).
  - UDIAT Dataset B: 163 images, Siemens ACUSON Sequoia C512.
- **Method:** two encoder branches with 1×1, 3×3 and 5×5 kernels per block. They fuse multi-scale context with high-resolution features to keep small tumors. Trained with a Dice loss.
- **Results (Table 1, arXiv full text), Jaccard (JI) / DSC:**

  | Method | BUSIS JI | BUSIS DSC | Dataset B JI | Dataset B DSC |
  |---|---|---|---|---|
  | U-Net | 0.825 | **0.897** | 0.653 | **0.745** |
  | SegNet | 0.820 | 0.895 | 0.595 | 0.708 |
  | FCN-AlexNet | 0.736 | 0.841 | 0.469 | 0.610 |
  | STAN | 0.847 | **0.912** | 0.695 | **0.782** |

- **Small tumors (Table 2; longest axis < 120 px):**
  - Dataset B: U-Net DSC 0.681 (FPR 0.682) vs STAN 0.759 (FPR 0.400).
  - BUSIS: U-Net 0.843 vs STAN 0.870.
- **Protocol:** 256×256 input, shift augmentation, 5-fold CV. FCN-AlexNet ImageNet-pretrained, others trained from scratch.
- **Patient-level:** not stated.
- **Relevance:** Related Work and Results discussion. It uses the same 256×256 input as our project, shows the size-dependent failure of U-Net, and shows the gap between Dataset B and the multi-scanner BUSIS.
- **Limitation:** no DeepLabV3+ baseline, std not reported, short ISBI paper. Numbers were read from arXiv 2002.01034; the IEEE version may differ.
- **Citations:** Crossref 86; OpenAlex 137.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1109/ISBI45749.2020.9098691); [arXiv full text](https://arxiv.org/abs/2002.01034)

**D-15 — Xue et al. (2021): Global Guidance Network (GG-Net). Direct U-Net vs DeepLabV3+ evidence**
- **APA 7:** Xue, C., Zhu, L., Fu, H., Hu, X., Li, X., Zhang, H., & Heng, P.-A. (2021). Global guidance network for breast lesion segmentation in ultrasound images. *Medical Image Analysis, 70*, Article 101989. https://doi.org/10.1016/j.media.2021.101989
- **DOI:** 10.1016/j.media.2021.101989. **Type:** journal article.
- **Datasets:**
  - BUSI: normal images removed, 3-fold CV.
  - Private dataset: 632 images from 200 patients, multiple systems, two Chinese hospitals. Annotated by 3 radiologists and refined by a senior radiologist. 7-fold CV.
- **Method:** an ImageNet-pretrained ResNeXt backbone with a global guidance block (spatial and channel non-local attention guided by fused multi-layer features). Boundary-detection modules add deep supervision. CRF post-processing is applied, and the same CRF is applied to every compared method.
- **Results (Table 5, BUSI without normal cases; mean ± sd, %):**

  | Method | Jaccard | Dice | HD |
  |---|---|---|---|
  | U-Net | 64.1 ± 1.8 | **73.3 ± 1.7** | 65.2 ± 4.7 |
  | UNet++ | 56.2 ± 1.7 | 66.0 ± 1.4 | 78.6 ± 6.1 |
  | FPN | 72.2 ± 1.6 | 80.4 ± 1.6 | 47.6 ± 5.8 |
  | DeepLabV3+ | 68.2 ± 1.8 | **77.2 ± 1.6** | 54.4 ± 5.9 |
  | SK-U-Net | n/a | 70.9 (no other metrics) | n/a |
  | DAF | 68.4 ± 3.1 | 77.1 ± 3.1 | 46.9 ± 8.1 |
  | GG-Net | 73.8 ± 1.1 | **82.1 ± 1.1** | 43.9 ± 4.8 |

- **Results (Table 4, private dataset; Jaccard / Dice):**
  - U-Net 69.3 / **78.0**; UNet++ 73.3 / 82.1; TernausNet 73.7 / 82.2.
  - FPN 77.2 / 85.4; DeepLabV3+ 73.4 / **81.5**; AG-UNet 74.1 / 82.8.
  - DAF 75.4 / 83.6; GG-Net 79.1 / **87.1**.
  - HD: U-Net 25.1, DeepLabV3+ 22.3, GG-Net 16.2.
- **Results (Table 6, BUSI including normal images in train and test), Dice:** U-Net 58.8, UNet++ 52.1, DeepLabV3+ 62.1, GG-Net 64.1.
- **Note on the tables:** in the PDF layout the method names were offset by one row from the values. The row-to-method mapping above was checked against the ar5iv HTML rendering.
- **Protocol:** 3-fold (BUSI) or 7-fold (private) CV. Compared methods were retrained from their public code. Augmentation was rotation plus horizontal flip.
- **Patient-level:** not stated for either dataset. Fold assignment by patient is not described, although patient counts are given.
- **Relevance:** Results discussion (the clearest head-to-head U-Net vs DeepLabV3+ on breast US, and the role of BUSI normal images); Related Work.
- **Limitations:**
  - Numbers were read from arXiv 2104.01896 (v1). The MedIA version may differ.
  - HD units are not stated in what I read (probably pixels).
  - The DeepLabV3+ backbone is not stated in what I read.
  - The ± is presumably across folds, but this is not confirmed.
  - The paper itself attributes the BUSI-vs-private gap to the lower image quality of BUSI.
- **Citations:** Crossref 238; OpenAlex 266.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1016/j.media.2021.101989); [arXiv PDF](https://arxiv.org/abs/2104.01896); [ar5iv HTML tables](https://ar5iv.labs.arxiv.org/html/2104.01896)

**D-16 — Ning et al. (2022): SMU-Net (abstract only)**
- **APA 7:** Ning, Z., Zhong, S., Feng, Q., Chen, W., & Zhang, Y. (2022). SMU-Net: Saliency-guided morphology-aware U-Net for breast lesion segmentation in ultrasound image. *IEEE Transactions on Medical Imaging, 41*(2), 476–490. https://doi.org/10.1109/TMI.2021.3116087
- **DOI:** 10.1109/TMI.2021.3116087. **Type:** journal article. Paywalled, and Europe PMC reports it as not open access.
- **Method (Abstract):**
  - Foreground and background saliency maps guide a main network and an auxiliary network.
  - A middle stream with background-assisted fusion, shape-aware, edge-aware and position-aware units.
- **Results:** **only the abstract was read.** It states higher performance and robustness than several state-of-the-art methods "on five datasets". No number is available.
- **Problems named (Abstract):** "intensity similarity between the surrounding tissues… and lesion regions", "low-contrast appearance and blurry boundary", "significant shape and position variation of lesions".
- **Protocol / patient-level:** unknown (abstract only).
- **Relevance:** Introduction (difficulties) and Related Work (morphology-aware U-Net variants).
- **Citations:** Crossref 165; OpenAlex 194.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1109/TMI.2021.3116087); [OpenAlex abstract](https://api.openalex.org/works/doi:10.1109/TMI.2021.3116087)

**D-17 — Chen et al. (2023): AAU-Net (abstract only)**
- **APA 7:** Chen, G., Li, L., Dai, Y., Zhang, J., & Yap, M. H. (2023). AAU-Net: An adaptive attention U-Net for breast lesions segmentation in ultrasound images. *IEEE Transactions on Medical Imaging, 42*(5), 1289–1300. https://doi.org/10.1109/TMI.2022.3226268
- **DOI:** 10.1109/TMI.2022.3226268. **Type:** journal article. There is no arXiv version (arXiv API title search returned nothing).
- **Method (Abstract):** a hybrid adaptive attention module (channel and spatial self-attention) replaces standard convolutions in U-Net.
- **Results:** **only the abstract was read.** It states better performance than several state-of-the-art methods on "three public breast ultrasound datasets", plus robustness and external-validation analyses. No number is available.
- **Problems named (Abstract):** "similar intensity distributions, variable tumor morphologies and blurred boundaries… especially for malignant tumors with irregular shapes".
- **Protocol / patient-level:** unknown.
- **Relevance:** Related Work (recent attention U-Net for breast US); Introduction (difficulties).
- **Citations:** Crossref 390; OpenAlex 495.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1109/TMI.2022.3226268); [OpenAlex abstract](https://api.openalex.org/works/doi:10.1109/TMI.2022.3226268)

**D-18 — Zhuang et al. (2019): RDAU-NET (supporting; no extractable numbers)**
- **APA 7:** Zhuang, Z., Li, N., Joseph Raj, A. N., Mahesh, V. G. V., & Qiu, S. (2019). An RDAU-NET model for lesion segmentation in breast ultrasound images. *PLOS ONE, 14*(8), Article e0221535. https://doi.org/10.1371/journal.pone.0221535
- **DOI:** 10.1371/journal.pone.0221535. **Type:** journal article (open access).
- **Datasets:** 1,062 images from Gelderse Vallei Hospital (NL), the First Affiliated Hospital of Shantou University, and UDIAT Dataset B. The 205 test images are 163 from Dataset B and 42 from Shantou.
- **Method:** a U-Net with residual units, dilated convolutions after the encoder, and attention gates replacing plain skip connections.
- **Results:** the abstract says only that all metrics (Accuracy, Dice, AUC, Precision, Sensitivity, Specificity, Recall, F1, M-IOU) were "above 80%". The values in Tables 3–4 could not be extracted from the HTML, so **I have no exact Dice/IoU**. The text says RDAU-NET outperforms U-Net, FCN8s/16s, SegNet, Residual U-Net, Squeeze U-Net and Dilated U-Net "in most of the evaluation parameters".
- **Protocol:** single fixed split of 730 train / 127 val / 205 test. Input 128×128 (chosen among 64–256). Augmentation includes a horizontal flip.
- **Patient-level:** no (image-level as described; patient counts not reported).
- **Relevance:** Related Work (residual + attention U-Net family); Introduction (it attributes the difficulty to "high noise, low contrast and weak boundary").
- **Limitation:** no extractable numbers, a single split, and test images from a different source than training.
- **Citations:** Crossref 238; OpenAlex 276.
- **Sources:** [Crossref](https://api.crossref.org/works/10.1371/journal.pone.0221535); [PLOS full text](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0221535)

### Inferences
- **Core citation set (10 sources):**
  - Foundations and metrics: D-1, D-3, D-5, D-6, D-7, D-8, D-9.
  - Application studies: D-13, D-14, D-15.
  - Supporting: D-12 (Dataset B, loss/attention), D-10 and D-11 (dataset references), D-16 and D-17 (only for qualitative difficulty statements, since no numbers were verified), D-4 (only if the Attention U-Net name must be credited).
- Comparisons across papers are unsafe because protocols differ:
  - folds: 3-fold, 5-fold, 7-fold or a single split;
  - input size: 128, 224 or 256 px;
  - post-processing: CRF in D-15 only;
  - pretraining: ImageNet in D-15, from scratch in D-12, D-13 and D-14.

### Gaps
- **Unverified / excluded (not in the main list):**
  - *Badawy et al. (2021), PLOS ONE 16(5), e0251899, DOI 10.1371/journal.pone.0251899.* Metadata verified via Crossref. It compares 8 CNNs (FCN-AlexNet, U-Net, SegNet-VGG16/19, DeepLabV3+ with ResNet18/50/MobileNet-V2/Xception) on 400 BUSI images (128×128) with fuzzy preprocessing. Per-model numbers are only in tables I could not read. The train/test split is not reported, and the models are said to be "taken from Gomez-Flores and Pereira". The abstract gives only averages over the 8 models (mean IoU 78.70% with vs 49.61% without fuzzy preprocessing, batch mode). Excluded as evidence for U-Net vs DeepLabV3+ because the protocol is unclear.
  - *Xian et al. (2018), "Automatic breast ultrasound image segmentation: A survey", Pattern Recognition 79, 340–355, DOI 10.1016/j.patcog.2018.02.012.* Metadata verified (Crossref 273 / OpenAlex 310 citations), but I read no content (no abstract in OpenAlex). It is mostly a classical-methods survey. It could serve as a general difficulty citation once someone reads it.
  - *Yap et al. (2020), Artificial Intelligence in Medicine 107, 101880, DOI 10.1016/j.artmed.2020.101880.* Metadata verified only, and it is a detection/localisation study. Not used.
- Not done (budget): exact Dice/IoU for SMU-Net (D-16) and AAU-Net (D-17), and the published-version tables for D-12, D-14 and D-15 (I used arXiv versions).

---

## Q1. What Dice/IoU do strong methods achieve on BUSI and on UDIAT Dataset B, and under what protocol?

### Takeaway
- **BUSI** (lesion images only): verified Dice is about 73% for U-Net, 77% for DeepLabV3+ and 82% for the purpose-built GG-Net (3-fold CV, D-15). Adding normal images drops all methods to roughly 52–64% Dice.
- **Dataset B:** verified Dice is about 0.75–0.80 for the best methods (STAN 0.782 with 5-fold CV; Attention U-Net + focal Tversky loss 0.804 on 40 test images; SK-U-Net 0.780 trained on another center's data). Plain U-Net trained from scratch falls between 0.547 and 0.745, depending on the setup.

### Cited Findings
- **BUSI, normal images excluded, 3-fold CV** (CRF post-processing applied to every method): U-Net Dice 73.3 ± 1.7 / Jaccard 64.1 ± 1.8; DeepLabV3+ 77.2 ± 1.6 / 68.2 ± 1.8; FPN 80.4 / 72.2; GG-Net 82.1 ± 1.1 / 73.8 ± 1.1 (Table 5) — [Xue et al., 2021 (arXiv)](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **BUSI with normal images included:** Dice U-Net 58.8, DeepLabV3+ 62.1, GG-Net 64.1 (Table 6). Every method gets worse when normal cases are added to training and testing — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **SK-U-Net on BUSI** (630 images, multi-mass images removed), trained on UCSD data, no fine-tuning: mean Dice 0.646. After fine-tuning: 0.709 (Table 2) — [Byra et al., 2020 (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8545275/)
- **Dataset B, 5-fold CV, 256×256** (Table 1): DSC/JI for U-Net 0.745 / 0.653, SegNet 0.708 / 0.595, FCN-AlexNet 0.610 / 0.469, STAN 0.782 / 0.695 — [Shareef et al., 2020 (arXiv)](https://arxiv.org/abs/2002.01034)
- **Dataset B, 75/25 split, 128×128, no augmentation or pretraining** (Table 1): U-Net + Dice loss 0.547 ± 0.04; improved Attention U-Net + focal Tversky loss 0.804 ± 0.024 — [Abraham & Khan, 2019 (arXiv)](https://arxiv.org/abs/1810.07842)
- **Dataset B as an external test set** (SK-U-Net trained on UCSD data): Dice 0.780, or 0.791 after fine-tuning (Table 2) — [Byra et al., 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8545275/)
- **Multi-scanner BUSIS benchmark, 5-fold CV:** U-Net DSC 0.897, STAN 0.912 (Table 1) — [Shareef et al., 2020](https://arxiv.org/abs/2002.01034)
- **Private multi-system dataset** (632 images / 200 patients, 7-fold CV): U-Net 78.0, DeepLabV3+ 81.5, GG-Net 87.1 Dice (Table 4) — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)

### Inferences
- On BUSI, a U-Net-family Dice of about 0.73–0.77 is a realistic baseline range for an unmodified architecture. Our BUS-BRA results for U-Net and DeepLabV3+ with ImageNet-pretrained ResNet encoders can be discussed against this range, but not ranked against it, because the datasets, folds and post-processing differ.
- U-Net's Dataset B score varies from 0.547 to 0.745 across papers. That spread is mostly about protocol (input size, augmentation, loss, from-scratch training). It supports our choice to report mean ± std over official folds and to fix the protocol across architectures.

### Gaps
- No verified Dice/IoU for SMU-Net or AAU-Net (abstract only). These are among the more recent strong BUSI/Dataset-B methods.
- HD values in D-15 are in unstated units (probably pixels at the native resolution), and no study here reports HD95. I found no verified HD95 baseline for BUSI or Dataset B.

---

## Q2. Is there evidence on U-Net variants vs DeepLabV3+ for breast US?

### Takeaway
Yes, but only one verified head-to-head (GG-Net, D-15). There, with identical retraining and CRF, DeepLabV3+ beat plain U-Net on both datasets: Dice +3.9 points on BUSI and +3.5 points on the private dataset, with lower HD. UNet++ beat both on the private dataset but was clearly the worst on BUSI.

### Cited Findings
- **BUSI (Table 5):** DeepLabV3+ Dice 77.2 vs U-Net 73.3 vs UNet++ 66.0; HD 54.4 vs 65.2 vs 78.6 — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **Private dataset (Table 4):** DeepLabV3+ 81.5 vs U-Net 78.0 vs UNet++ 82.1 vs Attention-gated U-Net (AG-UNet) 82.8; HD 22.3 vs 25.1 vs 25.6 vs 24.1 — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **BUSI with normal images (Table 6):** DeepLabV3+ 62.1 vs U-Net 58.8 vs UNet++ 52.1 — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **Qualitative:** "U-Net, U-Net++, FPN, and DeeplabV3+ tend to neglect breast lesion details or wrongly classify non-lesion regions as breast lesions" — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **Attention U-Net variants:**
  - Adding attention gates alone did not help on Dataset B (Attention U-Net + Dice loss 0.615 vs U-Net 0.547, both weak), while multi-scale input plus focal Tversky loss raised Dice to 0.804. The authors suggest small-lesion features "are easily lost when class imbalance is high" — [Abraham & Khan, 2019](https://arxiv.org/abs/1810.07842)
  - The selective-kernel U-Net improved internal-test Dice over U-Net, 0.826 vs 0.778 — [Byra et al., 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8545275/)
- **Attention gates in general:** they improve base architectures on CT without much extra computation — [Schlemper et al., 2019](https://api.openalex.org/works/doi:10.1016/j.media.2019.01.012)
- **UNet++ in general:** it consistently beat U-Net on six non-US datasets — [Zhou et al., 2020](https://api.openalex.org/works/doi:10.1109/TMI.2019.2959609); contradicted on breast US/BUSI by [Xue et al., 2021, Table 5](https://ar5iv.labs.arxiv.org/html/2104.01896)

### Inferences
- The one verified comparison favours DeepLabV3+ over plain U-Net by about 3–4 Dice points on breast US. That gives a testable hypothesis for BUS-BRA.
- The comparison is confounded:
  - GG-Net used each method's public code, so backbone, pretraining and input size probably differ between U-Net and DeepLabV3+.
  - Our design (same ImageNet ResNet encoder for both, same input, same folds) is a cleaner test of decoder design and multi-scale context (ASPP vs skip-connection decoder).
- Gains from architecture variants on breast US are dataset-dependent: UNet++ is best on one dataset and worst on another. This supports reporting fold-level variance rather than a single ranking.

### Gaps
- I found no verified, peer-reviewed breast-US study that compares U-Net and DeepLabV3+ **with the same pretrained encoder** under a declared protocol. Badawy et al. (2021) compares DeepLabV3+ variants with U-Net but has unclear protocol and unreadable per-model numbers (see Q0 Gaps).
- The DeepLabV3+ backbone used by GG-Net was not identified in what I read.

---

## Q3. What are the known difficulties of breast US segmentation?

### Takeaway
Papers consistently cite these difficulties:
- speckle and noise;
- low contrast and blurry or ambiguous boundaries;
- intensity inhomogeneity and lesion-to-background intensity similarity;
- posterior acoustic shadowing;
- large variation in size, shape and position (small lesions especially);
- class imbalance (lesion pixels are a small fraction of the image);
- device or center shift, with clear Dice drops on external data.

### Cited Findings
- **Speckle, blur, inhomogeneity, shadows (GG-Net):** "inherent speckle artifacts, blurry breast lesion boundaries, and inhomogeneous intensity distributions inside the breast lesion regions" (Abstract). The introduction adds "speckle artifacts, low contrast, shadows, blurry boundaries, and the variance in lesion shapes" — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **Image quality differs between datasets:** GG-Net attributes its better private-dataset results (vs BUSI) to "the ultrasound image quality in our dataset is better than that in BUSI" — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **Byra et al., 2020:**
  - Named difficulties: "relatively low US image contrast, speckle noise and large variations in breast mass sizes and shapes".
  - Failure cases involve "indistinct margins and posterior acoustic shadowing" (Fig. 6).
  - Possible scanner effect: "US image reconstruction method might have impact on breast mass segmentation".
  - Source: [Byra et al., 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8545275/)
- **Cross-center drop:** SK-U-Net Dice falls from 0.826 (internal) to 0.646–0.780 on three external datasets. Fine-tuning recovers about 6% — [Byra et al., 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8545275/)
- **Small lesions:** on Dataset B tumors with a longest axis under 120 px, U-Net Dice drops from 0.745 to 0.681 and FPR rises from 0.406 to 0.682. STAN reduces but does not remove this drop (0.782 → 0.759) (Tables 1–2) — [Shareef et al., 2020](https://arxiv.org/abs/2002.01034)
- **Class imbalance:** lesions occupy only 4.84% of image area in BUS 2017 Dataset B — [Abraham & Khan, 2019](https://arxiv.org/abs/1810.07842)
- **Intensity similarity and morphology (SMU-Net):** "intensity similarity between the surrounding tissues… and lesion regions", "low-contrast appearance and blurry boundary", "significant shape and position variation of lesions" — [Ning et al., 2022 (abstract)](https://api.openalex.org/works/doi:10.1109/TMI.2021.3116087)
- **Malignant tumors (AAU-Net):** "similar intensity distributions, variable tumor morphologies and blurred boundaries… especially for malignant tumors with irregular shapes" — [Chen et al., 2023 (abstract)](https://api.openalex.org/works/doi:10.1109/TMI.2022.3226268)
- **Noise and weak boundaries (RDAU-NET):** "high noise, low contrast and weak boundary of ultrasound images" — [Zhuang et al., 2019](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0221535)
- **Normal images:** including lesion-free normal images lowers Dice for all methods on BUSI by about 14–18 points (Table 5 vs Table 6) — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)

### Inferences
- **Posterior shadowing as a failure mode** (Byra) is consistent with our rule against vertical flips. Shadowing is direction-dependent and both diagnostic and confusing for segmentation. This is a reasoned link, not a claim made by these papers.
- **BUS-BRA's multiple scanners** make device variability (Byra; STAN's multi-scanner BUSIS) a relevant discussion point for fold-to-fold variance.
- **HD95 over plain HD:** sensitivity to small lesions and outliers supports reporting HD95 alongside Dice and IoU. [Taha & Hanbury, 2015](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4533825/fullTextXML) state that HD "is generally sensitive to outliers" and recommend the quantile method.

### Gaps
- I did not verify a dedicated physics or review source on speckle and shadowing in breast US (the Xian et al. 2018 survey was metadata-verified only).

---

## Q4. Which application studies use patient-level splits?

### Takeaway
None of the verified application studies explicitly states a patient-level split. Most report image-level or unspecified splits. Two have patient-disjointness only by construction: Dataset B has one image per woman, and Byra's test sets are external. Our use of BUS-BRA's official patient-level folds is therefore a methodological strength worth stating.

### Cited Findings
- **GG-Net (D-15):** the private dataset has 632 images from 200 patients (about 3 images per patient) with 7-fold CV, and BUSI (described as 780 images from 600 patients) has 3-fold CV. Neither describes assigning folds by patient — **not stated** — [Xue et al., 2021](https://ar5iv.labs.arxiv.org/html/2104.01896)
- **SK-U-Net (D-13):** "divided into training, validation and test sets with a 632/100/150 split", with no patient grouping described — **not stated** internally. The external datasets are inherently patient-disjoint — [Byra et al., 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8545275/)
- **STAN (D-14):** "We employ 5-fold cross-validation" with no unit of splitting given — **not stated** — [Shareef et al., 2020](https://arxiv.org/abs/2002.01034)
- **Abraham & Khan (D-12):** 75-25 split of Dataset B, whose 163 images are "from different women" — **not stated**, but de facto patient-disjoint if that description holds — [Abraham & Khan, 2019](https://arxiv.org/abs/1810.07842)
- **RDAU-NET (D-18):** single 730/127/205 split, patient counts not reported — **no** (image-level as described) — [Zhuang et al., 2019](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0221535)
- **SMU-Net, AAU-Net (D-16, D-17):** **unknown** (abstract only).

### Inferences
- **GG-Net leakage risk:** with about 3 images per patient in the private dataset (and about 1.3 per patient in BUSI if 780/600 is right), image-level CV could put images of the same patient in both training and test. That may inflate reported Dice. This is a plausible risk, not a demonstrated one.
- **BUSI patient IDs:** I found no primary statement that BUSI distributes per-image patient IDs, so patient-level splitting of BUSI may be infeasible. This is an inference; check the BUSI data paper's full text before stating it.

### Gaps
- I did not read the BUSI data paper's full text, which leaves open (a) whether the "600 patients" figure appears there and (b) whether patient IDs are released.
- Full-text protocols of SMU-Net and AAU-Net were not read.
