import random
from math import gcd, prod

from rabin_miller import generate_prime, rabin_miller


def factor_small(n):
    """Разложение небольшого множителя пробным делением."""
    factors = {}
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            n //= divisor
        divisor += 1
    if n > 1:
        factors[n] = 1
    return factors


def generate_p(bits):
    if bits == 6:
        p = generate_prime(bits)
        return p, factor_small(p - 1), None

    # Та же форма, что в образце: p = 2cq + 1, q имеет bits − 12 бит.
    while True:
        q = generate_prime(bits - 12)
        min_c = ((1 << (bits - 1)) - 2) // (2 * q) + 1
        max_c = ((1 << bits) - 2) // (2 * q)
        for c in range(min_c, max_c + 1):
            p = 2 * c * q + 1
            if rabin_miller(p):
                factors = factor_small(2 * c)
                factors[q] = 1
                return p, factors, c


def exchange(bits):
    p, factors, c = generate_p(bits)
    k = p - 1
    pi = sorted(factors)
    ki = [k // divisor for divisor in pi]
    kp = prod((d - 1) * d ** (factors[d] - 1) for d in pi)

    for g in range(3, p):
        aki = [pow(g, exponent, p) for exponent in ki]
        if 1 not in aki:
            break
    else:
        raise ArithmeticError("Не найден первообразный корень.")

    t = random.randint(k // 2, k)
    while gcd(t, k) != 1:
        t = random.randint(k // 2, k)
    new_g = pow(g, t, p)

    a = random.randint(2, p - 2)
    b = random.randint(2, p - 2)
    A = pow(g, a, p)
    B = pow(g, b, p)
    K_A = pow(B, a, p)
    K_B = pow(A, b, p)

    print(f"\nДлина p: {p.bit_length()} бит")
    print("p =", p)
    if c is not None:
        print(f"p = 2cq + 1, c = {c}")
        print("q =", (p - 1) // (2 * c))
    print("k = p − 1 =", k)
    print("mn, разложение k =", sorted(factors.items()))
    print("pi, простые делители =", pi)
    print("s, число простых делителей =", len(pi))
    print("ki = k / pi:", ki)
    print("kp = φ(k) =", kp)
    print(f"kp / k = {kp / k:.3f}")
    print("Первообразный корень g =", g)
    print("aki = g^ki mod p:", aki)
    print("Есть 1:", 1 in aki)
    print("t =", t)
    print("НОД(t, k) =", gcd(t, k))
    print("Новый первообразный корень g^t mod p =", new_g)
    print("Закрытая степень Алисы a =", a)
    print("Закрытая степень Боба b =", b)
    print("Открытый ключ Алисы A =", A)
    print("Открытый ключ Боба B =", B)
    print("Общий ключ Алисы K_A =", K_A)
    print("Общий ключ Боба K_B =", K_B)
    print("Ключи совпадают:", K_A == K_B)


if __name__ == "__main__":
    # Два воспроизводимых учебных прогона.
    random.seed(41)
    for bits in (6, 1024):
        exchange(bits)
