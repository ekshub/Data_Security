import random
from dataclasses import dataclass

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

from paillier_pir import PaillierPublicKey, build_private_query, generate_keypair, server_answer


@dataclass(frozen=True)
class EncryptedRecord:
    nonce: bytes
    tag: bytes
    ciphertext: bytes

    def pack(self) -> bytes:
        payload = self.nonce + self.tag + self.ciphertext
        return len(payload).to_bytes(4, "big") + payload

    @staticmethod
    def unpack(record: bytes) -> "EncryptedRecord":
        payload_length = int.from_bytes(record[:4], "big")
        payload = record[4 : 4 + payload_length]
        nonce = payload[:12]
        tag = payload[12:28]
        ciphertext = payload[28:]
        return EncryptedRecord(nonce=nonce, tag=tag, ciphertext=ciphertext)


def aes_encrypt(key: bytes, plaintext: str) -> EncryptedRecord:
    nonce = get_random_bytes(12)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(plaintext.encode("utf-8"))
    return EncryptedRecord(nonce=cipher.nonce, tag=tag, ciphertext=ciphertext)


def aes_decrypt(key: bytes, record: EncryptedRecord) -> str:
    cipher = AES.new(key, AES.MODE_GCM, nonce=record.nonce)
    plaintext = cipher.decrypt_and_verify(record.ciphertext, record.tag)
    return plaintext.decode("utf-8")


def _chunk_size(public_key: PaillierPublicKey) -> int:
    return max(1, (public_key.n.bit_length() - 1) // 8)


def _bytes_to_chunks(data: bytes, chunk_size: int) -> list[int]:
    return [int.from_bytes(data[i : i + chunk_size], "big") for i in range(0, len(data), chunk_size)]


def _chunks_to_bytes(chunks: list[int], chunk_size: int, total_length: int) -> bytes:
    joined = b"".join(chunk.to_bytes(chunk_size, "big") for chunk in chunks)
    return joined[:total_length]


def server_answer_bytes(
    public_key: PaillierPublicKey,
    padded_records: list[bytes],
    encrypted_query: list[int],
) -> tuple[list[int], int, int]:
    chunk_size = _chunk_size(public_key)
    record_length = len(padded_records[0])
    chunk_columns: list[list[int]] = []

    for offset in range(0, record_length, chunk_size):
        chunk_columns.append(
            [int.from_bytes(record[offset : offset + chunk_size], "big") for record in padded_records]
        )

    encrypted_chunks = [
        server_answer(public_key, column, encrypted_query)
        for column in chunk_columns
    ]
    return encrypted_chunks, chunk_size, record_length


def demo_aes_pir() -> None:
    message_list = [
        "100",
        "200",
        "300",
        "400",
        "500",
        "600",
        "700",
        "800",
        "900",
        "1000",
    ]

    aes_key = get_random_bytes(16)
    public_key, private_key = generate_keypair(bits=1024)

    encrypted_records = [aes_encrypt(aes_key, message) for message in message_list]
    packed_records = [record.pack() for record in encrypted_records]
    chunk_size = _chunk_size(public_key)
    max_length = max(len(record) for record in packed_records)
    if max_length % chunk_size != 0:
        max_length += chunk_size - (max_length % chunk_size)
    padded_records = [record.ljust(max_length, b"\x00") for record in packed_records]

    pos = random.randint(0, len(message_list) - 1)
    encrypted_query = build_private_query(public_key, len(message_list), pos)
    encrypted_chunks, chunk_size, record_length = server_answer_bytes(
        public_key,
        padded_records,
        encrypted_query,
    )

    selected_chunks = [private_key.decrypt(chunk) for chunk in encrypted_chunks]
    selected_record_bytes = _chunks_to_bytes(selected_chunks, chunk_size, record_length)
    selected_record = EncryptedRecord.unpack(selected_record_bytes)
    result = aes_decrypt(aes_key, selected_record)

    print("服务器明文消息列表:", message_list)
    print("服务器仅保存 AES-GCM 密文记录，客户端保存对称密钥 k")
    print("客户端希望读取的位置:", pos)
    print("PIR 返回的加密分块数量:", len(encrypted_chunks))
    print("客户端解密 AES 密文得到:", result)
    print("验证结果:", result == message_list[pos])


if __name__ == "__main__":
    demo_aes_pir()
