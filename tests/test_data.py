"""Checks on the downloaded dataset; skipped when it has not been downloaded."""

import numpy as np
import pandas as pd
import pytest

from lordosis.data import LABELS, MASKS, SPLIT, all_cases, centroid, list_cases, load_case, load_measurements

pytestmark = pytest.mark.skipif(not MASKS.is_dir(), reason="run scripts/download_dataset.py first")


def test_measurement_rows_follow_sorted_filenames():
    table = load_measurements()
    assert len(table) == 514
    # The only row without an angle belongs to the only mask without L1.
    assert table.index[table["LumbarLordoticAngle"].isna()].tolist() == ["T1_0230_S5.png"]
    assert not (load_case("T1_0230_S5.png").mask == LABELS["L1"]).any()


def test_labels_run_from_top_to_bottom():
    case = load_case(all_cases()[0])
    ys = [centroid(case.mask, label)[1] for label in LABELS]
    assert ys == sorted(ys)
    assert set(np.unique(case.mask)) == {0, *LABELS.values()}


def test_split_is_disjoint_and_complete():
    tuning, test = set(list_cases("tuning")), set(list_cases("test"))
    assert not tuning & test
    assert tuning | test == set(all_cases())
    assert len(pd.read_csv(SPLIT)) == len(all_cases())
