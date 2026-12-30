"""Endplate lines and the angle between them."""

import numpy as np

from lordosis.types import Line


def line_angle_deg(l1_line: Line, s1_line: Line) -> float:
    """Acute angle between two lines in degrees, in [0, 90].

    The direction of each line (which point comes first) does not matter.
    """
    (ax, ay), (bx, by) = l1_line
    (cx, cy), (dx, dy) = s1_line
    u = np.array([bx - ax, by - ay], dtype=float)
    v = np.array([dx - cx, dy - cy], dtype=float)
    if not np.linalg.norm(u) or not np.linalg.norm(v):
        raise ValueError("A line needs two distinct points.")
    cross = u[0] * v[1] - u[1] * v[0]
    angle = np.degrees(np.arctan2(abs(cross), np.dot(u, v)))
    return float(min(angle, 180.0 - angle))


def fit_line(points: np.ndarray) -> Line:
    """Total least squares line through (x, y) points.

    Returns the projections of the two outermost points onto the fitted line,
    so the segment spans the input points.
    """
    points = np.asarray(points, dtype=float).reshape(-1, 2)
    if len(points) < 2:
        raise ValueError("A line needs at least two points.")
    centre = points.mean(axis=0)
    _, _, vt = np.linalg.svd(points - centre)
    direction = vt[0]
    t = (points - centre) @ direction
    start, end = centre + t.min() * direction, centre + t.max() * direction
    return (float(start[0]), float(start[1])), (float(end[0]), float(end[1]))
