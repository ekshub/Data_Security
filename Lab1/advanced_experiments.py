from time import perf_counter

from aes_pir_extension import EncryptedRecord, aes_decrypt, aes_encrypt
from Crypto.Random import get_random_bytes
from paillier_pir import build_private_query, generate_keypair, server_answer


def verify_homomorphic_properties() -> None:
    public_key, private_key = generate_keypair(bits=512)
    m1 = 123
    m2 = 456
    scalar = 7

    c1 = public_key.encrypt(m1)
    c2 = public_key.encrypt(m2)

    add_result = private_key.decrypt(public_key.add(c1, c2))
    scalar_result = private_key.decrypt(public_key.scalar_mul(c1, scalar))

    print("[1] Homomorphic property verification")
    print(f"    D(E({m1}) * E({m2})) = {add_result}, expected {m1 + m2}")
    print(f"    D(E({m1})^{scalar}) = {scalar_result}, expected {m1 * scalar}")
    print(f"    passed: {add_result == m1 + m2 and scalar_result == m1 * scalar}")


def verify_all_positions() -> None:
    messages = [100 + i * 37 for i in range(20)]
    public_key, private_key = generate_keypair(bits=512)

    results = []
    for index, expected in enumerate(messages):
        encrypted_query = build_private_query(public_key, len(messages), index)
        encrypted_answer = server_answer(public_key, messages, encrypted_query)
        results.append(private_key.decrypt(encrypted_answer) == expected)

    print("\n[2] Full-position PIR correctness test")
    print(f"    tested positions: {len(messages)}")
    print(f"    passed: {all(results)}")


def privacy_randomness_demo() -> None:
    public_key, private_key = generate_keypair(bits=512)
    length = 8
    index = 3

    query_a = build_private_query(public_key, length, index)
    query_b = build_private_query(public_key, length, index)
    decrypted_a = [private_key.decrypt(cipher) for cipher in query_a]
    same_ciphertext_count = sum(left == right for left, right in zip(query_a, query_b))

    print("\n[3] Query privacy and encryption randomness demo")
    print(f"    decrypted query vector for local verification: {decrypted_a}")
    print(f"    same-position query generated twice, equal ciphertext count: {same_ciphertext_count}/{length}")
    print("    observation: repeated encryption of the same 0/1 selector still produces different ciphertexts.")


def benchmark_pir() -> None:
    sizes = [10, 50, 100]
    key_bits = 512
    rounds = 5
    public_key, private_key = generate_keypair(bits=key_bits)

    print("\n[4] PIR performance benchmark")
    print("    size | avg_query_ms | avg_server_ms | avg_decrypt_ms | all_passed")
    for size in sizes:
        messages = [i + 1 for i in range(size)]
        query_total = 0.0
        server_total = 0.0
        decrypt_total = 0.0
        passed = True

        for round_index in range(rounds):
            index = (round_index * 17 + 3) % size

            start = perf_counter()
            encrypted_query = build_private_query(public_key, size, index)
            query_total += perf_counter() - start

            start = perf_counter()
            encrypted_answer = server_answer(public_key, messages, encrypted_query)
            server_total += perf_counter() - start

            start = perf_counter()
            result = private_key.decrypt(encrypted_answer)
            decrypt_total += perf_counter() - start
            passed = passed and (result == messages[index])

        print(
            f"    {size:>4} |"
            f" {query_total / rounds * 1000:>12.2f} |"
            f" {server_total / rounds * 1000:>13.2f} |"
            f" {decrypt_total / rounds * 1000:>14.2f} |"
            f" {passed}"
        )


def aes_gcm_tamper_demo() -> None:
    key = get_random_bytes(16)
    record = aes_encrypt(key, "secret message")
    tampered_ciphertext = bytes([record.ciphertext[0] ^ 1]) + record.ciphertext[1:]
    tampered_record = EncryptedRecord(
        nonce=record.nonce,
        tag=record.tag,
        ciphertext=tampered_ciphertext,
    )

    tamper_detected = False
    try:
        aes_decrypt(key, tampered_record)
    except ValueError:
        tamper_detected = True

    print("\n[5] AES-GCM tamper detection")
    print(f"    tamper detected: {tamper_detected}")


def main() -> None:
    verify_homomorphic_properties()
    verify_all_positions()
    privacy_randomness_demo()
    benchmark_pir()
    aes_gcm_tamper_demo()


if __name__ == "__main__":
    main()
