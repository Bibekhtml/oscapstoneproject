"""Banker's algorithm safety check."""

from __future__ import annotations

from typing import Any


def check_safety(
    process_ids: list[str], allocation: list[list[int]], maximum: list[list[int]], available: list[int]
) -> dict[str, Any]:
    work = list(available)
    need = [
        [maximum[index][resource] - allocation[index][resource] for resource in range(len(available))]
        for index in range(len(process_ids))
    ]
    finished = [False] * len(process_ids)
    sequence: list[str] = []

    while True:
        progress = False
        for index, identifier in enumerate(process_ids):
            if finished[index] or any(need[index][resource] > work[resource] for resource in range(len(work))):
                continue
            work = [work[resource] + allocation[index][resource] for resource in range(len(work))]
            finished[index] = True
            sequence.append(identifier)
            progress = True
        if not progress:
            break

    unfinished = [process_ids[index] for index, is_finished in enumerate(finished) if not is_finished]
    return {
        "safe": not unfinished,
        "safe_sequence": sequence if not unfinished else [],
        "unfinished": unfinished,
        "need": need,
        "available_after_check": work,
    }