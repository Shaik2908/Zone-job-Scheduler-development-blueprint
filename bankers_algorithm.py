import copy

AVAILABLE = [3, 3, 2]
MAX_NEED = {"P0": [7, 5, 3], "P1": [3, 2, 2], "P2": [9, 0, 2], "P3": [2, 2, 2]}
ALLOCATION = {"P0": [0, 1, 0], "P1": [2, 0, 0], "P2": [3, 0, 2], "P3": [2, 1, 1]}

PROCS = ["P0", "P1", "P2", "P3"]


def compute_need(max_need, allocation):
    return {p: [max_need[p][i] - allocation[p][i] for i in range(len(AVAILABLE))] for p in max_need}


def is_safe(available, allocation, need):
    work = list(available)
    finish = {p: False for p in PROCS}
    sequence = []
    progress = True
    while progress:
        progress = False
        for p in PROCS:
            if not finish[p] and all(need[p][i] <= work[i] for i in range(len(work))):
                for i in range(len(work)):
                    work[i] += allocation[p][i]
                finish[p] = True
                sequence.append(p)
                progress = True
    if all(finish.values()):
        return True, sequence
    return False, None


def request_resources(process, request, available, allocation, need):
    available = list(available)
    allocation = copy.deepcopy(allocation)
    need = copy.deepcopy(need)

    if any(request[i] > need[process][i] for i in range(len(request))):
        return False, "Request exceeds process's declared maximum need.", None

    if any(request[i] > available[i] for i in range(len(request))):
        return False, "Request exceeds currently available resources.", None

    for i in range(len(request)):
        available[i] -= request[i]
        allocation[process][i] += request[i]
        need[process][i] -= request[i]

    safe, sequence = is_safe(available, allocation, need)
    if safe:
        return True, "Request granted; resulting state is safe.", sequence
    else:
        return False, "Request denied: granting it would leave the system in an UNSAFE state (no safe sequence exists), even though it does not exceed Available or the process's Need.", None


if __name__ == "__main__":
    need = compute_need(MAX_NEED, ALLOCATION)
    print("Need matrix:")
    for p in PROCS:
        print(f"  {p}: {need[p]}")

    safe, seq = is_safe(AVAILABLE, ALLOCATION, need)
    print(f"\nInitial state safe? {safe}")
    print(f"A valid safe sequence: {seq}")
    assert safe

    print("\n--- Request (a): P1 requests [1, 0, 2] ---")
    granted_a, msg_a, seq_a = request_resources("P1", [1, 0, 2], AVAILABLE, ALLOCATION, need)
    print(f"Granted? {granted_a}")
    print(f"Reason: {msg_a}")
    if granted_a:
        print(f"Resulting safe sequence: {seq_a}")
    assert granted_a is True

    print("\n--- Request (b): P0 requests [2, 0, 2] ---")
    granted_b, msg_b, seq_b = request_resources("P0", [2, 0, 2], AVAILABLE, ALLOCATION, need)
    print(f"Granted? {granted_b}")
    print(f"Reason: {msg_b}")
    assert granted_b is False

    print("\nAll Banker's Algorithm checks passed.")
