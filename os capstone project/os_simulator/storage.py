"""Disk head scheduling simulations."""

from __future__ import annotations

from typing import Any


def _movement(head: int, order: list[int]) -> int:
    total = 0
    current = head
    for position in order:
        total += abs(position - current)
        current = position
    return total


def simulate_disk(
    head: int, requests: list[int], disk_size: int, algorithm: str, direction: str = "up"
) -> dict[str, Any]:
    if algorithm == "FCFS":
        order = list(requests)
    elif algorithm == "SSTF":
        pending = list(enumerate(requests))
        order = []
        current = head
        while pending:
            selected_index, (original_index, position) = min(
                enumerate(pending), key=lambda pair: (abs(pair[1][1] - current), pair[1][0])
            )
            order.append(position)
            current = position
            pending.pop(selected_index)
    elif algorithm == "SCAN":
        if direction not in {"up", "down"}:
            raise ValueError("SCAN direction must be 'up' or 'down'.")
        if direction == "up":
            order = sorted(position for position in requests if position >= head)
            if not order or order[-1] != disk_size - 1:
                order.append(disk_size - 1)
            order.extend(sorted((position for position in requests if position < head), reverse=True))
        else:
            order = sorted((position for position in requests if position <= head), reverse=True)
            if not order or order[-1] != 0:
                order.append(0)
            order.extend(sorted(position for position in requests if position > head))
    else:
        raise ValueError(f"Unsupported disk scheduling algorithm: {algorithm}.")

    return {
        "algorithm": algorithm,
        "direction": direction if algorithm == "SCAN" else None,
        "service_order": order,
        "total_movement": _movement(head, order),
        "average_movement_per_request": round(_movement(head, order) / len(requests), 2) if requests else 0,
    }