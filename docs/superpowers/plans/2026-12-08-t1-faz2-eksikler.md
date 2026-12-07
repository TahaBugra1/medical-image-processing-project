# T1 — Faz 2 Eksikleri Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the four gaps in Rua's Faz 2 infrastructure and add CODEOWNERS + a CI test workflow.

**Architecture:** Small additive changes to `busbra.metrics` (HD95 NaN handling, Youden threshold), a new `busbra.data.transforms` module (letterbox / unletterbox / train-val augmentation built from config), one test fix, and two GitHub config files. Rua's existing API names stay unchanged.

**Tech Stack:** Python 3.12, numpy, scipy, scikit-learn 1.9, albumentations 2.0.8, opencv, pytest, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-08-t1-faz2-eksikler-design.md`

## Global Constraints

- No vertical flip anywhere (CLAUDE.md rule 6).
- Masks resized with nearest interpolation; masks stay binary {0,1} uint8.
- Metrics computed at original image size → predictions must be mapped back with `unletterbox`.
- Hyperparameters (augmentation values, image size) come from `configs/*.yaml`, not hard-coded at call sites; defaults in code only as fallback.
- HD95 in pixels.
- Thresholds chosen on validation only (CLAUDE.md rule 3) — documented in `youden_threshold` docstring.
- Claude does not commit or push; "Commit" steps = user runs them (one commit at the end is fine).

## Review Focus

1. Odd image sizes (e.g. 479×300, 268×579 — BUS-BRA ranges 240–579 × 268–478): letterbox must output exactly 256×256 and unletterbox must return the exact original H×W. → tested in Task 3 with two non-square odd shapes.
2. Pad region must never contain lesion pixels after augmentation; mask values must stay in {0,1} after Affine/rotate. → Task 3 asserts `set(np.unique(mask)) <= {0,1}` after train transform.
3. Youden with tied scores / perfect separation: must return a finite threshold within score range, not `inf` (sklearn's first ROC threshold is `inf`). → Task 2 test `test_youden_threshold_is_finite_on_perfect_separation`.
4. Batch where every prediction is empty → `hd95` NaN and `hd95_undefined == N`, no warnings-as-errors crash. → Task 1.
5. Config without an `augment:` section → defaults used, no KeyError. → Task 3.

---

### Task 1: HD95 NaN handling + environment-independent run test

**Files:**
- Modify: `src/busbra/metrics.py` (`segmentation_metrics`)
- Modify: `tests/test_metrics.py` (`test_segmentation_metrics_perfect_and_missed_masks` currently expects NaN — update)
- Modify: `tests/test_experiment.py:43`

**Interfaces:**
- Produces: `segmentation_metrics(...)` returns existing keys + `"hd95_undefined": int` (count of images whose HD95 is undefined). `"hd95"` = mean over defined images; NaN only if none defined.

- [ ] **Step 1: Update/write failing tests** in `tests/test_metrics.py`:
  - In `test_segmentation_metrics_perfect_and_missed_masks`: replace `math.isnan(result["hd95"])` with `result["hd95"] == 0` and `result["hd95_undefined"] == 1`.
  - New `test_segmentation_metrics_all_empty_predictions_hd95_nan`: truth two 8×8 masks with a 3×3 lesion each, prediction all zeros → `math.isnan(result["hd95"])`, `result["hd95_undefined"] == 2`, `result["dice"] == 0`.
  - `test_segmentation_metrics_empty_empty_masks_are_perfect`: add `result["hd95_undefined"] == 0`.
- [ ] **Step 2:** `pytest tests/test_metrics.py -q` → FAIL (KeyError `hd95_undefined` / assertion).
- [ ] **Step 3: Implement** in `segmentation_metrics`: `hd = np.asarray(hd95_scores)`; `defined = np.isfinite(hd)`; `hd95 = float(hd[defined].mean()) if defined.any() else math.nan`; add `"hd95_undefined": int((~defined).sum())`. Update docstring.
- [ ] **Step 4:** In `tests/test_experiment.py` replace `assert run["git_dirty"] is True` with `assert isinstance(run["git_dirty"], bool)`.
- [ ] **Step 5:** `pytest tests/test_metrics.py tests/test_experiment.py -q` → all PASS.

### Task 2: Youden threshold

**Files:**
- Modify: `src/busbra/metrics.py`
- Test: `tests/test_metrics.py`

**Interfaces:**
- Produces: `youden_threshold(y_true: Sequence[int] | np.ndarray, y_score: Sequence[float] | np.ndarray) -> float` in `busbra.metrics`. Predict positive when `score >= threshold`.

- [ ] **Step 1: Failing tests:**
  - `test_youden_threshold_picks_max_tpr_minus_fpr`: `y_true=[0,0,0,1,1,1,1]`, `y_score=[0.1,0.5,0.2,0.4,0.6,0.7,0.9]` → `youden_threshold(...) == pytest.approx(0.6)` (at 0.6: TPR=3/4, FPR=0 → J=0.75, unique maximum; at 0.4: J=0.667), and `classification_metrics(y_true, (np.array(y_score) >= t).astype(int))["specificity"] == 1`.
  - `test_youden_threshold_is_finite_on_perfect_separation`: `y_true=[0,0,1,1]`, `y_score=[0.1,0.2,0.8,0.9]` → result is finite and `0.2 < t <= 0.8`.
  - `test_youden_threshold_requires_both_classes`: `y_true=[1,1]` → `pytest.raises(ValueError)`.
- [ ] **Step 2:** run → FAIL (ImportError).
- [ ] **Step 3: Implement** with `sklearn.metrics.roc_curve(y_true, y_score)`; drop non-finite thresholds (sklearn prepends `inf`); return `thresholds[argmax(tpr - fpr)]` (first max). Validate 1-D, equal length, finite scores, both classes present (ValueError otherwise). Docstring: "call on validation predictions only".
- [ ] **Step 4:** `pytest tests/test_metrics.py -q` → PASS.

### Task 3: Letterbox, unletterbox and augmentation transforms

**Files:**
- Create: `src/busbra/data/transforms.py`
- Create: `tests/test_transforms.py`
- Modify: `configs/seg_unet.yaml` (add `augment:` block)
- Modify: `requirements.txt` (`albumentations>=2.0` — code uses v2 `fill`/`fill_mask`/`position` args)

**Interfaces:**
- Produces (all in `busbra.data.transforms`):
  - `DEFAULT_AUGMENT: dict` — `{"hflip_p": 0.5, "affine_p": 0.5, "scale": [0.9, 1.1], "rotate": [-10, 10], "translate": [-0.05, 0.05], "brightness_contrast_p": 0.5, "brightness": 0.2, "contrast": 0.2, "noise_p": 0.2}`
  - `letterbox(size: int = 256) -> A.Compose` — `LongestMaxSize(size, interpolation=cv2.INTER_LINEAR, mask_interpolation=cv2.INTER_NEAREST)` + `PadIfNeeded(size, size, position="center", border_mode=cv2.BORDER_CONSTANT, fill=0, fill_mask=0)`.
  - `build_transforms(cfg: Mapping, train: bool) -> A.Compose` — reads `cfg["data"]["image_size"]` (default 256) and `cfg.get("augment", {})` merged over `DEFAULT_AUGMENT`; train = letterbox + [HorizontalFlip, Affine(border_mode constant, fill 0, fill_mask 0), RandomBrightnessContrast, GaussNoise(light)]; eval = letterbox only. Compatible with `BUSBRADataset(transform=...)` (called as `t(image=..., mask=...)`).
  - `unletterbox(pred: np.ndarray, original_hw: tuple[int, int], size: int = 256) -> np.ndarray` — crop the centered pad region, resize to `original_hw` with `cv2.INTER_NEAREST`; works for binary masks and float probability maps (use INTER_LINEAR for float input).
  - Pad geometry helper must match Albumentations' centered padding exactly (scale = `size / max(h, w)`, new dims rounded as LongestMaxSize does; pad top = `(size - new_h) // 2`). Verify against the actual transform in a test rather than assuming.

- [ ] **Step 1: Failing tests** in `tests/test_transforms.py`:
  - `test_letterbox_outputs_square_and_binary_mask[(300,479),(579,268)]` (parametrized H×W): random uint8 image, mask with a rectangle → output image 256×256, mask 256×256, `set(np.unique(mask)) <= {0,1}`, mask sum > 0.
  - `test_unletterbox_restores_original_size_and_mask[(300,479),(579,268)]`: mask → letterbox → unletterbox → shape == original, Dice with original ≥ 0.95.
  - `test_train_transforms_have_no_vertical_flip`: `build_transforms({"data": {"image_size": 256}}, train=True)` — walk `.transforms` recursively; no `A.VerticalFlip`, no `A.Transpose`, no `A.RandomRotate90`.
  - `test_train_transform_keeps_mask_binary_and_size`: seed numpy/random, apply train transform 20× to a 300×479 sample → always 256×256 and mask ⊆ {0,1}.
  - `test_eval_transform_is_deterministic`: same input twice → identical output.
  - `test_build_transforms_without_augment_section_uses_defaults`: cfg without `augment` → no exception.
  - `test_augment_values_come_from_config`: cfg `{"augment": {"hflip_p": 0.0, "affine_p": 0.0, "brightness_contrast_p": 0.0, "noise_p": 0.0}}` → train output equals eval output for the same input.
- [ ] **Step 2:** `pytest tests/test_transforms.py -q` → FAIL (module missing).
- [ ] **Step 3: Implement** `src/busbra/data/transforms.py` per Interfaces.
- [ ] **Step 4:** Add to `configs/seg_unet.yaml` an `augment:` block mirroring `DEFAULT_AUGMENT` (comment: "dikey flip yok — CLAUDE.md kural 6"); bump `albumentations>=2.0` in `requirements.txt`.
- [ ] **Step 5:** `pytest -q` → all PASS.

### Task 4: CODEOWNERS + CI workflow

**Files:**
- Create: `.github/CODEOWNERS` → single line `* @TahaBugra1`
- Create: `.github/workflows/tests.yml`

- [ ] **Step 1:** Workflow: triggers `pull_request` and `push` to `main`; job `pytest` on `ubuntu-latest`; `actions/checkout@v4`, `actions/setup-python@v5` (python 3.12, pip cache); install `torch torchvision --index-url https://download.pytorch.org/whl/cpu`, then `pip install -r requirements.txt`, `pip install -e .`; run `pytest -q`. Data-dependent tests skip automatically (no `C:/data`).
- [ ] **Step 2:** Validate YAML parses: `python -c "import yaml; yaml.safe_load(open('.github/workflows/tests.yml'))"`.
- [ ] **Step 3:** Confirm data-dependent tests skip when data is absent: `BUSBRA_ROOT=/nonexistent pytest -q` → no failures (skips allowed).

### Task 5: Verify + hand off

- [ ] **Step 1:** `pytest -q` → all PASS; `git status` shows only planned files.
- [ ] **Step 2:** Update PLAN.md Faz 2 "Eksikler" items to `[x]` and T1 status.
- [ ] **Step 3:** Give the user one short commit message; user commits, pushes `taha/faz2-eksikler`, opens PR; after CI is green, user enables "Require status checks → pytest" in the ruleset.
