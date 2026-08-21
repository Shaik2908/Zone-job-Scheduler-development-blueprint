# Smart City Zone Job-Scheduler & Deadlock-Safety Engine

This repository implements Part 1 (the fixed compute core: scheduling algorithms,
synchronization, Banker's Algorithm, and memory address translation) and Part 2
(the cloud/security/IoT deployment blueprint that describes deploying that exact
core), for a Smart City zone-controller network.

## Repository layout

```
jobs.py                          Task 1 — fixed 8-job list + PCB field mapping
scheduling_fcfs_sjf_srtf.py      Task 2 — FCFS, non-preemptive SJF, SRTF
scheduling_round_robin.py        Task 3 — Round Robin at quantum 3 and quantum 6
scheduling_priority_aging.py     Task 4 — Priority scheduling, with/without aging
sync_peterson.py                 Task 5 — race condition demo + Peterson's Algorithm fix
bankers_algorithm.py             Task 6 — Banker's Algorithm safety + request checks
memory_translator.py             Task 7 — paging + segmentation address translation
docs/architecture_blueprint.md   Part 2 — Tasks 9-14, cloud/security/IoT blueprint
README.md                        this file — Task 8 justification + run instructions
```

## How to run

Each script is self-contained and imports the fixed job list from `jobs.py`.
Every script prints its results and includes an assertion block that verifies
its output against the assignment's required exact values, so a clean run with
no `AssertionError` is a correctness proof.

```bash
python3 scheduling_fcfs_sjf_srtf.py
python3 scheduling_round_robin.py
python3 scheduling_priority_aging.py
python3 sync_peterson.py
python3 bankers_algorithm.py
python3 memory_translator.py
```

## Task 8 — Production deployment justification

**Measured numbers (from Tasks 2–4, this exact JOBS list):**

| Algorithm family        | Avg. waiting time | Notes |
|--------------------------|-------------------|-------|
| FCFS                     | 17.12             | — |
| SJF (non-preemptive)     | 13.00             | — |
| SRTF                     | 11.50             | best of all four families |
| Round Robin (q=3)        | 22.62             | 16 context switches / 17 slices |
| Round Robin (q=6)        | 20.38             | 10 context switches / 11 slices |
| Priority — no aging      | 14.12             | longest wait: Z3-J02 = 33 |
| Priority — with aging    | 17.12             | longest wait: Z2-J03 = 29; Z3-J02 drops to 23 |

**Production choice: the SJF/SRTF family.**

SRTF delivers the lowest average waiting time of any family measured here
(11.50, versus 13.00 for non-preemptive SJF), and both SJF and SRTF beat
every other family's average waiting time. For zone-controller sensor jobs,
where short bursts (e.g. Z3-J01's burst of 2) should not sit behind long ones,
minimizing average wait/turnaround is the right production goal, and SRTF
achieves that directly by always running the job with the least remaining work.

**Why the other three families are less suitable, each with a cited number:**

1. **FCFS** — average waiting time of 17.12 is the worst of the non-Round-Robin
   families, because a single long job (Z1-J01, burst 8, dispatched first) creates
   a convoy effect that delays every job behind it, including short bursts like
   Z3-J01 (burst 2) which ends up waiting 22 ticks under FCFS.

2. **Round Robin** — both quantum settings measured here have a *higher* average
   waiting time than SJF/SRTF (22.62 at quantum 3, 20.38 at quantum 6) despite
   this simulation using zero-cost switching; in a real OS, Round Robin also
   pays actual context-switch overhead on every one of its 16 (q=3) or 10 (q=6)
   switches, overhead SJF/SRTF do not pay anywhere near as often.

3. **Priority scheduling** — the no-aging run has a competitive average wait
   (14.12) but starves Z3-J02 for 33 ticks, the single longest wait measured
   across every algorithm in this project; fixing that with aging pulls the
   family's average waiting time back up to 17.12 (tied with FCFS), so priority
   scheduling only avoids starvation at the cost of losing its throughput
   advantage over SJF/SRTF.
