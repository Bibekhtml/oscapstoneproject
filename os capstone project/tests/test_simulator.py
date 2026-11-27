"""Behavior and validation tests for OS Resource Lab."""

from __future__ import annotations

import json
import contextlib
import io
from pathlib import Path
import unittest
from unittest.mock import patch

import main
from os_simulator.application import run_scenario
from os_simulator.deadlock import check_safety
from os_simulator.memory import simulate_memory
from os_simulator.scenario import load_scenario, validate_scenario
from os_simulator.scheduling import simulate_scheduling
from os_simulator.storage import simulate_disk


ROOT = Path(__file__).resolve().parents[1]


class SchedulingTests(unittest.TestCase):
    def test_fcfs_waiting_time(self) -> None:
        processes = [
            {"id": "P1", "arrival": 0, "burst": 5},
            {"id": "P2", "arrival": 1, "burst": 3},
            {"id": "P3", "arrival": 2, "burst": 1},
        ]
        result = simulate_scheduling(processes, "FCFS")
        self.assertAlmostEqual(result["averages"]["waiting"], 10 / 3)
        self.assertEqual(result["timeline"][0], {"id": "P1", "start": 0, "end": 5})

    def test_round_robin_respects_quantum_and_late_arrival(self) -> None:
        processes = [
            {"id": "P1", "arrival": 0, "burst": 3},
            {"id": "P2", "arrival": 4, "burst": 1},
        ]
        result = simulate_scheduling(processes, "ROUND_ROBIN", quantum=2)
        self.assertEqual(result["timeline"], [
            {"id": "P1", "start": 0, "end": 2},
            {"id": "P1", "start": 2, "end": 3},
            {"id": "P2", "start": 4, "end": 5},
        ])

    def test_zero_quantum_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "positive time quantum"):
            simulate_scheduling([{"id": "P1", "arrival": 0, "burst": 1}], "ROUND_ROBIN", 0)


class ResourceTests(unittest.TestCase):
    def test_best_fit_uses_smallest_sufficient_partition(self) -> None:
        result = simulate_memory([100, 500, 200], [{"id": "J1", "size": 180}], "BEST_FIT")
        self.assertEqual(result["assignments"][0]["block_index"], 2)
        self.assertEqual(result["internal_fragmentation"], 20)

    def test_memory_reports_unallocatable_request(self) -> None:
        result = simulate_memory([10], [{"id": "J1", "size": 11}], "FIRST_FIT")
        self.assertEqual(result["failed"], 1)
        self.assertIsNone(result["assignments"][0]["block"])

    def test_bankers_finds_safe_and_unsafe_states(self) -> None:
        safe = check_safety(["A", "B"], [[1], [1]], [[2], [2]], [1])
        unsafe = check_safety(["A", "B"], [[1], [1]], [[2], [2]], [0])
        self.assertTrue(safe["safe"])
        self.assertFalse(unsafe["safe"])
        self.assertEqual(unsafe["unfinished"], ["A", "B"])

    def test_scan_includes_disk_boundary(self) -> None:
        result = simulate_disk(50, [10, 70], 100, "SCAN", "up")
        self.assertEqual(result["service_order"], [70, 99, 10])
        self.assertEqual(result["total_movement"], 138)

    def test_empty_disk_queue_has_zero_movement(self) -> None:
        result = simulate_disk(50, [], 100, "FCFS")
        self.assertEqual(result["total_movement"], 0)
        self.assertEqual(result["average_movement_per_request"], 0)


class ScenarioTests(unittest.TestCase):
    def test_interactive_menu_rejects_empty_scenario_path(self) -> None:
        errors = io.StringIO()
        with patch("builtins.input", side_effect=["2", ""]), contextlib.redirect_stderr(errors):
            result = main._menu()

        self.assertEqual(result, 2)
        self.assertIn("Scenario JSON path cannot be empty.", errors.getvalue())

    def test_sample_integrates_all_modules(self) -> None:
        scenario = load_scenario(ROOT / "sample_data" / "capstone_scenario.json")
        result = run_scenario(scenario)
        self.assertEqual(len(result["scheduling"]), 3)
        self.assertEqual(len(result["memory"]), 3)
        self.assertTrue(result["deadlock"]["safe"])
        self.assertEqual(len(result["storage"]), 3)

    def test_invalid_burst_is_rejected(self) -> None:
        data = json.loads((ROOT / "sample_data" / "capstone_scenario.json").read_text(encoding="utf-8"))
        data["processes"][0]["burst"] = 0
        with self.assertRaisesRegex(ValueError, "burst time"):
            validate_scenario(data)

    def test_bad_disk_request_out_of_range_is_rejected(self) -> None:
        data = json.loads((ROOT / "sample_data" / "capstone_scenario.json").read_text(encoding="utf-8"))
        data["storage"]["requests"][0] = 200
        with self.assertRaisesRegex(ValueError, "less than storage.disk_size"):
            validate_scenario(data)

    def test_malformed_nested_types_raise_validation_error(self) -> None:
        data = json.loads((ROOT / "sample_data" / "capstone_scenario.json").read_text(encoding="utf-8"))
        data["memory"]["requests"][0] = "not an object"
        with self.assertRaisesRegex(ValueError, "memory request must be a JSON object"):
            validate_scenario(data)


if __name__ == "__main__":
    unittest.main()