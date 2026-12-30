"""Write the fixed tuning/test split to results/split.csv.

Run once; the file is committed. Rerunning with the same seed reproduces it.
The split is stratified by reference angle, so both parts cover the same range.
"""

import argparse

import numpy as np
import pandas as pd

from lordosis.data import REFERENCE_COLUMN, SPLIT, all_cases, load_measurements


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test-fraction", type=float, default=0.3)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    names = all_cases()
    reference = load_measurements().loc[names, REFERENCE_COLUMN]
    bins = pd.qcut(reference, q=5, labels=False)
    rng = np.random.default_rng(args.seed)

    split = pd.Series("tuning", index=reference.index, name="split")
    for _, group in reference.groupby(bins):
        chosen = rng.choice(group.index, size=round(len(group) * args.test_fraction), replace=False)
        split[chosen] = "test"

    SPLIT.parent.mkdir(exist_ok=True)
    split.rename_axis("name").reset_index().to_csv(SPLIT, index=False)
    print(split.value_counts().to_string())
    print(f"Written to {SPLIT}")


if __name__ == "__main__":
    main()
