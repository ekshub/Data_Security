import random
from typing import Iterable, List, Sequence


P = 1_000_000_007


def quickpower(a: int, b: int, p: int = P) -> int:
    """Return a^b mod p."""
    a %= p
    ans = 1
    while b:
        if b & 1:
            ans = (ans * a) % p
        b >>= 1
        a = (a * a) % p
    return ans


def get_polynomial(x0: int, degree: int, p: int = P, name: str = "") -> List[int]:
    """Build a random polynomial whose constant term is x0."""
    coefficients = [x0 % p]
    for _ in range(degree):
        coefficients.append(random.randrange(0, p))

    label = f"f{name}" if name else "f"
    items = [str(coefficients[0])]
    for i in range(1, degree + 1):
        items.append(f"{coefficients[i]}x^{i}")
    print(f"{label}=" + "+".join(items))
    return coefficients


def count_polynomial(f: Sequence[int], x: int, p: int = P) -> int:
    """Evaluate polynomial f at x in finite field Z_p."""
    ans = 0
    for i, coefficient in enumerate(f):
        ans = (ans + coefficient * quickpower(x, i, p)) % p
    return ans


def restructure_polynomial(x: Sequence[int], fx: Sequence[int], t: int, p: int = P) -> int:
    """Reconstruct f(0) from t Shamir shares by Lagrange interpolation."""
    if len(x) < t or len(fx) < t:
        raise ValueError("not enough shares to reconstruct the secret")

    ans = 0
    for i in range(t):
        basis = 1
        for j in range(t):
            if i == j:
                continue
            denominator = (x[i] - x[j]) % p
            basis = (-basis * x[j] * quickpower(denominator, p - 2, p)) % p
        ans = (ans + basis * (fx[i] % p)) % p
    return ans


def share_secret(secret: int, threshold: int = 2, n: int = 3, p: int = P, name: str = "") -> List[int]:
    """Split one secret into n shares under a (threshold, n) scheme."""
    polynomial = get_polynomial(secret, threshold - 1, p, name)
    return [count_polynomial(polynomial, i, p) for i in range(1, n + 1)]


def reconstruct_secret(xs: Sequence[int], ys: Sequence[int], p: int = P) -> int:
    """Reconstruct a secret from the provided shares."""
    return restructure_polynomial(xs, ys, len(xs), p)


def sum_vectors(vectors: Iterable[Sequence[int]], p: int = P) -> List[int]:
    """Add vectors componentwise in Z_p."""
    result = None
    for vector in vectors:
        if result is None:
            result = [0] * len(vector)
        if len(vector) != len(result):
            raise ValueError("vectors must have the same length")
        for i, value in enumerate(vector):
            result[i] = (result[i] + value) % p
    return result or []
