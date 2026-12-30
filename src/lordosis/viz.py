"""Draw a measurement on its MRI slice, alone or as a gallery of cases."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap

from lordosis.data import LABELS, load_case
from lordosis.methods import get_method
from lordosis.types import Case, Line, Measurement

MASK_COLOURS = ListedColormap(["none", *plt.get_cmap("tab10").colors[: len(LABELS)]])
LINE_COLOUR = "#ffd400"


def _extended(line: Line, factor: float = 1.6) -> np.ndarray:
    """The line segment scaled about its midpoint, so the angle is easy to see."""
    a, b = np.asarray(line, dtype=float)
    mid = (a + b) / 2
    return np.array([mid + (a - mid) * factor, mid + (b - mid) * factor])


def draw_measurement(case: Case, measurement: Measurement, ax=None, background: str = "mri",
                     mask_alpha: float = 0.3, title: str | None = None):
    """Both endplate lines and any debug['corners'] (an (N, 2) array of x, y).

    background="mri" draws the MRI with the mask overlaid; "mask" draws the coloured mask alone.
    """
    ax = ax or plt.gca()
    if background == "mask":
        ax.imshow(np.zeros_like(case.mask), cmap="gray", vmin=0, vmax=1)
        ax.imshow(case.mask, cmap=MASK_COLOURS, vmin=0, vmax=len(LABELS), interpolation="nearest")
        for label in LABELS:
            ys, xs = np.nonzero(case.mask == LABELS[label])
            if len(xs):
                ax.text(xs.mean(), ys.mean(), label, color="white", fontsize=7, ha="center", va="center")
    else:
        ax.imshow(case.image, cmap="gray")
        ax.imshow(case.mask, cmap=MASK_COLOURS, vmin=0, vmax=len(LABELS), alpha=mask_alpha, interpolation="nearest")
    for line in (measurement.l1_line, measurement.s1_line):
        if line is not None:
            xs, ys = _extended(line).T
            ax.plot(xs, ys, color=LINE_COLOUR, linewidth=1.5)
            ax.plot(*np.asarray(line).T, "o", color=LINE_COLOUR, markersize=3)
    corners = measurement.debug.get("corners")
    if corners is not None:
        ax.plot(*np.asarray(corners).reshape(-1, 2).T, "+", color="cyan", markersize=6)
    if title is None:
        got = "failed" if measurement.angle_deg is None else f"{measurement.angle_deg:.1f}°"
        title = f"{case.name}\n{got} vs ref {case.lla_ref:.1f}°"
    ax.set_title(title, fontsize=9)
    ax.set_axis_off()
    return ax


def gallery(method: str, results: pd.DataFrame | None = None, names: list[str] | None = None,
            n: int = 8, worst: bool = True, columns: int = 4, background: str = "mri", **params):
    """Redraw cases with the given method.

    Give names explicitly, or a results table from evaluate.run() / results/methods/*.csv:
    then the n cases with the largest absolute error are drawn (smallest if worst=False),
    failures first.
    """
    if names is None:
        if results is None:
            raise ValueError("Give names or results.")
        order = results.assign(key=results["error"].abs().fillna(np.inf))
        order = order.sort_values("key", ascending=not worst)
        names = order["name"].head(n).tolist()
    measure = get_method(method)
    rows = -(-len(names) // columns)
    fig, axes = plt.subplots(rows, columns, figsize=(3.2 * columns, 3.6 * rows), squeeze=False)
    for ax, name in zip(axes.flat, names):
        case = load_case(name)
        draw_measurement(case, measure(case.mask, **params), ax=ax, background=background)
    for ax in axes.flat[len(names):]:
        ax.set_axis_off()
    fig.suptitle(method + (f" {params}" if params else ""))
    fig.tight_layout()
    return fig
