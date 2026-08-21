from jobs import JOBS
from collections import deque
import copy


def round_robin(jobs, quantum):
    jobs = copy.deepcopy(jobs)
    for j in jobs:
        j["remaining"] = j["burst_time"]
    jobs_by_arrival = sorted(jobs, key=lambda j: (j["arrival_time"], j["job_id"]))

    t = 0
    queue = deque()
    arrived = set()
    completion_time = {}
    slices = []  

    def admit_new_arrivals(up_to_time):
        for j in jobs_by_arrival:
            if j["job_id"] not in arrived and j["arrival_time"] <= up_to_time:
                queue.append(j)
                arrived.add(j["job_id"])

    admit_new_arrivals(0)

    n = len(jobs)
    completed = 0

    while completed < n:
        if not queue:
          
            future = [j for j in jobs_by_arrival if j["job_id"] not in arrived]
            t = future[0]["arrival_time"]
            admit_new_arrivals(t)
            continue

        cur = queue.popleft()
        start = t
        run_time = min(quantum, cur["remaining"])
        end = start + run_time
        cur["remaining"] -= run_time
        t = end
        slices.append((cur["job_id"], start, end))

        admit_new_arrivals(t)

        if cur["remaining"] > 0:
            queue.append(cur)  
        else:
            completion_time[cur["job_id"]] = t
            completed += 1

    results = []
    for j in jobs:
        turnaround = completion_time[j["job_id"]] - j["arrival_time"]
        waiting = turnaround - j["burst_time"]
        results.append({"job_id": j["job_id"], "waiting_time": waiting, "turnaround_time": turnaround})
    order = {j["job_id"]: i for i, j in enumerate(jobs)}
    results.sort(key=lambda r: order[r["job_id"]])

    switches = sum(1 for i in range(1, len(slices)) if slices[i][0] != slices[i - 1][0])

    return results, slices, switches


def report(name, results, slices, switches, quantum):
    print(f"\n--- Round Robin (quantum={quantum}) : {name} ---")
    print("Dispatch sequence (job, start, end):")
    for s in slices:
        print(f"  {s[0]:10} start={s[1]:3} end={s[2]:3}")
    print(f"Number of dispatch slices: {len(slices)}")
    print(f"Number of context switches: {switches}")
    print(f"{'Job ID':10}{'Waiting':>10}{'Turnaround':>12}")
    total_w = total_t = 0
    for r in results:
        print(f"{r['job_id']:10}{r['waiting_time']:>10}{r['turnaround_time']:>12}")
        total_w += r["waiting_time"]
        total_t += r["turnaround_time"]
    n = len(results)
    print(f"Average Waiting Time:    {total_w/n:.2f}")
    print(f"Average Turnaround Time: {total_t/n:.2f}")


if __name__ == "__main__":
    for q in (3, 6):
        results, slices, switches = round_robin(JOBS, q)
        report(f"quantum={q}", results, slices, switches, q)

    r3, s3, sw3 = round_robin(JOBS, 3)
    r6, s6, sw6 = round_robin(JOBS, 6)
    print("\n--- Verification against required exact counts ---")
    print(f"Quantum 3: slices={len(s3)} (expect 17), switches={sw3} (expect 16)")
    print(f"Quantum 6: slices={len(s6)} (expect 11), switches={sw6} (expect 10)")
    assert len(s3) == 17 and sw3 == 16
    assert len(s6) == 11 and sw6 == 10
    print("Both counts match spec.")

    print(
        "\nA real OS pays real (non-zero) overhead per context switch, so with "
        f"{sw3} switches at quantum 3 versus only {sw6} switches at quantum 6, "
        "quantum 3 causes more total switching overhead in a real OS."
    )
