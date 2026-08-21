PAGE_SIZE = 1024
PAGE_TABLE = {0: 5, 1: 2, 2: 9, 3: 1}
SEGMENT_TABLE = {0: (1000, 400), 1: (2200, 300), 2: (500, 150)}  # {segment: (base, limit)}


def translate_paged(logical_address):
    page_number = logical_address // PAGE_SIZE
    offset = logical_address % PAGE_SIZE
    if page_number not in PAGE_TABLE:
        return None, f"PAGE FAULT: page {page_number} (from address {logical_address}) not in page table."
    frame = PAGE_TABLE[page_number]
    physical_address = frame * PAGE_SIZE + offset
    return physical_address, f"address {logical_address} -> page {page_number}, offset {offset}, frame {frame} -> physical {physical_address}"


def translate_segmented(segment, offset):
    if segment not in SEGMENT_TABLE:
        return None, f"SEGMENTATION FAULT: segment {segment} does not exist."
    base, limit = SEGMENT_TABLE[segment]
    if offset >= limit:
        return None, f"SEGMENTATION FAULT: offset {offset} >= limit {limit} for segment {segment}."
    physical_address = base + offset
    return physical_address, f"(segment {segment}, offset {offset}) -> base {base} -> physical {physical_address}"


if __name__ == "__main__":
    print("--- Paged address translation ---")
    paged_addresses = [260, 1500, 3000, 5000]
    paged_results = {}
    for addr in paged_addresses:
        phys, msg = translate_paged(addr)
        paged_results[addr] = phys
        print(f"  {msg}")

    print("\n--- Segmented address translation ---")
    seg_addresses = [(0, 150), (1, 350), (2, 100)]
    seg_results = {}
    for seg, off in seg_addresses:
        phys, msg = translate_segmented(seg, off)
        seg_results[(seg, off)] = phys
        print(f"  {msg}")

    print("\n--- Verification against required exact values ---")
    expected_paged = {260: 5380, 1500: 2524, 3000: 10168, 5000: None}
    for addr, expected in expected_paged.items():
        actual = paged_results[addr]
        status = "OK" if actual == expected else "MISMATCH"
        print(f"  addr {addr}: got {actual}, expected {expected} -> {status}")
        assert actual == expected

    expected_seg = {(0, 150): 1150, (1, 350): None, (2, 100): 600}
    for key, expected in expected_seg.items():
        actual = seg_results[key]
        status = "OK" if actual == expected else "MISMATCH"
        print(f"  {key}: got {actual}, expected {expected} -> {status}")
        assert actual == expected

    print("\nAll paging/segmentation translation checks passed.")
