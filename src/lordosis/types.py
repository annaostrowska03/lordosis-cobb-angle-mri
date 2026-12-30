"""Shared contract between the methods and the common code. Change only with the agreement of the whole team."""

from dataclasses import dataclass, field

import numpy as np

Point = tuple[float, float]
"""(x, y) in image pixels: x grows to the right, y grows downwards."""

Line = tuple[Point, Point]
"""Two points on an endplate line, e.g. its anterior and posterior corner."""


@dataclass
class Case:
    name: str
    """PNG filename, identical in the image and mask folders."""
    image: np.ndarray
    """MRI slice, 2D uint8."""
    mask: np.ndarray
    """2D label map with values from lordosis.data.LABELS (0 = background)."""
    lla_ref: float
    """Reference lumbar lordosis angle from the dataset, in degrees."""


@dataclass
class Measurement:
    angle_deg: float | None
    """Measured angle in degrees, or None when the method gives no result (a failure, never an exception)."""
    l1_line: Line | None = None
    """Superior endplate of L1."""
    s1_line: Line | None = None
    """Superior endplate of S1."""
    debug: dict = field(default_factory=dict)
    """Anything worth drawing: corners, contours, intermediate masks."""

    @classmethod
    def failure(cls, reason: str, **debug) -> "Measurement":
        return cls(angle_deg=None, debug={"failure": reason, **debug})
