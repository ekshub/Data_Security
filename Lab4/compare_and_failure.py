from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterable, List, Tuple

from fhope import FHOPEClient, OPEServer


Ciphertext = Tuple[int, int]


@dataclass
class DeterministicOPE:
    """Tiny deterministic OPE baseline for leakage comparison."""

    stride: int = 100

    def __post_init__(self) -> None:
        self._serial = 0
        self.rows: List[Tuple[int, Ciphertext]] = []

    def insert(self, row_id: int, value: int) -> Ciphertext:
        self._serial += 1
        ciphertext = (self.label_for(value), self._serial)
        self.rows.append((row_id, ciphertext))
        return ciphertext

    def label_for(self, value: int) -> int:
        return value * self.stride


def label_histogram(rows: Iterable[Tuple[int, Ciphertext]]) -> Counter[int]:
    return Counter(label for _row_id, (label, _serial) in rows)


def peak_ratio(max_bucket: int, true_frequency: int) -> float:
    if true_frequency == 0:
        return 0.0
    return max_bucket / true_frequency


def update_amplification(total_updates: int, inserts: int) -> float:
    if inserts == 0:
        return 0.0
    return total_updates / inserts


def run_baseline_comparison() -> dict:
    values = [10, 25, 60] + [42] * 12 + [5, 90]

    deterministic = DeterministicOPE()
    for row_id, value in enumerate(values, start=1):
        deterministic.insert(row_id, value)
    deterministic_hist = label_histogram(deterministic.rows)

    fhope = FHOPEClient(leaf_capacity=3, label_stride=100)
    server = OPEServer()
    split_count = 0
    total_updates = 0
    for row_id, value in enumerate(values, start=1):
        event = fhope.insert(value)
        server.apply_updates(event.changed_labels)
        server.insert(row_id, event.ciphertext)
        split_count += int(event.split)
        total_updates += len(event.changed_labels)

    deterministic_42_labels = [deterministic.label_for(42)]
    fhope_42_labels = fhope.equal_tokens(42)
    fhope_hist = label_histogram(server.rows)
    true_frequency = values.count(42)

    return {
        "det_42_labels": len(deterministic_42_labels),
        "det_max_bucket": deterministic_hist[deterministic_42_labels[0]],
        "det_peak_ratio": peak_ratio(
            deterministic_hist[deterministic_42_labels[0]], true_frequency
        ),
        "det_updates": 0,
        "det_update_amplification": 0.0,
        "fhope_42_labels": len(fhope_42_labels),
        "fhope_max_bucket": max(fhope_hist[label] for label in fhope_42_labels),
        "fhope_peak_ratio": peak_ratio(
            max(fhope_hist[label] for label in fhope_42_labels), true_frequency
        ),
        "fhope_splits": split_count,
        "fhope_updates": total_updates,
        "fhope_update_amplification": update_amplification(total_updates, len(values)),
        "fhope_labels": fhope_42_labels,
    }


def run_multi_hot_comparison() -> dict:
    values = [10, 25, 60] + [42] * 12 + [25] * 8 + [60] * 5 + [5, 90]
    hot_values = [25, 42, 60]

    deterministic = DeterministicOPE()
    for row_id, value in enumerate(values, start=1):
        deterministic.insert(row_id, value)
    deterministic_hist = label_histogram(deterministic.rows)

    fhope = FHOPEClient(leaf_capacity=3, label_stride=100)
    server = OPEServer()
    total_updates = 0
    updates_by_value: Counter[int] = Counter()
    splits_by_value: Counter[int] = Counter()
    for row_id, value in enumerate(values, start=1):
        event = fhope.insert(value)
        server.apply_updates(event.changed_labels)
        server.insert(row_id, event.ciphertext)
        total_updates += len(event.changed_labels)
        updates_by_value.update(update[0] for update in event.changed_labels)
        if event.split:
            splits_by_value[value] += 1

    fhope_hist = label_histogram(server.rows)
    rows = []
    for value in hot_values:
        true_frequency = values.count(value)
        deterministic_label = deterministic.label_for(value)
        fhope_labels = fhope.equal_tokens(value)
        fhope_max_bucket = max(fhope_hist[label] for label in fhope_labels)
        rows.append(
            {
                "value": value,
                "true_frequency": true_frequency,
                "det_labels": 1,
                "det_max_bucket": deterministic_hist[deterministic_label],
                "det_peak_ratio": peak_ratio(
                    deterministic_hist[deterministic_label], true_frequency
                ),
                "fhope_labels": len(fhope_labels),
                "fhope_max_bucket": fhope_max_bucket,
                "fhope_peak_ratio": peak_ratio(fhope_max_bucket, true_frequency),
                "fhope_updates": updates_by_value[value],
                "fhope_splits": splits_by_value[value],
            }
        )

    return {
        "inserts": len(values),
        "updates": total_updates,
        "update_amplification": update_amplification(total_updates, len(values)),
        "rows": rows,
    }


