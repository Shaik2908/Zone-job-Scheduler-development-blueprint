from jobs import JOBS
import copy


def tie_key(job):
    return (job["arrival_time"], job["job_id"])


def fcfs(jobs):
    jobs = sorted(copy.deepcopy(jobs), key=lambda j: tie_key(j))
    t = 0
    results = []
    for j in jobs:
        start = max(t, j["arrival_time"])
        completion = start + j["burst_time"]
        waiting = start - j["arrival_time"]
        turnaround = completion - j["arrival_time"]
        results.append({"job_id": j["job_id"], "waiting_time": waiting, "turnaround_time": turnaround})
        t = completion
    return results


def sjf_nonpreemptive(jobs):
    jobs = copy.deepcopy(jobs)
    remaining = sorted(jobs, key=lambda j: tie_key(j))
    t = 0
    results = []
    while remaining:
        ready = [j for j in remaining if j["arrival_time"] <= t]
        if not ready:
            t = min(j["arrival_time"] for j in remaining)
            ready = [j for j in remaining if j["arrival_time"] <= t]
        nxt = min(ready, key=lambda j: (j["burst_time"], j["arrival_time"], j["job_id"]))
        start = max(t, nxt["arrival_time"])
        completion = start + nxt["burst_time"]
        waiting = start - nxt["arrival_time"]
        turnaround = completion - nxt["arrival_time"]
        results.append({"job_id": nxt["job_id"], "waiting_time": waiting, "turnaround_time": turnaround})
        t = completion
        remaining.remove(nxt)
    return results


def srtf(jobs):
    jobs = copy.deepcopy(jobs)
    for j in jobs:
        j["remaining"] = j["burst_time"]
    n = len(jobs)
    completed = 0
    t = 0
    completion_time = {}
    while completed < n:
        ready = [j for j in jobs if j["arrival_time"] <= t and j["remaining"] > 0]
        if not ready:
            future = [j for j in jobs if j["remaining"] > 0]
            t = min(j["arrival_time"] for j in future)
            continue
        cur = min(ready, key=lambda j: (j["remaining"], j["arrival_time"], j["job_id"]))
        cur["remaining"] -= 1
        t += 1
        if cur["remaining"] == 0:
            completion_time[cur["job_id"]] = t
            completed += 1

    results = []
    for j in jobs:
        turnaround = completion_time[j["job_id"]] - j["arrival_time"]
        waiting = turnaround - j["burst_time"]
        results.append({"job_id": j["job_id"], "waiting_time": waiting, "turnaround_time": turnaround})
    order = {j["job_id"]: i for i, j in enumerate(jobs)}
    results.sort(key=lambda r: order[r["job_id"]])
    return results


def report(name, results):
    print(f"\n--- {name} ---")
    print(f"{'Job ID':10}{'Waiting':>10}{'Turnaround':>12}")
    total_w = total_t = 0
    for r in results:
        print(f"{r['job_id']:10}{r['waiting_time']:>10}{r['turnaround_time']:>12}")
        total_w += r["waiting_time"]
        total_t += r["turnaround_time"]
    n = len(results)
    avg_w = total_w / n
    avg_t = total_t / n
    print(f"Average Waiting Time:    {avg_w:.2f}")
    print(f"Average Turnaround Time: {avg_t:.2f}")
    return avg_w, avg_t


if __name__ == "__main__":
    fcfs_r = fcfs(JOBS)
    sjf_r = sjf_nonpreemptive(JOBS)
    srtf_r = srtf(JOBS)

    aw_f, at_f = report("FCFS", fcfs_r)
    aw_s, at_s = report("SJF (non-preemptive)", sjf_r)
    aw_r, at_r = report("SRTF", srtf_r)

    print("\n--- Summary ---")
    print(f"FCFS avg waiting: {aw_f:.2f}")
    print(f"SJF  avg waiting: {aw_s:.2f}")
    print(f"SRTF avg waiting: {aw_r:.2f}")
    assert aw_r < aw_s < aw_f, "Expected ordering SRTF < SJF < FCFS violated!"
    print("Ordering check passed: SRTF < SJF < FCFS")
