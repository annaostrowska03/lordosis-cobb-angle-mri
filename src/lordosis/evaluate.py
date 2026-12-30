"""Run a method over a split and compare it with the reference angles."""

import numpy as np
import pandas as pd

from lordosis.data import list_cases, load_case
from lordosis.methods import get_method


def run(method: str, split: str, **params) -> pd.DataFrame:
    """One row per case: reference, measured angle, signed error and failure reason.

    A method should return Measurement.failure() rather than raise. If it raises
    anyway, the case counts as a failure and the exception goes to the failure column.
    """
    measure = get_method(method)
    rows = []
    for name in list_cases(split):
        case = load_case(name)
        try:
            result = measure(case.mask, **params)
            angle, failure = result.angle_deg, result.debug.get("failure")
        except Exception as error:
            angle, failure = None, f"exception: {type(error).__name__}: {error}"
        rows.append({
            "name": name,
            "lla_ref": case.lla_ref,
            "angle": angle,
            "error": None if angle is None else angle - case.lla_ref,
            "failure": failure if angle is None else None,
        })
    return pd.DataFrame(rows).astype({"angle": float, "error": float})


def summarize(results: pd.DataFrame) -> dict:
    """MAE, bias (mean signed error) and related metrics, over cases that did not fail."""
    ok = results.dropna(subset=["error"])
    error = ok["error"]
    return {
        "cases": len(results),
        "failures": len(results) - len(ok),
        "mae": error.abs().mean(),
        "bias": error.mean(),
        "sd": error.std(),
        "r": ok["angle"].corr(ok["lla_ref"]) if len(ok) > 1 else np.nan,
        "within_2deg": (error.abs() < 2).mean(),
        "within_5deg": (error.abs() < 5).mean(),
    }
