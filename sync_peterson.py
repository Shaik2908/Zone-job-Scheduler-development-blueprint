import threading
import time

START_VALUE = 100
SUBTRACT_AMOUNT = 40
ADD_AMOUNT = 25
EXPECTED = START_VALUE - SUBTRACT_AMOUNT + ADD_AMOUNT  
SLEEP = 0.001

def run_unsynchronized():
    counter = {"value": START_VALUE}

    def subtract():
        temp = counter["value"]
        time.sleep(SLEEP)
        counter["value"] = temp - SUBTRACT_AMOUNT

    def add():
        temp = counter["value"]
        time.sleep(SLEEP)
        counter["value"] = temp + ADD_AMOUNT

    t1 = threading.Thread(target=subtract)
    t2 = threading.Thread(target=add)
    t1.start(); t2.start()
    t1.join(); t2.join()
    return counter["value"]

class Peterson:
    def __init__(self):
        self.flag = [False, False]  
        self.turn = 0  

    def lock(self, i):
        other = 1 - i
        self.flag[i] = True
        self.turn = other
        while self.flag[other] and self.turn == other:
            pass  

    def unlock(self, i):
        self.flag[i] = False


def run_peterson():
    counter = {"value": START_VALUE}
    pl = Peterson()

    def subtract():
        pl.lock(0)
        temp = counter["value"]
        time.sleep(SLEEP)
        counter["value"] = temp - SUBTRACT_AMOUNT
        pl.unlock(0)

    def add():
        pl.lock(1)
        temp = counter["value"]
        time.sleep(SLEEP)
        counter["value"] = temp + ADD_AMOUNT
        pl.unlock(1)

    t1 = threading.Thread(target=subtract)
    t2 = threading.Thread(target=add)
    t1.start(); t2.start()
    t1.join(); t2.join()
    return counter["value"]


if __name__ == "__main__":
    print(f"Expected correct final value: {EXPECTED}\n")

    print("--- Unsynchronized runs (race condition demo) ---")
    unsync_results = []
    for i in range(5):
        v = run_unsynchronized()
        unsync_results.append(v)
        print(f"Run {i+1}: final value = {v}")
    all_correct_unsync = all(v == EXPECTED for v in unsync_results)
    print(f"All runs == {EXPECTED}? {all_correct_unsync} (expect False -> race observed)")

    print("\n--- Peterson's-Algorithm-protected runs ---")
    peterson_results = []
    for i in range(5):
        v = run_peterson()
        peterson_results.append(v)
        print(f"Run {i+1}: final value = {v}")
    all_correct_peterson = all(v == EXPECTED for v in peterson_results)
    print(f"All runs == {EXPECTED}? {all_correct_peterson} (expect True)")

    print("\n--- Verification ---")
    assert not all_correct_unsync, "Race condition was not observed - increase SLEEP or retry."
    assert all_correct_peterson, "Peterson's algorithm did not protect all runs!"
    print("Race demonstrated unsynchronized; Peterson's algorithm produced 85 on all 5 runs.")
