from __future__ import annotations

from fhope import FHOPEClient, OPEServer


def print_tree(client: FHOPEClient) -> None:
    print("  encoding tree:")
    for leaf in client.snapshot():
        fill = f"{leaf['count']}/{leaf['capacity']}"
        serials = ",".join(str(serial) for serial in leaf["serials"])
        print(
            "    "
            f"leaf#{leaf['index']:02d} "
            f"value={leaf['value']:>3} "
            f"label={leaf['label']:>4} "
            f"fill={fill:<3} "
            f"serials=[{serials}]"
        )


def print_event(step: int, event) -> None:
    ct_label, ct_serial = event.ciphertext
    print(
        f"\n[{step:02d}] insert value={event.value} "
        f"=> ciphertext=(label={ct_label}, serial={ct_serial})"
    )
    if event.split:
        print("  split: all leaves for this value were full; created an adjacent leaf")
    if event.relabeled:
        print("  relabel: encoding labels were refreshed to preserve order")
    if event.changed_labels:
        print("  updated old ciphertext labels:")
        for value, serial, old_label, new_label in event.changed_labels:
            print(
                f"    value={value} serial={serial}: "
                f"label {old_label} -> {new_label}"
            )


def main() -> None:
    client = FHOPEClient(leaf_capacity=3, label_stride=100)
    server = OPEServer()

    repeated_value = 42
    values = [10, 25, 60] + [repeated_value] * 12 + [5, 90]

    print("FH-OPE repeated-value insertion experiment")
    print(f"leaf capacity = {client.leaf_capacity}")
    print(f"repeated plaintext value = {repeated_value}")

    for row_id, value in enumerate(values, start=1):
        event = client.insert(value)
        server.apply_updates(event.changed_labels)
        server.insert(row_id, event.ciphertext)
        print_event(row_id, event)
        print_tree(client)

        if value == repeated_value:
            labels = client.equal_tokens(repeated_value)
            matches = server.equal_query(labels)
            print(f"  equality token labels for {repeated_value}: {labels}")
            print(f"  server equality hits: {[row_id for row_id, _ in matches]}")

    token = client.encode_range_token(20, 70)
    result = server.range_query(token)
    ordered = server.order_by_ciphertext()

    print("\nFinal order by ciphertext label:")
    print("  " + " ".join(f"row{row_id}:{ct}" for row_id, ct in ordered))

    print("\nRange query demo: 20 <= plaintext <= 70")
    print(f"  range token labels: {token}")
    print(f"  server candidate rows: {[row_id for row_id, _ in result]}")

    print("\nClient-side decryption check:")
    for row_id, ciphertext in ordered:
        print(f"  row{row_id:02d} ciphertext={ciphertext} -> {client.decrypt(ciphertext)}")


if __name__ == "__main__":
    main()
