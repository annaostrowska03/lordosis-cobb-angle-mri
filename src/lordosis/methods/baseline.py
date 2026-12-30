"""Baseline: the upper edge of the minimum-area rectangle around L1 and S1.

A deliberately simple reference point for the other methods, not a published method.
"""

import cv2
import numpy as np

from lordosis.data import cranial_direction, vertebra
from lordosis.geometry import line_angle_deg
from lordosis.types import Line, Measurement


def superior_edge(mask: np.ndarray, label: str) -> tuple[Line, np.ndarray] | None:
    """Superior edge of the min-area rectangle around the vertebra, and the rectangle's corners."""
    up = cranial_direction(mask, label)
    contours, _ = cv2.findContours(vertebra(mask, label), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if up is None or not contours:
        return None
    corners = cv2.boxPoints(cv2.minAreaRect(max(contours, key=cv2.contourArea)))
    edges = [(corners[i], corners[(i + 1) % 4]) for i in range(4)]
    centre = corners.mean(axis=0)

    def facing(edge):
        """Cosine between the edge's outward normal and the cranial direction."""
        normal = (edge[0] + edge[1]) / 2 - centre
        return normal @ up / np.linalg.norm(normal)

    top = max(edges, key=facing)
    line = tuple((float(x), float(y)) for x, y in top)
    return line, corners


def measure(mask: np.ndarray) -> Measurement:
    l1 = superior_edge(mask, "L1")
    s1 = superior_edge(mask, "S1")
    if l1 is None or s1 is None:
        return Measurement.failure("L1, S1 or a neighbour missing from mask")
    (l1_line, l1_box), (s1_line, s1_box) = l1, s1
    return Measurement(
        angle_deg=line_angle_deg(l1_line, s1_line),
        l1_line=l1_line,
        s1_line=s1_line,
        debug={"corners": np.vstack([l1_box, s1_box])},
    )
