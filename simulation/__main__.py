"""Command-line entry point for independent educational reference experiments."""
import argparse
from pathlib import Path

from simulation.configuration import DetectorConfig
from simulation.experiment import run_detector
from simulation.results import write_json
from simulation.benchmarks.detector import write_html
from simulation.benchmarks.optics import run_optics, write_optics_html
from simulation.benchmarks.optical_reference import run_reference, write_reference_html
from simulation.benchmarks.optical_uncertainty import run_uncertainty, write_uncertainty_html
from simulation.benchmarks.optical_cavity import run_cavity, write_cavity_html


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
    optics = sub.add_parser("optics", help="fixed visible-light references")
    optics.add_argument("--output", type=Path, default=Path("results/optics-reference.json"))
    optics.add_argument("--html", type=Path)
    reference = sub.add_parser("optical-reference", help="published visible refractometry comparison")
    reference.add_argument("--output", type=Path, default=Path("results/optical-reference.json"))
    reference.add_argument("--html", type=Path)
    uncertainty = sub.add_parser("optical-uncertainty", help="synthetic visible spectrometer uncertainty")
    uncertainty.add_argument("--seed", type=int, default=2026)
    uncertainty.add_argument("--workers", type=int, default=1)
    uncertainty.add_argument("--compare", action="store_true")
    uncertainty.add_argument("--output", type=Path, default=Path("results/optical-uncertainty.json"))
    uncertainty.add_argument("--html", type=Path)
    cavity = sub.add_parser("optical-cavity", help="fixed visible-light standing mode")
    cavity.add_argument("--output", type=Path, default=Path("results/optical-cavity.json"))
    cavity.add_argument("--html", type=Path)
    args = parser.parse_args()
    if args.html and args.html.resolve() == args.output.resolve():
        parser.error("--html and --output must be different files")
    try:
        if args.experiment == "optical-cavity":
            report = run_cavity()
        elif args.experiment == "optical-uncertainty":
            report = run_uncertainty(seed=args.seed, workers=args.workers, compare=args.compare)
        elif args.experiment == "optical-reference":
            report = run_reference()
        elif args.experiment == "optics":
            report = run_optics()
        else:
            config = DetectorConfig(args.trials, args.seed, args.workers)
            report = run_detector(config, compare=args.compare, repeats=args.repeats)
    except ValueError as exc:
        parser.error(str(exc))
    write_json(args.output, report)
    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        if args.experiment == "optical-cavity":
            write_cavity_html(report, args.html)
        elif args.experiment == "optical-uncertainty":
            write_uncertainty_html(report, args.html)
        elif args.experiment == "optical-reference":
            write_reference_html(report, args.html)
        else:
            exporter = write_optics_html if args.experiment == "optics" else write_html
            exporter(report["result"], args.html)
    print(f"{'PASS' if report['validation']['passed'] else 'FAIL'}: {args.output}")
    return 0 if report["validation"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
