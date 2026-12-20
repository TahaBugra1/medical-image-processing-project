"""Train and evaluate one segmentation fold.

Usage:
    python -m busbra.train --config configs/seg_unet.yaml --fold 1 [--trial] [--device cuda]

Model selection uses validation Dice only (computed at the original image
size). The test fold is predicted once with the best weights; in ``--trial``
mode it is not touched at all (CLAUDE.md rule 3).
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd
import segmentation_models_pytorch as smp
import torch
import yaml
from torch.utils.data import DataLoader, get_worker_info

from busbra.data.artifacts import save_prediction_masks
from busbra.data.dataset import BUSBRADataset
from busbra.data.meta import load_metadata, read_mask
from busbra.data.splits import make_fold_split
from busbra.data.transforms import build_transforms
from busbra.experiment import OUTPUTS_DIR, _json_safe, create_run, save_run_results
from busbra.models.segmentation import build_loss, build_segmentation_model, param_groups
from busbra.paths import PROCESSED_DIR, data_root
from busbra.preprocessing.cache import require_preprocessed
from busbra.segmentation import evaluate_images


def build_scheduler(
    optimizer: torch.optim.Optimizer,
    warmup_epochs: int,
    epochs: int,
    steps_per_epoch: int,
) -> torch.optim.lr_scheduler.LambdaLR:
    """Per-step schedule: linear warmup 0 -> 1, then cosine 1 -> 0."""
    warmup = max(0, warmup_epochs * steps_per_epoch)
    total = max(warmup + 1, epochs * steps_per_epoch)

    def factor(step: int) -> float:
        if step < warmup:
            return step / warmup
        progress = min(1.0, (step - warmup) / (total - warmup))
        return 0.5 * (1.0 + math.cos(math.pi * progress))

    return torch.optim.lr_scheduler.LambdaLR(optimizer, factor)


def reseed_transform(dataset: BUSBRADataset, seed: int) -> None:
    """Give a dataset copy its own augmentation RNG (Albumentations keeps one per Compose)."""
    transform = getattr(dataset, "transform", None)
    if transform is not None and hasattr(transform, "set_random_seed"):
        transform.set_random_seed(seed)


def _worker_init(worker_id: int) -> None:
    # Every DataLoader worker receives a pickled copy of the same Compose RNG state;
    # torch's per-worker seed differs per worker and per epoch and follows the
    # loader's seeded generator, so augmentation stays distinct and reproducible.
    info = get_worker_info()
    reseed_transform(info.dataset, torch.initial_seed() % 2**32)


def _loader(
    frame: pd.DataFrame,
    root: Path,
    cfg: Mapping[str, Any],
    *,
    train: bool,
    seed: int,
    device: str,
    processed_root: Path,
) -> DataLoader:
    train_cfg = cfg["train"]
    workers = int(train_cfg.get("num_workers", 0))
    dataset = BUSBRADataset(
        frame, root, transform=build_transforms(cfg, train=train, seed=seed), channels=3,
        preprocessing=cfg["data"].get("preprocessing") or "none", processed_root=processed_root,
    )
    return DataLoader(
        dataset,
        batch_size=int(train_cfg["batch_size"]),
        shuffle=train,
        drop_last=train,  # DeepLabV3+ ASPP BatchNorm fails on a batch of one
        num_workers=workers,
        persistent_workers=workers > 0,
        worker_init_fn=_worker_init if workers > 0 else None,
        generator=torch.Generator().manual_seed(seed),
        pin_memory=device == "cuda",
    )


def _predict(model: torch.nn.Module, loader: DataLoader, device: str, use_amp: bool) -> dict[str, np.ndarray]:
    model.eval()
    probs: dict[str, np.ndarray] = {}
    with torch.no_grad():
        for batch in loader:
            with torch.autocast(device_type=device, enabled=use_amp):
                logits = model(batch["image"].to(device, non_blocking=True))
            out = torch.sigmoid(logits.float())[:, 0].cpu().numpy()
            for image_id, prob in zip(batch["ID"], out):
                probs[image_id] = prob
    return probs


def _train_epoch(model, loader, loss_fn, optimizer, scheduler, scaler, device, use_amp) -> float:
    model.train()
    total, count = 0.0, 0
    for batch in loader:
        images = batch["image"].to(device, non_blocking=True)
        masks = batch["mask"].to(device, non_blocking=True)
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type=device, enabled=use_amp):
            logits = model(images)
        loss = loss_fn(logits.float(), masks)
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        scheduler.step()
        total += float(loss.detach()) * len(images)
        count += len(images)
    return total / max(count, 1)


def _truths(frame: pd.DataFrame, root: Path) -> dict[str, np.ndarray]:
    return {image_id: read_mask(root, image_id) for image_id in frame["ID"]}


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.write_text(
        json.dumps(_json_safe(payload), indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )


def run_fold(
    cfg: dict,
    fold: int,
    *,
    trial: bool = False,
    root: Path | None = None,
    metadata: pd.DataFrame | None = None,
    output_root: Path = OUTPUTS_DIR,
    processed_root: Path | None = None,
    device: str | None = None,
) -> Path:
    """Train on the training folds, select on validation Dice, evaluate the test fold once."""
    if (cfg.get("eval") or {}).get("tta_hflip", False):
        raise ValueError("eval.tta_hflip is not implemented; set it to false.")
    experiment = cfg["experiment"] + ("_trial" if trial else "")
    processed_root = Path(processed_root) if processed_root is not None else PROCESSED_DIR
    require_preprocessed(cfg["data"].get("preprocessing") or "none", processed_root)
    mask_dir = processed_root / "pred_masks" / experiment / f"fold_{fold}"
    if not trial and mask_dir.exists():
        # Fail before hours of training, not at the final write.
        raise FileExistsError(f"Prediction masks already exist: {mask_dir}")

    root = Path(root) if root is not None else data_root()
    metadata = metadata if metadata is not None else load_metadata(root)
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    seed = int(cfg.get("seed", 42))
    train_cfg, eval_cfg = cfg["train"], cfg.get("eval") or {}
    size = int(cfg["data"]["image_size"])
    threshold = float(eval_cfg.get("threshold", 0.5))
    keep_largest = bool(eval_cfg.get("keep_largest_component", True))
    use_amp = bool(train_cfg.get("amp", False)) and device == "cuda"

    run_dir = create_run(experiment, fold, cfg, seed, output_root=output_root)
    split = make_fold_split(
        metadata, fold, val_fraction=float(cfg["data"].get("val_fraction", 0.15)), seed=seed
    )
    train_loader = _loader(split.train, root, cfg, train=True, seed=seed, device=device, processed_root=processed_root)
    val_loader = _loader(split.validation, root, cfg, train=False, seed=seed, device=device, processed_root=processed_root)
    val_truths = _truths(split.validation, root)

    model = build_segmentation_model(cfg["model"]).to(device)
    loss_fn = build_loss(cfg["loss"])
    optimizer = torch.optim.AdamW(
        param_groups(model, float(train_cfg["lr_encoder"]), float(train_cfg["lr_decoder"])),
        weight_decay=float(train_cfg["weight_decay"]),
    )
    epochs = int(train_cfg["epochs"])
    scheduler = build_scheduler(optimizer, int(train_cfg["warmup_epochs"]), epochs, len(train_loader))
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)
    patience = int(train_cfg["early_stopping_patience"])

    history, best_state, best_dice, best_epoch, stale = [], None, -math.inf, 0, 0
    started = time.perf_counter()
    for epoch in range(1, epochs + 1):
        epoch_start = time.perf_counter()
        train_loss = _train_epoch(model, train_loader, loss_fn, optimizer, scheduler, scaler, device, use_amp)
        val_probs = _predict(model, val_loader, device, use_amp)
        _, val_summary, _ = evaluate_images(
            val_probs, val_truths, size, threshold, keep_largest, compute_hd95=False
        )
        val_dice = val_summary["dice"]
        history.append(
            {
                "epoch": epoch,
                "train_loss": train_loss,
                "val_dice": val_dice,
                "lr_encoder": optimizer.param_groups[0]["lr"],
                "lr_decoder": optimizer.param_groups[1]["lr"],
                "seconds": time.perf_counter() - epoch_start,
            }
        )
        print(f"[{experiment} f{fold}] epoch {epoch}/{epochs} loss={train_loss:.4f} val_dice={val_dice:.4f}", flush=True)
        if val_dice > best_dice:
            best_dice, best_epoch, stale = val_dice, epoch, 0
            # Kept in memory: rewriting a ~100 MB file every epoch inside OneDrive invites lock errors.
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            stale += 1
            if stale >= patience:
                break
    train_seconds = time.perf_counter() - started

    pd.DataFrame(history).to_csv(run_dir / "history.csv", index=False)
    torch.save({"state_dict": best_state, "epoch": best_epoch, "val_dice": best_dice}, run_dir / "best.pt")
    summary = {
        "best_epoch": best_epoch,
        "best_val_dice": best_dice,
        "n_train": len(split.train),
        "n_val": len(split.validation),
        "train_seconds": train_seconds,
        "smp_version": smp.__version__,
        "gpu": torch.cuda.get_device_name(0) if device == "cuda" else "cpu",
        "data_root": str(root),
    }
    if trial:
        _write_json(run_dir / "metrics.json", summary)
        return run_dir

    model.load_state_dict(best_state)
    test_loader = _loader(split.test, root, cfg, train=False, seed=seed, device=device, processed_root=processed_root)
    test_probs = _predict(model, test_loader, device, use_amp)
    rows, test_summary, masks = evaluate_images(
        test_probs, _truths(split.test, root), size, threshold, keep_largest, compute_hd95=True
    )
    labels = split.test.set_index("ID")["label"]
    rows.insert(1, "fold", fold)
    rows.insert(2, "label", rows["ID"].map(labels).astype(int))
    # Masks first: metrics.json is what marks a fold as finished.
    save_prediction_masks(masks, experiment=experiment, fold=fold, root=processed_root)
    save_run_results(run_dir, {**test_summary, **summary, "n_test": len(split.test)}, rows)
    return run_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Train and evaluate one segmentation fold.")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--fold", type=int, required=True)
    parser.add_argument("--trial", action="store_true", help="validation only; test fold untouched")
    parser.add_argument("--device", choices=["cpu", "cuda"], default=None)
    args = parser.parse_args(argv)
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    run_dir = run_fold(copy.deepcopy(cfg), args.fold, trial=args.trial, device=args.device)
    print(f"Run finished: {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
