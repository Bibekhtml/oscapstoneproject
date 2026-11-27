"""Scenario loading and input validation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _integer(value: Any, label: str, *, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}.")
    return value


def _unique_ids(items: list[dict[str, Any]], label: str) -> None:
    if any(not isinstance(item, dict) for item in items):
        raise ValueError(f"Every {label} must be a JSON object.")
    identifiers = [item.get("id") for item in items]
    if any(not isinstance(identifier, str) or not identifier.strip() for identifier in identifiers):
        raise ValueError(f"Every {label} must have a non-empty string id.")
    if len(set(identifiers)) != len(identifiers):
        raise ValueError(f"{label.capitalize()} ids must be unique.")


def validate_scenario(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("The scenario root must be a JSON object.")

    name = data.get("scenario_name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("scenario_name must be a non-empty string.")

    processes = data.get("processes")
    if not isinstance(processes, list) or not processes:
        raise ValueError("processes must be a non-empty list.")
    _unique_ids(processes, "process")
    for process in processes:
        _integer(process.get("arrival"), f"arrival time for {process['id']}")
        _integer(process.get("burst"), f"burst time for {process['id']}", minimum=1)

    scheduling = data.get("scheduling")
    if not isinstance(scheduling, dict):
        raise ValueError("scheduling must be an object.")
    algorithms = scheduling.get("algorithms")
    allowed_scheduling = {"FCFS", "SJF", "ROUND_ROBIN"}
    if not isinstance(algorithms, list) or not algorithms:
        raise ValueError("scheduling.algorithms must be a non-empty list.")
    if any(not isinstance(algorithm, str) or algorithm not in allowed_scheduling for algorithm in algorithms):
        raise ValueError(f"Scheduling algorithms must be selected from {sorted(allowed_scheduling)}.")
    if len(set(algorithms)) != len(algorithms):
        raise ValueError("Scheduling algorithms must not be repeated.")
    if "ROUND_ROBIN" in algorithms:
        _integer(scheduling.get("quantum"), "scheduling.quantum", minimum=1)

    memory = data.get("memory")
    if not isinstance(memory, dict):
        raise ValueError("memory must be an object.")
    blocks = memory.get("free_blocks")
    requests = memory.get("requests")
    if not isinstance(blocks, list) or not blocks:
        raise ValueError("memory.free_blocks must be a non-empty list.")
    for index, block in enumerate(blocks):
        _integer(block, f"memory.free_blocks[{index}]", minimum=1)
    if not isinstance(requests, list):
        raise ValueError("memory.requests must be a list.")
    _unique_ids(requests, "memory request")
    for request in requests:
        _integer(request.get("size"), f"memory request size for {request['id']}", minimum=1)
    memory_algorithms = memory.get("strategies")
    allowed_memory = {"FIRST_FIT", "BEST_FIT", "WORST_FIT"}
    if not isinstance(memory_algorithms, list) or not memory_algorithms:
        raise ValueError("memory.strategies must be a non-empty list.")
    if any(not isinstance(algorithm, str) or algorithm not in allowed_memory for algorithm in memory_algorithms):
        raise ValueError(f"Memory strategies must be selected from {sorted(allowed_memory)}.")
    if len(set(memory_algorithms)) != len(memory_algorithms):
        raise ValueError("Memory strategies must not be repeated.")

    deadlock = data.get("deadlock")
    if not isinstance(deadlock, dict):
        raise ValueError("deadlock must be an object.")
    available = deadlock.get("available")
    allocation = deadlock.get("allocation")
    maximum = deadlock.get("maximum")
    process_ids = deadlock.get("process_ids")
    if not isinstance(available, list) or not available:
        raise ValueError("deadlock.available must be a non-empty list.")
    for index, amount in enumerate(available):
        _integer(amount, f"deadlock.available[{index}]")
    if not isinstance(allocation, list) or not allocation or not isinstance(maximum, list):
        raise ValueError("deadlock allocation and maximum must be non-empty matrices.")
    if len(allocation) != len(maximum):
        raise ValueError("deadlock allocation and maximum must have the same number of rows.")
    if not isinstance(process_ids, list) or len(process_ids) != len(allocation):
        raise ValueError("deadlock.process_ids must have one id per matrix row.")
    if any(not isinstance(identifier, str) or not identifier.strip() for identifier in process_ids):
        raise ValueError("deadlock process ids must be non-empty strings.")
    if len(set(process_ids)) != len(process_ids):
        raise ValueError("deadlock process ids must be unique.")
    resource_count = len(available)
    for row_index, (allocated, maximum_claim) in enumerate(zip(allocation, maximum)):
        if not isinstance(allocated, list) or not isinstance(maximum_claim, list):
            raise ValueError("deadlock matrix rows must be lists.")
        if len(allocated) != resource_count or len(maximum_claim) != resource_count:
            raise ValueError("Every deadlock matrix row must match the available resource count.")
        for resource_index, amount in enumerate(allocated):
            _integer(amount, f"allocation[{row_index}][{resource_index}]")
        for resource_index, amount in enumerate(maximum_claim):
            _integer(amount, f"maximum[{row_index}][{resource_index}]")
            if amount < allocated[resource_index]:
                raise ValueError("A maximum claim cannot be less than the current allocation.")

    storage = data.get("storage")
    if not isinstance(storage, dict):
        raise ValueError("storage must be an object.")
    disk_size = _integer(storage.get("disk_size"), "storage.disk_size", minimum=1)
    head = _integer(storage.get("head"), "storage.head")
    if head >= disk_size:
        raise ValueError("storage.head must be less than storage.disk_size.")
    requests = storage.get("requests")
    if not isinstance(requests, list):
        raise ValueError("storage.requests must be a list.")
    for index, request in enumerate(requests):
        position = _integer(request, f"storage.requests[{index}]")
        if position >= disk_size:
            raise ValueError(f"storage.requests[{index}] must be less than storage.disk_size.")
    if not isinstance(storage.get("direction"), str) or storage.get("direction") not in {"up", "down"}:
        raise ValueError("storage.direction must be 'up' or 'down'.")
    disk_algorithms = storage.get("algorithms")
    allowed_disk = {"FCFS", "SSTF", "SCAN"}
    if not isinstance(disk_algorithms, list) or not disk_algorithms:
        raise ValueError("storage.algorithms must be a non-empty list.")
    if any(not isinstance(algorithm, str) or algorithm not in allowed_disk for algorithm in disk_algorithms):
        raise ValueError(f"Disk algorithms must be selected from {sorted(allowed_disk)}.")
    if len(set(disk_algorithms)) != len(disk_algorithms):
        raise ValueError("Disk algorithms must not be repeated.")

    return data


def load_scenario(path: str | Path) -> dict[str, Any]:
    scenario_path = Path(path)
    try:
        data = json.loads(scenario_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {scenario_path}: {error.msg} at line {error.lineno}.") from error
    except OSError as error:
        raise ValueError(f"Could not read scenario file {scenario_path}: {error.strerror or error}.") from error
    return validate_scenario(data)