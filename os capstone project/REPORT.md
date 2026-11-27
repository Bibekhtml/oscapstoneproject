# Capstone Report: OS Resource Lab

## Objective And Design

OS Resource Lab integrates four operating-system resource-management simulations behind one validated JSON input and one command-line workflow. Modular Python code owns the algorithms and report generation; Bash scripts provide launch and test integration. The sample scenario deliberately reuses one workload for every selected policy so comparisons are reproducible. Outputs include text, JSON, CSV, an SVG chart, an HTML dashboard, and a timestamped activity log.

## Implementation

CPU policies are FCFS, non-preemptive SJF, and Round Robin. The simulator reports per-process completion, turnaround, waiting, and response times plus the execution timeline. Memory compares First Fit, Best Fit, and Worst Fit across fixed partitions and reports allocation failures and internal fragmentation. Banker's algorithm checks whether all processes can complete under current availability and maximum claims. Disk policies are FCFS, SSTF, and SCAN; SCAN includes travel to the disk boundary before reversing.

Input validation rejects invalid types, duplicate identifiers, impossible allocations/claims, missing scheduling quantum, and out-of-range disk positions before algorithm execution. The standard-library test suite covers algorithm behavior, boundaries, malformed inputs, and integrated output generation.

## Demonstration Findings

The shared scenario has four CPU jobs, four memory requests, five Banker processes, and eight disk requests. With that workload, Best Fit allocates all four memory requests, while First Fit and Worst Fit each allocate three. The Banker's state is safe and the simulator returns a safe completion order. For disk scheduling, SSTF minimizes head movement for this request set; this is workload-specific and may trade fairness for shorter movement. CPU averages are emitted by all three policies in the trace and CSV so the effect of this workload's arrivals and bursts can be compared directly.

## Reliability And Limitations

All 12 automated tests pass. Tests include zero quantum, empty disk queue, failed memory request, unsafe resource state, SCAN boundary travel, invalid disk range, and malformed nested input. These are models for teaching algorithm trade-offs: fixed partitions do not model virtual memory, Banker’s algorithm assumes declared maximum claims, and the simulator does not model device latency, context-switch cost, or concurrent host activity. Results should therefore be interpreted as algorithm demonstrations rather than production OS benchmarks.

## Submission Evidence

The sample scenario and reproducible artifacts are in `sample_data/` and `outputs/`. `README.md` contains design/data flow and Windows and Bash execution steps. `outputs/dashboard_screenshot.png` is the visual demonstration capture; the HTML dashboard and SVG chart remain available for interactive inspection and crisp resizing.