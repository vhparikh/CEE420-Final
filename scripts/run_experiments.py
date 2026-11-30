"""Run all experiments and write results/experiments.json + results/tables/*.csv,
then render figures into results/figures/.

Usage:  python scripts/run_experiments.py [--quick] [--figures-only]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pbo import experiments  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="smaller optimality study, shorter MILP time limits")
    ap.add_argument("--figures-only", action="store_true")
    a = ap.parse_args()
    if not a.figures_only:
        experiments.run_all(quick=a.quick)
    try:
        from pbo import figures
    except ImportError:
        return
    figures.make_all()


if __name__ == "__main__":
    main()