def run_missing_update_demo() -> dict:
    values = [10, 25, 60] + [42] * 4
    client = FHOPEClient(leaf_capacity=3, label_stride=100)
    server = OPEServer()

    skipped_step = None
    skipped_updates = []
    for row_id, value in enumerate(values, start=1):
        event = client.insert(value)
        if event.split and skipped_step is None:
            skipped_step = row_id
            skipped_updates = event.changed_labels
        else:
            server.apply_updates(event.changed_labels)
        server.insert(row_id, event.ciphertext)

    equal_labels = client.equal_tokens(42)
    equal_rows = [row_id for row_id, _ct in server.equal_query(equal_labels)]
    decrypt_failures = [
        row_id
        for row_id, ciphertext in server.order_by_ciphertext()
        if client.decrypt(ciphertext) is None
    ]
    stale_rows = [
        row_id
        for row_id, (label, serial) in server.rows
        if any(serial == update[1] and label == update[2] for update in skipped_updates)
    ]

    return {
        "skipped_step": skipped_step,
        "skipped_updates": len(skipped_updates),
        "equal_labels": equal_labels,
        "equal_rows": equal_rows,
        "stale_rows": stale_rows,
        "decrypt_failures": decrypt_failures,
    }


def main() -> None:
    baseline = run_baseline_comparison()
    print("Deterministic OPE vs FH-OPE leakage comparison")
    print(
        "scheme labels_for_42 max_single_label_freq peak_ratio "
        "splits updates update_amp label_set"
    )
    print(
        "deterministic "
        f"{baseline['det_42_labels']:>13} "
        f"{baseline['det_max_bucket']:>21} "
        f"{baseline['det_peak_ratio']:>10.2f} "
        f"{0:>6} "
        f"{baseline['det_updates']:>7} "
        f"{baseline['det_update_amplification']:>10.2f} "
        "[single]"
    )
    print(
        "fhope         "
        f"{baseline['fhope_42_labels']:>13} "
        f"{baseline['fhope_max_bucket']:>21} "
        f"{baseline['fhope_peak_ratio']:>10.2f} "
        f"{baseline['fhope_splits']:>6} "
        f"{baseline['fhope_updates']:>7} "
        f"{baseline['fhope_update_amplification']:>10.2f} "
        f"{baseline['fhope_labels']}"
    )

    multi_hot = run_multi_hot_comparison()
    print("\nMulti-hot plaintext comparison")
    print(
        "value true_freq det_labels det_max det_peak "
        "fhope_labels fhope_max fhope_peak fhope_splits fhope_updates"
    )
    for row in multi_hot["rows"]:
        print(
            f"{row['value']:>5} "
            f"{row['true_frequency']:>9} "
            f"{row['det_labels']:>10} "
            f"{row['det_max_bucket']:>7} "
            f"{row['det_peak_ratio']:>8.2f} "
            f"{row['fhope_labels']:>12} "
            f"{row['fhope_max_bucket']:>9} "
            f"{row['fhope_peak_ratio']:>10.2f} "
            f"{row['fhope_splits']:>12} "
            f"{row['fhope_updates']:>13}"
        )
    print(
        "multi_hot_update_amplification "
        f"{multi_hot['updates']}/{multi_hot['inserts']}="
        f"{multi_hot['update_amplification']:.2f}"
    )

    missing = run_missing_update_demo()
    print("\nMissing update consistency demo")
    print(f"skipped split step: {missing['skipped_step']}")
    print(f"skipped update records: {missing['skipped_updates']}")
    print(f"client equality labels for 42: {missing['equal_labels']}")
    print(f"server equality rows after missing update: {missing['equal_rows']}")
    print(f"rows left at stale labels: {missing['stale_rows']}")
    print(f"rows that fail client decrypt: {missing['decrypt_failures']}")


if __name__ == "__main__":
    main()
