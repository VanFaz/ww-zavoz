import random


SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19)
ROUNDS = 5


def rabin_miller(p, trace=False):
    if p < 2:
        return False
    if p in SMALL_PRIMES:
        return True

    for divisor in SMALL_PRIMES:
        remainder = p % divisor
        if trace:
            print(f"  {p} mod {divisor} = {remainder}")
        if remainder == 0:
            if trace:
                print(f"  Делится на {divisor}, число составное.")
            return False

    m = p - 1
    b = 0
    while m % 2 == 0:
        m //= 2
        b += 1
    if trace:
        print(f"  p − 1 = {p - 1} = 2^{b} · {m}")

    bases = set()
    for round_number in range(1, ROUNDS + 1):
        a = random.randint(2, p - 2)
        while a in bases:
            a = random.randint(2, p - 2)
        bases.add(a)

        z = pow(a, m, p)
        if trace:
            print(f"  Раунд {round_number}: a = {a}, z₀ = {z}")
        if z in (1, p - 1):
            continue

        for j in range(1, b):
            z = z * z % p
            if trace:
                print(f"    z{j} = {z}")
            if z == p - 1:
                break
            if z == 1:
                if trace:
                    print("  Получили 1 после возведения в квадрат. Число составное.")
                return False
        else:
            if trace:
                print("  В ряду не встретилось p − 1. Число составное.")
            return False

    return True


def generate_prime(bits, trace=False):
    if bits < 2:
        raise ValueError("Разрядность должна быть не меньше двух.")

    while True:
        p = random.getrandbits(bits) | (1 << (bits - 1)) | 1
        if trace:
            print(f"Начальный кандидат: {p} = {p:b}₂")
        while p.bit_length() == bits:
            if trace:
                print(f"\nПроверяем p = {p}")
            if rabin_miller(p, trace):
                return p
            p += 2


if __name__ == "__main__":
    # Фиксируем начальное состояние для повтора вычислений из конспекта.
    random.seed(4)
    bits = 21
    p = generate_prime(bits, trace=True)
    print(f"\nРезультат: p = {p} = {p:b}₂, длина {p.bit_length()} бит.")
    print(f"Все {ROUNDS} раундов пройдены: p вероятно простое.")
    print(f"Для составного числа вероятность пройти все проверки ≤ 1/{4 ** ROUNDS}.")
