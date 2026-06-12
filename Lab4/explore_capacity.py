from __future__ import annotations

from fhope import FHOPEClient, OPEServer


def run_capacity_experiment(capacity: int, repeat_times: int = 24) -> dict:
    client = FHOPEClient(leaf_capacity=capacity, label_stride=100)
    server = OPEServer()
    values = [10, 25, 60] + [42] * repeat_times + [5, 90]

    split_count = 0
    total_updates = 0
    max_token_width = 0

    for row_id, value in enumerate(values, start=1):
        event = client.insert(value)
        server.apply_updates(event.changed_labels)
        server.insert(row_id, event.ciphertext)

        split_count += int(event.split)
        total_updates += len(event.changed_labels)
        max_token_width = max(max_token_width, len(client.equal_tokens(42)))

    token = client.encode_range_token(20, 70)
    range_hits = len(server.range_query(token))

    return {
        "capacity": capacity,
        "repeat_times": repeat_times,
        "leaf_count": len(client.snapshot()),
        "split_count": split_count,
        "total_updates": total_updates,
        "max_equal_token_width": max_token_width,
        "range_hits": range_hits,
    }


def main() -> None:
    print("FH-OPE capacity sensitivity experiment")
    print("capacity repeat leaves splits updates max_equal_labels range_hits")
    for capacity in (2, 3, 4, 6):
        result = run_capacity_experiment(capacity)
        print(
            f"{result['capacity']:>8} "
            f"{result['repeat_times']:>6} "
            f"{result['leaf_count']:>6} "
            f"{result['split_count']:>6} "
            f"{result['total_updates']:>7} "
            f"{result['max_equal_token_width']:>16} "
            f"{result['range_hits']:>10}"
        )


if __name__ == "__main__":
    main()
