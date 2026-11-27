"""Orchestrates all resource-management simulations for one scenario."""

from __future__ import annotations

from typing import Any

from .deadlock import check_safety
from .memory import simulate_memory
from .scenario import validate_scenario
from .scheduling import simulate_scheduling
from .storage import simulate_disk


def run_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    scenario = validate_scenario(scenario)
    scheduling = [
        simulate_scheduling(
            scenario["processes"], algorithm, scenario["scheduling"].get("quantum")
        )
        for algorithm in scenario["scheduling"]["algorithms"]
    ]
    memory = [
        simulate_memory(scenario["memory"]["free_blocks"], scenario["memory"]["requests"], strategy)
        for strategy in scenario["memory"]["strategies"]
    ]
    deadlock_config = scenario["deadlock"]
    deadlock = check_safety(
        deadlock_config["process_ids"],
        deadlock_config["allocation"],
        deadlock_config["maximum"],
        deadlock_config["available"],
    )
    storage_config = scenario["storage"]
    storage = [
        simulate_disk(
            storage_config["head"],
            storage_config["requests"],
            storage_config["disk_size"],
            algorithm,
            storage_config["direction"],
        )
        for algorithm in storage_config["algorithms"]
    ]
    return {
        "scenario_name": scenario["scenario_name"],
        "scheduling": scheduling,
        "memory": memory,
        "deadlock": deadlock,
        "storage": storage,
    }