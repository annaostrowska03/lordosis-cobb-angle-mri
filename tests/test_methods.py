"""Checks every method must pass, on synthetic masks with a known angle."""

import cv2
import numpy as np
import pytest

from lordosis.data import LABELS, cranial_direction
from lordosis.methods import get_method
from lordosis.types import Measurement

# Methods are added to this list as they are implemented.
METHODS = ["baseline"]


def synthetic_mask(s1_tilt_deg: float) -> np.ndarray:
    """Upright rectangles for L1..L5 and a rectangle tilted by s1_tilt_deg for S1.

    The superior endplate of S1 is then tilted by s1_tilt_deg against that of L1.
    """
    mask = np.zeros((320, 320), np.uint8)
    for i, label in enumerate(["L1", "L2", "L3", "L4", "L5"]):
        top = 30 + i * 42
        mask[top:top + 30, 130:170] = LABELS[label]
    rect = ((165, 270), (40, 24), s1_tilt_deg)
    cv2.fillPoly(mask, [cv2.boxPoints(rect).astype(np.int32)], LABELS["S1"])
    return mask


def test_cranial_direction_points_up_for_upright_spine():
    mask = synthetic_mask(0)
    assert cranial_direction(mask, "L1") @ (0, -1) > 0.99
    assert cranial_direction(mask, "S1") @ (0, -1) > 0.9


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("tilt", [0, 20, 40])
def test_method_recovers_known_angle(method, tilt):
    result = get_method(method)(synthetic_mask(-tilt))
    assert isinstance(result, Measurement)
    assert result.angle_deg == pytest.approx(tilt, abs=2)
    assert result.l1_line is not None and result.s1_line is not None


@pytest.mark.parametrize("method", METHODS)
def test_method_reports_failure_without_raising(method):
    mask = synthetic_mask(20)
    mask[mask == LABELS["L1"]] = 0
    result = get_method(method)(mask)
    assert result.angle_deg is None
    assert "failure" in result.debug
