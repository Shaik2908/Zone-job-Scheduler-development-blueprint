from jobs import JOBS
import copy


def priority_schedule(jobs, use_aging):
    jobs = copy.deepcopy(jobs)
    remaining = sorted(jobs, key=lambda j: (j["arrival_time"], j["job_id"]))
    t = 0
    results = []

    while remaining:
        ready = [j for j in remaining if j["arrival_time"] <= t]
        if not ready:
            t = min(j["arrival_time"] for j in remaining)
            ready = [j for j in remaining if j["arrival_time"] <= t]

        def eff_priority(j):
            if not use_aging:
                return j["priority"]
            waited = t - j["arrival_time"]
            return max(1, j["priority"] - waited // 3)

        nxt = min(ready, key=lambda j: (eff_priority(j), j["arrival_time"], j["job_id"]))
        start = max(t, nxt["arrival_time"])
        completion = start + nxt["burst_time"]
        waiting = start - nxt["arrival_time"]
        turnaround = completion - nxt["arrival_time"]
        results.append({"job_id": nxt["job_id"], "waiting_time": waiting, "turnaround_time": turnaround})
        t = completion
        remaining.remove(nxt)

    order = {j["job_id"]: i for i, j in enumerate(jobs)}
    results.sort(key=lambda r: order[r["job_id"]])
    return results


def report(name, results):
    print(f"\n--- Priority Scheduling: {name} ---")
    print(f"{'Job ID':10}{'Waiting':>10}{'Turnaround':>12}")
    for r in results:
        print(f"{r['job_id']:10}{r['waiting_time']:>10}{r['turnaround_time']:>12}")
    longest = max(results, key=lambda r: r["waiting_time"])
    print(f"Longest-waiting job: {longest['job_id']} (waiting={longest['waiting_time']})")
    return longest


if __name__ == "__main__":
    no_aging = priority_schedule(JOBS, use_aging=False)
    aging = priority_schedule(JOBS, use_aging=True)

    l1 = report("No aging", no_aging)
    l2 = report("With aging", aging)

    print("\n--- Verification ---")
    print(f"No-aging longest wait: {l1['job_id']} (expect Z3-J02)")
    print(f"Aging longest wait:    {l2['job_id']} (expect different job than Z3-J02)")
    z302_no_aging = next(r for r in no_aging if r["job_id"] == "Z3-J02")["waiting_time"]
    z302_aging = next(r for r in aging if r["job_id"] == "Z3-J02")["waiting_time"]
    print(f"Z3-J02 waiting time -> no aging: {z302_no_aging}, with aging: {z302_aging}")
    assert l1["job_id"] == "Z3-J02"
    assert l2["job_id"] != "Z3-J02"
    assert z302_aging < z302_no_aging
    print("All aging-effect checks passed.")
