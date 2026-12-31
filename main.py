#!/usr/bin/env python3
"""CLI for the research agent.

Examples:
    python3 main.py "how does I2C work on ESP32"
    python3 main.py "FFT spectrum display" --trace
    python3 main.py "MQTT vs I2C for sensor telemetry"
"""
import argparse
import sys

from src.agent import ResearchAgent


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="+", help="research question")
    parser.add_argument("--trace", action="store_true",
                        help="print the pipeline trace first")
    parser.add_argument("--max-sources", type=int, default=5)
    args = parser.parse_args(argv)

    question = " ".join(args.question)
    agent = ResearchAgent(max_sources=args.max_sources)
    try:
        result = agent.research(question)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.trace:
        for step in result.trace:
            print(f"  [{step}]")
        print()
    print(result.report.render())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
