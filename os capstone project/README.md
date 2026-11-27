# OS Resource Lab

**Integrated Python-and-Bash operating-system resource-management simulator**

OS Resource Lab runs one JSON scenario through CPU scheduling, fixed-partition memory placement, Banker's deadlock safety, and disk scheduling. It compares policies on shared data, prints a readable trace, writes machine-readable results, and produces a labeled chart and HTML report. It is a deterministic educational simulator: it does not inspect or modify the host operating system.

## Run It

Requirements: Python 3.10 or later. No third-party Python packages are required.

Windows PowerShell or Command Prompt:

```powershell
python main.py
python main.py --scenario sample_data/capstone_scenario.json
python main.py --scenario sample_data/capstone_scenario.json --output-dir outputs
python main.py --test
```

The first command opens the interactive menu. To use the Bash integration from Git Bash or WSL, run `bash run.sh` for the menu, `bash run.sh --scenario sample_data/capstone_scenario.json` for a batch run, or `bash test.sh` for the tests. The wrapper invokes the same Python application; it is not a separate implementation.

## Workflow And Design

```text
sample_data/*.json
        |
        v
scenario.py (schema and boundary validation)
        |
        v
application.py (single integrated run)
   /       |       |       \
CPU     Memory  Banker   Disk
   \       |       |       /
        reporting.py
        |
        +--> trace, JSON, CSV, SVG chart, HTML dashboard, activity log
```

The scenario is the shared input contract. Each algorithm receives plain lists and dictionaries and returns a result dictionary, which keeps the algorithms independently testable and the reporting layer independent from simulation logic.

| Module | Responsibility | Algorithms / measures |
| --- | --- | --- |
| `os_simulator/scheduling.py` | Non-preemptive and preemptive CPU queues | FCFS, non-preemptive SJF, Round Robin; waiting, turnaround, response times and Gantt segments |
| `os_simulator/memory.py` | Allocate one request per fixed partition | First Fit, Best Fit, Worst Fit; failures, allocated count, internal fragmentation and partition utilization |
| `os_simulator/deadlock.py` | Determine whether remaining claims can finish | Banker's safety algorithm; safe sequence or unfinished processes |
| `os_simulator/storage.py` | Order disk-head requests | FCFS, SSTF, SCAN; total and average head movement |
| `os_simulator/scenario.py` | Validate input before simulation | Types, ranges, ids, matrix dimensions, algorithm names and cross-field constraints |
| `os_simulator/reporting.py` | Render one integrated result | Terminal trace, JSON, CSV, SVG comparison and HTML dashboard |

## Scenario Input

The complete example is [sample_data/capstone_scenario.json](sample_data/capstone_scenario.json). Top-level fields are `scenario_name`, `processes`, `scheduling`, `memory`, `deadlock`, and `storage`. Times and resource counts are non-negative integers; CPU burst times, partition sizes, and disk size must be positive. Process/request ids are unique within their respective lists. Every disk track must be in `[0, disk_size)`, and every maximum resource claim must be at least its current allocation. Round Robin requires a positive `quantum`.

## Outputs

Each run writes to `outputs/` (or the chosen `--output-dir`):

- `sample_run.txt`: terminal-style trace and comparison tables.
- `results.json`: complete results for reuse or inspection.
- `comparison.csv`: flat metric rows suitable for spreadsheets.
- `comparison.svg`: labeled CPU, memory, and disk comparisons.
- `dashboard.html`: self-contained report page referencing the SVG.
- `activity.log`: timestamped success and error events.
- `dashboard_screenshot.png`: screenshot evidence captured from the generated dashboard (when included with the submission).

Committed demonstration evidence is under [outputs/](outputs/). Recreate it with `python main.py --scenario sample_data/capstone_scenario.json`. The SVG and HTML report use a restrained high-contrast palette and remain readable on narrow screens.

## Tests

Run `python main.py --test` or `bash test.sh`. The 12 standard-library `unittest` cases cover known scheduling metrics, Round Robin arrival/quantum boundaries, memory fit and allocation failure, safe and unsafe Banker states, SCAN edge travel, empty disk queues, full-scenario integration, invalid ranges, malformed JSON types, and zero quantum.

## Scope And Assumptions

- SJF is non-preemptive. Round Robin uses a FIFO ready queue and a fixed quantum.
- Memory models fixed partitions; an allocated partition is not reused during the run. Its reported fragmentation is unused capacity inside allocated partitions.
- Banker’s algorithm is a safety test using maximum claims, not a live deadlock detector or resource allocator.
- SCAN travels to the physical disk boundary before reversing, even if no request is at that boundary.
- Metrics compare this exact workload only. They are illustrative simulation results, not claims about real-machine performance.

See [REPORT.md](REPORT.md) for the concise project report and sample observations.