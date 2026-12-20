from math import gcd
from random import Random

from sympy import factorint, totient

from rabin_miller import generate_prime


def experiment(bits, seed):
    rng = Random(seed)
    start = Random(seed).getrandbits(bits) | (1 << (bits - 1)) | 1
    p = generate_prime(bits, rng)
    k = p - 1
    # Стр. 1 примера Wolfram: FactorInteger[k], затем EulerPhi[k].
    mn = sorted((int(prime), int(exponent)) for prime, exponent in factorint(k).items())
    pi = [prime for prime, _ in mn]
    ki = [k // prime for prime in pi]
    kp = int(totient(k))
    print(f"\n{bits} бит. Первый нечётный кандидат: {start}")
    print(f"После Миллера — Рабина: p = {p}, прибавлений 2: {(p - start) // 2}")
    print(f"k = {k}\nmn = {mn}\npi = {pi}\ns = {len(pi)}\nki = {ki}")
    print(f"kp = {kp}, kp / k = {kp / k:.3f}")

    # Стр. 2–3. Проверка всех g^ki по модулю p и НОД(t, k).
    g = 3
    while True:
        aki = [pow(g, exponent, p) for exponent in ki]
        print(f"Кандидат g = {g}, aki = {aki}, есть 1: {1 in aki}")
        if 1 not in aki:
            break
        g += 1
    t = rng.randint(k // 2, k)
    while gcd(t, k) != 1:
        t = rng.randint(k // 2, k)
    print(f"t = {t}, НОД(t, k) = {gcd(t, k)}, новый корень = {pow(g, t, p)}")

    a, b = rng.randint(2, p - 2), rng.randint(2, p - 2)
    A, B = pow(g, a, p), pow(g, b, p)
    alice, bob = pow(B, a, p), pow(A, b, p)
    print(f"a = {a}\nb = {b}\nA = {A}\nB = {B}")
    print(f"K_A = {alice}\nK_B = {bob}")
    print("Ключи совпали:", alice == bob)
    return p, g, alice, a, b, t


if __name__ == "__main__":
    experiment(6, 41)
    experiment(1024, 14)
