"""Run one method over a split, save per-case results and print the metrics.

Examples:
    python scripts/run_method.py --method baseline
    python scripts/run_method.py --method mushtaq --param sigma=1.5 --param k=0.05
    python scripts/run_method.py --method kim --split test --final
"""

import argparse
import ast
from pathlib import Path

from lordosis.evaluate import run, summarize

RESULTS = Path(__file__).resolve().parents[1] / "results" / "methods"


def parse_param(text: str) -> tuple[str, object]:
    key, sep, value = text.partition("=")
    if not sep:
        raise argparse.ArgumentTypeError(f"Expected key=value, got {text!r}")
    try:
        return key, ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return key, value  # a plain string such as variant=edges


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--method", required=True, help="module name in src/lordosis/methods/")
    parser.add_argument("--split", default="tuning", choices=["tuning", "test", "all"])
    parser.add_argument("--param", action="append", default=[], type=parse_param, metavar="KEY=VALUE",
                        help="passed to measure(); repeat for several")
    parser.add_argument("--final", action="store_true", help="required for --split test/all: the one final run")
    parser.add_argument("--out", type=Path, help=f"CSV path (default {RESULTS.name}/<method>_<split>.csv)")
    args = parser.parse_args()

    if args.split != "tuning" and not args.final:
        parser.error("Parameters are tuned on 'tuning' only. Add --final for the one final run on test/all.")

    params = dict(args.param)
    results = run(args.method, args.split, **params)
    out = args.out or RESULTS / f"{args.method}_{args.split}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(out, index=False)

    print(f"{args.method} on {args.split}" + (f" with {params}" if params else ""))
    for key, value in summarize(results).items():
        print(f"  {key:12} {value:.3f}" if isinstance(value, float) else f"  {key:12} {value}")
    print(f"Per-case results: {out}")


if __name__ == "__main__":
    main()
