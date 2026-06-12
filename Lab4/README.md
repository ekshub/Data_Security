# Lab4 FH-OPE Reproduction

This folder contains an educational reproduction of the frequency-hiding
order-preserving encryption idea in section 6.3.3.

## Files

- `fhope.py`: FH-OPE client-side encoding tree and a minimal server.
- `client.py`: experiment script that repeatedly inserts the same plaintext
  value and prints leaf splitting plus ciphertext-label updates.

## Run

```powershell
python client.py
```

## Experiment Design

The client maintains a mutable order-preserving encoding tree. Each plaintext
value is stored in one or more adjacent leaves. A leaf has limited capacity.
When the same plaintext value is inserted many times and all leaves for that
value become full, the client splits one leaf into two adjacent leaves with the
same plaintext value.

Every insertion receives a fresh ciphertext tuple:

```text
(order_preserving_label, insertion_serial)
```

Therefore, repeated plaintext values are not represented by one fixed
ciphertext. This hides exact frequency better than deterministic OPE. When a
split changes labels, the client emits update information, and the server
refreshes old ciphertext labels through `OPEServer.apply_updates`.

In `client.py`, the value `42` is inserted 12 times. The output shows:

- the encoding tree before and after splits;
- multiple adjacent leaves containing the same plaintext value;
- relabel/update operations for old ciphertexts;
- equality tokens containing multiple labels for one plaintext value;
- final range query and decryption checks.
