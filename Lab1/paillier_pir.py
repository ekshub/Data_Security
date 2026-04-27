import math
import random
import secrets
from dataclasses import dataclass


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b)


def _is_probable_prime(n: int, rounds: int = 20) -> bool:
    if n < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if n in small_primes:
        return True
    if any(n % p == 0 for p in small_primes):
        return False

    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2

    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def _generate_prime(bits: int) -> int:
    while True:
        candidate = secrets.randbits(bits)
        candidate |= (1 << (bits - 1)) | 1
        if _is_probable_prime(candidate):
            return candidate


@dataclass(frozen=True)
class PaillierPublicKey:
    n: int
    g: int

    @property
    def n_square(self) -> int:
        return self.n * self.n

    def encrypt(self, message: int) -> int:
        if not 0 <= message < self.n:
            raise ValueError(f"message must satisfy 0 <= message < n, got {message}")

        while True:
            r = secrets.randbelow(self.n - 1) + 1
            if math.gcd(r, self.n) == 1:
                break
        return (pow(self.g, message, self.n_square) * pow(r, self.n, self.n_square)) % self.n_square

    def add(self, left_cipher: int, right_cipher: int) -> int:
        return (left_cipher * right_cipher) % self.n_square

    def scalar_mul(self, cipher: int, scalar: int) -> int:
        if scalar < 0:
            raise ValueError("this demo only uses non-negative plaintext scalars")
        return pow(cipher, scalar, self.n_square)


@dataclass(frozen=True)
class PaillierPrivateKey:
    public_key: PaillierPublicKey
    lam: int
    mu: int

    def decrypt(self, cipher: int) -> int:
        n = self.public_key.n
        n_square = self.public_key.n_square
        x = pow(cipher, self.lam, n_square)
        l_value = (x - 1) // n
        return (l_value * self.mu) % n


def generate_keypair(bits: int = 512) -> tuple[PaillierPublicKey, PaillierPrivateKey]:
    if bits < 128:
        raise ValueError("bits should be at least 128 for this demo")

    half = bits // 2
    while True:
        p = _generate_prime(half)
        q = _generate_prime(bits - half)
        if p == q:
            continue
        n = p * q
        if math.gcd(n, (p - 1) * (q - 1)) == 1:
            break

    g = n + 1
    public_key = PaillierPublicKey(n=n, g=g)
    lam = _lcm(p - 1, q - 1)
    l_value = (pow(g, lam, public_key.n_square) - 1) // n
    mu = pow(l_value, -1, n)
    private_key = PaillierPrivateKey(public_key=public_key, lam=lam, mu=mu)
    return public_key, private_key


def build_private_query(public_key: PaillierPublicKey, length: int, index: int) -> list[int]:
    if not 0 <= index < length:
        raise IndexError("index is outside the server message list")
    return [public_key.encrypt(1 if i == index else 0) for i in range(length)]


def server_answer(public_key: PaillierPublicKey, messages: list[int], encrypted_query: list[int]) -> int:
    if len(messages) != len(encrypted_query):
        raise ValueError("messages and encrypted query must have the same length")

    answer = 1
    for message, encrypted_selector in zip(messages, encrypted_query):
        answer = public_key.add(answer, public_key.scalar_mul(encrypted_selector, message))
    return answer


def demo_basic_pir() -> None:
    message_list = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]
    public_key, private_key = generate_keypair(bits=512)

    pos = random.randint(0, len(message_list) - 1)
    encrypted_query = build_private_query(public_key, len(message_list), pos)
    encrypted_answer = server_answer(public_key, message_list, encrypted_query)
    result = private_key.decrypt(encrypted_answer)

    print("服务器消息列表:", message_list)
    print("客户端希望读取的位置:", pos)
    print("服务器返回的 Paillier 密文:", encrypted_answer)
    print("客户端解密得到的数值:", result)
    print("验证结果:", result == message_list[pos])


if __name__ == "__main__":
    demo_basic_pir()
