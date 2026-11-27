"""Command-line entry point for OS Resource Lab."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys

from os_simulator.application import run_scenario
from os_simulator.reporting import format_trace, write_outputs
from os_simulator.scenario import load_scenario


ROOT = Path(__file__).resolve().parent
DEFAULT_SCENARIO = ROOT / "sample_data" / "capstone_scenario.json"


def _configure_logging(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=output_dir / "activity.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )


def _run(scenario_path: Path, output_dir: Path) -> int:
    _configure_logging(output_dir)
    try:
        scenario = load_scenario(scenario_path)
        results = run_scenario(scenario)
        paths = write_outputs(results, output_dir)
    except (ValueError, OSError) as error:
        logging.exception("Scenario run failed: %s", error)
        print(f"Error: {error}", file=sys.stderr)
        return 2
    logging.info("Completed scenario '%s' from %s", results["scenario_name"], scenario_path)
    print(format_trace(results), end="")
    print(f"\nArtifacts written to: {output_dir.resolve()}")
    print(f"Dashboard: {paths['html'].resolve()}")
    return 0


def _menu() -> int:
    print("OS Resource Lab")
    print("1. Run the sample scenario")
    print("2. Enter a scenario JSON path")
    print("3. Run unit tests")
    print("0. Exit")
    try:
        choice = input("Select an option: ").strip()
        if choice == "0":
            return 0
        if choice == "1":
            return _run(DEFAULT_SCENARIO, ROOT / "outputs")
        if choice == "2":
            scenario_path = input("Scenario JSON path: ").strip().strip('"')
            if not scenario_path:
                print("Scenario JSON path cannot be empty.", file=sys.stderr)
                return 2
            path = Path(scenario_path)
            return _run(path, ROOT / "outputs")
        if choice == "3":
            import unittest

            suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
            return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
        print("Invalid menu option.", file=sys.stderr)
        return 2
    except (EOFError, KeyboardInterrupt):
        print("\nExiting.")
        return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulate and compare OS resource-management algorithms.")
    parser.add_argument("--scenario", type=Path, help="Path to a scenario JSON file; runs without the menu.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs", help="Directory for reports and logs.")
    parser.add_argument("--test", action="store_true", help="Run the project unit tests.")
    args = parser.parse_args()
    if args.test:
        import unittest

        suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    if args.scenario:
        return _run(args.scenario, args.output_dir)
    return _menu()


if __name__ == "__main__":
    raise SystemExit(main())