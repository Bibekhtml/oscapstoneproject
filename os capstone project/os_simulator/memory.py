"""Fixed-partition memory placement simulations."""

from __future__ import annotations

from typing import Any


def simulate_memory(
    blocks: list[int], requests: list[dict[str, Any]], strategy: str
) -> dict[str, Any]:
    if strategy not in {"FIRST_FIT", "BEST_FIT", "WORST_FIT"}:
        raise ValueError(f"Unsupported memory strategy: {strategy}.")
    free_blocks = list(blocks)
    assignments = []
    total_internal_fragmentation = 0

    for request in requests:
        eligible = [index for index, size in enumerate(free_blocks) if size >= request["size"]]
        if not eligible:
            assignments.append(
                {"id": request["id"], "requested": request["size"], "block": None, "fragmentation": None}
            )
            continue
        if strategy == "FIRST_FIT":
            index = eligible[0]
        elif strategy == "BEST_FIT":
            index = min(eligible, key=lambda candidate: (free_blocks[candidate], candidate))
        else:
            index = max(eligible, key=lambda candidate: (free_blocks[candidate], -candidate))
        block_size = free_blocks[index]
        fragmentation = block_size - request["size"]
        free_blocks[index] = 0
        total_internal_fragmentation += fragmentation
        assignments.append(
            {
                "id": request["id"],
                "requested": request["size"],
                "block_index": index,
                "block_size": block_size,
                "fragmentation": fragmentation,
            }
        )

    total_capacity = sum(blocks)
    allocated_capacity = sum(
        assignment["block_size"] for assignment in assignments if assignment.get("block_size") is not None
    )
    return {
        "strategy": strategy,
        "assignments": assignments,
        "allocated": sum(assignment.get("block_size") is not None for assignment in assignments),
        "failed": sum(assignment.get("block_size") is None for assignment in assignments),
        "internal_fragmentation": total_internal_fragmentation,
        "capacity": total_capacity,
        "partition_utilization_percent": round(100 * allocated_capacity / total_capacity, 2),
    }