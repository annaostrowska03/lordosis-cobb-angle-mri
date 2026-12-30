"""Mendeley v2 lumbar spine dataset: images, masks, reference angles and the tuning/test split."""

from functools import cache
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from lordosis.types import Case

REPO = Path(__file__).resolve().parents[2]
DATASET = REPO / "data" / "k3b363f3vz-2" / "extracted" / (
    "Composite Dataset of Lumbar Spine Mid-Sagittal Images with Annotations "
    "and Clinically Relevant Spinal Measurements"
)
IMAGES = DATASET / "1. Images"
MASKS = DATASET / "2. Ground Truth Labels"
MEASUREMENTS = DATASET / "Spinal Measurements.xlsx"
SPLIT = REPO / "results" / "split.csv"

LABELS = {"L1": 1, "L2": 2, "L3": 3, "L4": 4, "L5": 5, "S1": 6}
"""Mask values, numbered from the top. Checked on all 514 masks."""

REFERENCE_COLUMN = "LumbarLordoticAngle"
"""L1–S1 lordosis angle in degrees, computed by the dataset authors from the manual masks."""


def _require_dataset():
    if not MASKS.is_dir():
        raise FileNotFoundError("Run python scripts/download_dataset.py from the repository root.")


@cache
def load_measurements() -> pd.DataFrame:
    """All published measurements, indexed by PNG filename.

    The workbook has no filename column. Its rows follow the sorted filenames:
    the one row without an angle is the one mask without L1 (T1_0230_S5.png),
    and L1 heights measured on the masks correlate best with column L1_Ant at
    no offset.
    """
    _require_dataset()
    names = sorted(path.name for path in MASKS.glob("*.png"))
    table = pd.read_excel(MEASUREMENTS, engine="openpyxl")
    if len(table) != len(names):
        raise ValueError(f"{len(table)} measurement rows for {len(names)} masks.")
    table.index = pd.Index(names, name="name")
    return table


def all_cases() -> list[str]:
    """Filenames that have a reference angle (513 of 514)."""
    reference = load_measurements()[REFERENCE_COLUMN]
    return reference.index[reference.notna()].tolist()


def list_cases(split: str) -> list[str]:
    """Filenames in split "tuning", "test" or "all"."""
    if split == "all":
        return all_cases()
    if split not in ("tuning", "test"):
        raise ValueError(f"Unknown split {split!r}: use 'tuning', 'test' or 'all'.")
    table = pd.read_csv(SPLIT)
    return table.loc[table["split"] == split, "name"].tolist()


def load_case(name: str) -> Case:
    _require_dataset()
    image = cv2.imread(str(IMAGES / name), cv2.IMREAD_GRAYSCALE)
    mask = cv2.imread(str(MASKS / name), cv2.IMREAD_UNCHANGED)
    if image is None or mask is None:
        raise FileNotFoundError(name)
    return Case(
        name=name,
        image=image,
        mask=mask,
        lla_ref=float(load_measurements().loc[name, REFERENCE_COLUMN]),
    )


def vertebra(mask: np.ndarray, label: str) -> np.ndarray:
    """Binary uint8 mask (0/255) of one vertebra, ready for OpenCV."""
    return np.where(mask == LABELS[label], 255, 0).astype(np.uint8)


def centroid(mask: np.ndarray, label: str) -> np.ndarray | None:
    """(x, y) centroid of one vertebra, or None if it is not in the mask."""
    ys, xs = np.nonzero(mask == LABELS[label])
    return np.array([xs.mean(), ys.mean()]) if len(xs) else None


def cranial_direction(mask: np.ndarray, label: str) -> np.ndarray | None:
    """Unit (x, y) vector pointing from this vertebra towards the head, along the local spine axis.

    Taken from the centroid of the neighbouring vertebra: towards the one above,
    or away from the one below for L1. The superior endplate is the side of the
    vertebra facing this way. Image "up" is not enough: S1 is often tilted by more
    than 45 degrees.
    """
    order = list(LABELS)
    i = order.index(label)
    here = centroid(mask, label)
    if here is None:
        return None
    if i > 0 and (above := centroid(mask, order[i - 1])) is not None:
        axis = above - here
    elif i + 1 < len(order) and (below := centroid(mask, order[i + 1])) is not None:
        axis = here - below
    else:
        return None
    return axis / np.linalg.norm(axis)
