"""PyTorch dataset for BUS-BRA images, masks, and patient labels."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Mapping

import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset

from busbra.data.meta import read_image, read_mask
from busbra.paths import PROCESSED_DIR, data_root
from busbra.preprocessing.cache import method_steps, read_preprocessed


class BUSBRADataset(Dataset):
    """Load image-level rows while retaining patient IDs for grouped evaluation.

    ``transform`` follows the Albumentations convention: it receives ``image``
    and, when ``load_mask`` is true, ``mask``; it must return a mapping with the
    corresponding transformed arrays or tensors. Image tensors are float32 in
    ``C x H x W`` format, normalized to [0, 1] for the default uint8 input.
    """

    def __init__(
        self,
        metadata: pd.DataFrame,
        root: Path | None = None,
        *,
        transform: Callable[..., Mapping[str, Any]] | None = None,
        load_mask: bool = True,
        channels: int = 1,
        preprocessing: str = "none",
        processed_root: Path | None = None,
    ) -> None:
        required = {"ID", "patient_id", "label"}
        missing = required - set(metadata.columns)
        if missing:
            raise ValueError(f"Metadata is missing required columns: {sorted(missing)}")
        if metadata.empty:
            raise ValueError("Metadata must contain at least one image.")
        if metadata[list(required)].isna().any().any():
            raise ValueError("Metadata contains missing IDs, patient IDs, or labels.")
        if metadata["ID"].duplicated().any():
            raise ValueError("Metadata contains duplicate image IDs.")
        if channels not in (1, 3):
            raise ValueError("channels must be 1 or 3.")
        if preprocessing != "none":
            method_steps(preprocessing)  # unknown filter names fail here, not mid-epoch

        self.metadata = metadata.reset_index(drop=True)
        self.root = Path(root) if root is not None else data_root()
        self.transform = transform
        self.load_mask = load_mask
        self.channels = channels
        self.preprocessing = preprocessing
        self.processed_root = Path(processed_root) if processed_root is not None else PROCESSED_DIR

    def __len__(self) -> int:
        return len(self.metadata)

    def __getitem__(self, index: int) -> dict[str, Any]:
        row = self.metadata.iloc[index]
        image_id = str(row["ID"])
        if self.preprocessing == "none":
            image = read_image(self.root, image_id)
        else:
            image = read_preprocessed(self.preprocessing, image_id, self.processed_root)
        mask = self._read_mask(row) if self.load_mask else None

        if self.transform is not None:
            transformed = (
                self.transform(image=image, mask=mask)
                if mask is not None
                else self.transform(image=image)
            )
            if not isinstance(transformed, Mapping) or "image" not in transformed:
                raise ValueError("transform must return a mapping containing 'image'.")
            image = transformed["image"]
            if mask is not None:
                if "mask" not in transformed:
                    raise ValueError("A mask transform must return the transformed 'mask'.")
                mask = transformed["mask"]

        image_tensor = self._image_tensor(image)
        if self.channels == 3 and image_tensor.shape[0] == 1:
            image_tensor = image_tensor.repeat(3, 1, 1)
        if image_tensor.shape[0] != self.channels:
            raise ValueError(
                f"Expected {self.channels} image channel(s), got {image_tensor.shape[0]}."
            )

        item: dict[str, Any] = {
            "image": image_tensor,
            "label": torch.tensor(int(row["label"]), dtype=torch.long),
            "ID": image_id,
            "patient_id": int(row["patient_id"]),
        }
        if mask is not None:
            mask_tensor = self._mask_tensor(mask)
            if mask_tensor.shape[0] != 1:
                raise ValueError(f"Expected a single-channel mask, got {mask_tensor.shape[0]}.")
            if image_tensor.shape[-2:] != mask_tensor.shape[-2:]:
                raise ValueError("Transformed image and mask must have matching spatial dimensions.")
            item["mask"] = mask_tensor
        return item

    def _read_mask(self, row: pd.Series) -> np.ndarray:
        """Hook: where the mask of ``row`` comes from (expert mask by default)."""
        return read_mask(self.root, str(row["ID"]))

    @staticmethod
    def _image_tensor(image: Any) -> torch.Tensor:
        if isinstance(image, torch.Tensor):
            tensor = image
            if tensor.ndim == 2:
                tensor = tensor.unsqueeze(0)
            elif tensor.ndim != 3:
                raise ValueError("Transformed image must have 2 or 3 dimensions.")
            tensor = tensor.to(dtype=torch.float32)
            if not image.is_floating_point():
                tensor = tensor / 255.0
            return tensor.contiguous()

        array = np.asarray(image)
        if array.ndim == 2:
            array = array[:, :, np.newaxis]
        if array.ndim != 3:
            raise ValueError("Transformed image must have HxW or HxWxC dimensions.")
        tensor = torch.from_numpy(np.array(array.transpose(2, 0, 1), copy=True, order="C"))
        if tensor.is_floating_point():
            return tensor.to(dtype=torch.float32).contiguous()
        return (tensor.to(dtype=torch.float32) / 255.0).contiguous()

    @staticmethod
    def _mask_tensor(mask: Any) -> torch.Tensor:
        if isinstance(mask, torch.Tensor):
            tensor = mask
            if tensor.ndim == 2:
                tensor = tensor.unsqueeze(0)
            elif tensor.ndim != 3:
                raise ValueError("Transformed mask must have 2 or 3 dimensions.")
            return tensor.to(dtype=torch.float32).contiguous()

        array = np.asarray(mask)
        if array.ndim == 2:
            array = array[np.newaxis, :, :]
        elif array.ndim == 3:
            array = array.transpose(2, 0, 1)
        else:
            raise ValueError("Transformed mask must have HxW or HxWxC dimensions.")
        return torch.from_numpy(np.array(array, copy=True, order="C")).to(dtype=torch.float32)
