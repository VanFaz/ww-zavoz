from random import Random


SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19)


def passes_round(p, m, b, a):
    """Стр. 1 теста. Проверка ряда z при фиксированном a."""
    z = pow(a, m, p)
    residues = [z]
    if z in (1, p - 1):
        return True, residues
    for j in range(1, b):
        z = z * z % p
        residues.append(z)
        if z == 1:
            return False, residues
        if z == p - 1:
            return True, residues
    return False, residues


def rabin_miller(p, random, trace=False, rounds=5):
    if p < 2:
        return False
    if p in SMALL_PRIMES:
        return True
    if trace:
        print("Остатки перед тестом:", *(f"{d} → {p % d}" for d in SMALL_PRIMES))
    divisor = next((d for d in SMALL_PRIMES if p % d == 0), None)
    if divisor is not None:
        if trace:
            print(f"Число составное, делитель {divisor}.")
        return False

    m, b = p - 1, 0
    while m % 2 == 0:
        m //= 2
        b += 1
    if trace:
        print(f"p − 1 = {p - 1} = 2^{b} · {m}")
    tested = set()
    for trial in range(1, rounds + 1):
        a = random.randrange(2, p - 1)
        while a in tested:
            a = random.randrange(2, p - 1)
        tested.add(a)
        passed, residues = passes_round(p, m, b, a)
        if trace:
            print(f"Раунд {trial}, a = {a}:",
                  ", ".join(f"z[{j}] = {z}" for j, z in enumerate(residues)),
                  "→ пройден" if passed else "→ число составное")
        if not passed:
            return False
    return True


def generate_prime(bits, random, trace=False):
    # «Пример поиска простого числа», стр. 1–2. Нечётный кандидат и шаг +2.
    if bits < 2:
        raise ValueError("Разрядность должна быть не меньше двух")
    while True:
        p = random.getrandbits(bits) | (1 << (bits - 1)) | 1
        if trace:
            print(f"Начальное {bits}-битное число: {p} = {p:b}₂")
        while p.bit_length() == bits:
            if trace:
                print(f"\np = {p}")
            if rabin_miller(p, random, trace):
                return p
            p += 2
            if trace:
                print(f"Прибавляем 2, следующий кандидат {p}.")


if __name__ == "__main__":
    result = generate_prime(21, Random(4), trace=True)
    print(f"\nОтвет: {result}, {result.bit_length()} бит, вероятно простое.")
    print("Для фиксированного составного числа вероятность пройти пять раундов ≤ 1/1024.")
