"""CPU scheduling simulations and performance metrics."""

from __future__ import annotations

from typing import Any


def _metrics(processes: list[dict[str, Any]], starts: dict[str, int], completions: dict[str, int]) -> dict[str, Any]:
    rows = []
    for process in processes:
        identifier = process["id"]
        completion = completions[identifier]
        start = starts[identifier]
        turnaround = completion - process["arrival"]
        rows.append(
            {
                "id": identifier,
                "arrival": process["arrival"],
                "burst": process["burst"],
                "start": start,
                "completion": completion,
                "turnaround": turnaround,
                "waiting": turnaround - process["burst"],
                "response": start - process["arrival"],
            }
        )
    count = len(rows)
    return {
        "processes": rows,
        "averages": {
            metric: sum(row[metric] for row in rows) / count
            for metric in ("waiting", "turnaround", "response")
        },
    }


def simulate_scheduling(
    processes: list[dict[str, Any]], algorithm: str, quantum: int | None = None
) -> dict[str, Any]:
    jobs = sorted(processes, key=lambda process: (process["arrival"], process["id"]))
    timeline: list[dict[str, Any]] = []
    starts: dict[str, int] = {}
    completions: dict[str, int] = {}

    if algorithm in {"FCFS", "SJF"}:
        remaining = jobs.copy()
        time = 0
        while remaining:
            ready = [process for process in remaining if process["arrival"] <= time]
            if not ready:
                time = remaining[0]["arrival"]
                ready = [process for process in remaining if process["arrival"] <= time]
            if algorithm == "FCFS":
                selected = min(ready, key=lambda process: (process["arrival"], process["id"]))
            else:
                selected = min(ready, key=lambda process: (process["burst"], process["arrival"], process["id"]))
            start = time
            time += selected["burst"]
            starts[selected["id"]] = start
            completions[selected["id"]] = time
            timeline.append({"id": selected["id"], "start": start, "end": time})
            remaining.remove(selected)
    elif algorithm == "ROUND_ROBIN":
        if quantum is None or quantum < 1:
            raise ValueError("Round Robin requires a positive time quantum.")
        queue: list[dict[str, Any]] = []
        remaining_time = {process["id"]: process["burst"] for process in jobs}
        next_job = 0
        time = 0
        while next_job < len(jobs) or queue:
            if not queue and next_job < len(jobs) and time < jobs[next_job]["arrival"]:
                time = jobs[next_job]["arrival"]
            while next_job < len(jobs) and jobs[next_job]["arrival"] <= time:
                queue.append(jobs[next_job])
                next_job += 1
            selected = queue.pop(0)
            identifier = selected["id"]
            starts.setdefault(identifier, time)
            duration = min(quantum, remaining_time[identifier])
            end = time + duration
            timeline.append({"id": identifier, "start": time, "end": end})
            time = end
            remaining_time[identifier] -= duration
            while next_job < len(jobs) and jobs[next_job]["arrival"] <= time:
                queue.append(jobs[next_job])
                next_job += 1
            if remaining_time[identifier] > 0:
                queue.append(selected)
            else:
                completions[identifier] = time
    else:
        raise ValueError(f"Unsupported CPU scheduling algorithm: {algorithm}.")

    result = _metrics(jobs, starts, completions)
    result.update({"algorithm": algorithm, "timeline": timeline})
    if algorithm == "ROUND_ROBIN":
        result["quantum"] = quantum
    return result