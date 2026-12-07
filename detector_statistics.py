"""Backward-compatible command and public imports for Phase 13."""
import argparse
import json
from pathlib import Path

from simulation.benchmarks.detector import BLOCK_SIZE, CASE_MEANS, benchmark, write_html

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=32768)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--output", type=Path, default=Path("detector-benchmark.json"))
    parser.add_argument("--html", type=Path)
    args = parser.parse_args()
    if args.html and args.html.resolve() == args.output.resolve():
        parser.error("--html and --output must be different files")
    try:
        report = benchmark(trials=args.trials, seed=args.seed, workers=args.workers)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        write_html(report, args.html)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
