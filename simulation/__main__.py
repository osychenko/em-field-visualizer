"""Command-line entry point for independent synthetic statistics experiments."""
import argparse
from pathlib import Path

from simulation.configuration import DetectorConfig
from simulation.experiment import run_detector
from simulation.results import write_json
from simulation.benchmarks.detector import write_html


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="experiment", required=True)
    detector = sub.add_parser("detector", help="synthetic Poisson benchmark")
    detector.add_argument("--trials", type=int, default=32768)
    detector.add_argument("--seed", type=int, default=2026)
    detector.add_argument("--workers", type=int, default=1)
    detector.add_argument("--compare", action="store_true", help="compare with serial execution")
    detector.add_argument("--repeats", type=int, default=3)
    detector.add_argument("--output", type=Path, default=Path("results/detector-experiment.json"))
    detector.add_argument("--html", type=Path)
    args = parser.parse_args()
    if args.html and args.html.resolve() == args.output.resolve():
        parser.error("--html and --output must be different files")
    try:
        config = DetectorConfig(args.trials, args.seed, args.workers)
        report = run_detector(config, compare=args.compare, repeats=args.repeats)
    except ValueError as exc:
        parser.error(str(exc))
    write_json(args.output, report)
    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        write_html(report["result"], args.html)
    print(f"{'PASS' if report['validation']['passed'] else 'FAIL'}: {args.output}")
    return 0 if report["validation"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
