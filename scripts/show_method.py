"""Draw what a method measures: endplate lines and angle on the mask or the MRI, saved as a PNG.

Examples:
    python scripts/show_method.py --method baseline                       # 8 random tuning cases
    python scripts/show_method.py --method baseline --worst 8             # largest errors on tuning
    python scripts/show_method.py --method baseline --best 8              # smallest errors on tuning
    python scripts/show_method.py --method baseline --names T1_0001_S8.png T1_0007_S8.png
    python scripts/show_method.py --method baseline --background mri      # MRI instead of the bare mask
"""

import argparse
import ast
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402

from lordosis.data import list_cases  # noqa: E402
from lordosis.evaluate import run  # noqa: E402
from lordosis.viz import gallery  # noqa: E402

FIGURES = Path(__file__).resolve().parents[1] / "results" / "figures"


def parse_param(text):
    key, _, value = text.partition("=")
    try:
        return key, ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return key, value


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--method", required=True)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--worst", type=int, metavar="N", help="N cases with the largest error on tuning")
    choice.add_argument("--best", type=int, metavar="N", help="N cases with the smallest error on tuning")
    choice.add_argument("--random", type=int, metavar="N", default=8, help="N random tuning cases (default)")
    choice.add_argument("--names", nargs="+", help="these filenames")
    parser.add_argument("--background", choices=["mask", "mri"], default="mask")
    parser.add_argument("--param", action="append", default=[], type=parse_param, metavar="KEY=VALUE")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    params = dict(args.param)

    if args.worst or args.best:
        n = args.worst or args.best
        fig = gallery(args.method, run(args.method, "tuning", **params), n=n, worst=bool(args.worst),
                      background=args.background, **params)
        mode = f"worst{n}" if args.worst else f"best{n}"
    else:
        if args.names:
            names, mode = args.names, "selected"
        else:
            names = np.random.default_rng(0).choice(list_cases("tuning"), args.random, replace=False).tolist()
            mode = f"random{args.random}"
        fig = gallery(args.method, names=names, background=args.background, **params)

    out = args.out or FIGURES / f"{args.method}_{mode}_{args.background}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=110)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
