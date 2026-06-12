from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Tuple


Ciphertext = Tuple[int, int]


@dataclass
class EncodingLeaf:
    """A leaf in the mutable FH-OPE encoding tree."""

    value: int
    capacity: int
    label: int = 0
    slots: List[int] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.slots)

    @property
    def full(self) -> bool:
        return self.count >= self.capacity

    def add(self, serial: int) -> Ciphertext:
        if self.full:
            raise ValueError("cannot insert into a full leaf")
        self.slots.append(serial)
        return (self.label, serial)


@dataclass
class InsertEvent:
    value: int
    ciphertext: Ciphertext
    split: bool
    relabeled: bool
    changed_labels: List[Tuple[int, int, int, int]]


class FHOPEClient:
    """Educational reproduction of a frequency-hiding OPE encoder.

    The client keeps a mutable encoding tree. Every insertion receives a fresh
    ciphertext, so repeated plaintext values are not mapped to one fixed code.
    When all leaves for a value are full, the client splits one of those leaves
    into two adjacent leaves with the same plaintext value and relabels the
    order-preserving labels. The server only stores ciphertext tuples.
    """

    def __init__(self, leaf_capacity: int = 3, label_stride: int = 100) -> None:
        if leaf_capacity < 1:
            raise ValueError("leaf_capacity must be positive")
        if label_stride < 1:
            raise ValueError("label_stride must be positive")
        self.leaf_capacity = leaf_capacity
        self.label_stride = label_stride
        self._leaves: List[EncodingLeaf] = []
        self._serial = 0

    def bulk_insert(self, values: Iterable[int]) -> List[InsertEvent]:
        return [self.insert(value) for value in values]

    def insert(self, value: int) -> InsertEvent:
        self._serial += 1

        changed_labels: List[Tuple[int, int, int, int]] = []
        split = False
        relabeled = False

        candidate = self._find_non_full_equal_leaf(value)
        if candidate is None:
            old_serial_labels = self._current_serial_labels()
            if self._has_equal_leaf(value):
                self._split_equal_leaf(value)
                split = True
            else:
                self._insert_new_leaf(value)

            self._relabel()
            changed_labels = self._changed_serial_labels(old_serial_labels)
            relabeled = bool(changed_labels)
            candidate = self._find_non_full_equal_leaf(value)

        if candidate is None:
            raise RuntimeError("internal error: no target leaf after insert/split")

        ciphertext = candidate.add(self._serial)
        return InsertEvent(
            value=value,
            ciphertext=ciphertext,
            split=split,
            relabeled=relabeled,
            changed_labels=changed_labels,
        )

    def encode_range_token(
        self, low: Optional[int] = None, high: Optional[int] = None
    ) -> Tuple[Optional[int], Optional[int]]:
        """Return an order token suitable for server-side range filtering."""

        labels = [
            leaf.label
            for leaf in self._leaves
            if (low is None or leaf.value >= low) and (high is None or leaf.value <= high)
        ]
        if not labels:
            return None, None
        return min(labels), max(labels)

    def equal_tokens(self, value: int) -> List[int]:
        """Return all labels that may contain a value.

        Equality needs multiple labels because duplicates can be spread over
        several adjacent leaves, which is the frequency-hiding part of the demo.
        """

        return [leaf.label for leaf in self._leaves if leaf.value == value]

    def decrypt(self, ciphertext: Ciphertext) -> Optional[int]:
        label, serial = ciphertext
        for leaf in self._leaves:
            if leaf.label == label and serial in leaf.slots:
                return leaf.value
        return None

    def snapshot(self) -> List[dict]:
        return [
            {
                "index": index,
                "value": leaf.value,
                "label": leaf.label,
                "count": leaf.count,
                "capacity": leaf.capacity,
                "serials": list(leaf.slots),
            }
            for index, leaf in enumerate(self._leaves)
        ]

    def _find_non_full_equal_leaf(self, value: int) -> Optional[EncodingLeaf]:
        equal = [leaf for leaf in self._leaves if leaf.value == value and not leaf.full]
        if not equal:
            return None
        return min(equal, key=lambda leaf: leaf.count)

    def _has_equal_leaf(self, value: int) -> bool:
        return any(leaf.value == value for leaf in self._leaves)

    def _insert_new_leaf(self, value: int) -> None:
        index = 0
        while index < len(self._leaves) and self._leaves[index].value <= value:
            index += 1
        self._leaves.insert(index, EncodingLeaf(value=value, capacity=self.leaf_capacity))

    def _split_equal_leaf(self, value: int) -> None:
        equal_indexes = [
            index for index, leaf in enumerate(self._leaves) if leaf.value == value
        ]
        if not equal_indexes:
            raise ValueError("cannot split a missing value")

        source_index = max(equal_indexes, key=lambda index: self._leaves[index].count)
        source = self._leaves[source_index]
        moved = source.slots[source.count // 2 :]
        source.slots = source.slots[: source.count // 2]

        sibling = EncodingLeaf(value=value, capacity=self.leaf_capacity, slots=moved)
        self._leaves.insert(source_index + 1, sibling)

    def _relabel(self) -> None:
        for index, leaf in enumerate(self._leaves):
            leaf.label = (index + 1) * self.label_stride

    def _current_serial_labels(self) -> dict[int, Tuple[int, int]]:
        serial_labels: dict[int, Tuple[int, int]] = {}
        for leaf in self._leaves:
            for serial in leaf.slots:
                serial_labels[serial] = (leaf.value, leaf.label)
        return serial_labels

    def _changed_serial_labels(
        self, old_serial_labels: dict[int, Tuple[int, int]]
    ) -> List[Tuple[int, int, int, int]]:
        changed: List[Tuple[int, int, int, int]] = []
        for leaf in self._leaves:
            for serial in leaf.slots:
                old = old_serial_labels.get(serial)
                if old is None:
                    continue
                value, old_label = old
                if old_label != leaf.label:
                    changed.append((value, serial, old_label, leaf.label))
        return changed


class OPEServer:
    """Minimal server that stores and compares FH-OPE ciphertexts."""

    def __init__(self) -> None:
        self.rows: List[Tuple[int, Ciphertext]] = []

    def insert(self, row_id: int, ciphertext: Ciphertext) -> None:
        self.rows.append((row_id, ciphertext))

    def apply_updates(self, updates: Iterable[Tuple[int, int, int, int]]) -> None:
        update_by_serial = {
            serial: (old_label, new_label)
            for _value, serial, old_label, new_label in updates
        }
        refreshed: List[Tuple[int, Ciphertext]] = []
        for row_id, (label, serial) in self.rows:
            update = update_by_serial.get(serial)
            if update is None:
                refreshed.append((row_id, (label, serial)))
                continue

            old_label, new_label = update
            if label != old_label:
                raise ValueError(
                    f"server ciphertext label mismatch for serial {serial}: "
                    f"expected {old_label}, got {label}"
                )
            refreshed.append((row_id, (new_label, serial)))
        self.rows = refreshed

    def order_by_ciphertext(self) -> List[Tuple[int, Ciphertext]]:
        return sorted(self.rows, key=lambda row: row[1])

    def range_query(
        self, token: Tuple[Optional[int], Optional[int]]
    ) -> List[Tuple[int, Ciphertext]]:
        low_label, high_label = token
        if low_label is None or high_label is None:
            return []
        return [
            (row_id, ct)
            for row_id, ct in self.rows
            if low_label <= ct[0] <= high_label
        ]

    def equal_query(self, labels: Iterable[int]) -> List[Tuple[int, Ciphertext]]:
        label_set = set(labels)
        return [(row_id, ct) for row_id, ct in self.rows if ct[0] in label_set]
