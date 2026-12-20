from random import Random

from rabin_miller import rabin_miller

def next_prime(n):
    # Пример 1-1. Следующие нечётные числа и десять раундов Миллера — Рабина.
    if n < 2:
        return 2
    rng = Random(7)
    p = (n + 1) | 1
    while not rabin_miller(p, rng, trace=True, rounds=10):
        p += 2
    return p


def proba(a, b, p):
    # Приложение 2, п. 1. x начинается с 1, y начинается с 0.
    for x in range(1, p):
        y2 = (x**3 + a * x + b) % p
        for y in range(p):
            if y**2 % p == y2:
                return x, y
    raise ArithmeticError("Не нашлась точка с положительной абсциссой")


def add(P, Q, a, p):
    # Стр. 2. Нейтральная точка E, противоположные точки, сложение и удвоение.
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if P == Q:
        k = (3 * x1**2 + a) * pow(2 * y1, -1, p) % p
    else:
        k = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x = (k**2 - x1 - x2) % p
    y = (k * (x1 - x) - y1) % p
    return x, y


def display(point):
    return "E" if point is None else str(point)


def porjadok(a, b, p):
    # Приложение 2, п. 3. Прямой перебор всех x, y и учёт точки E.
    order = 1
    for x in range(p):
        y2 = (x**3 + a * x + b) % p
        for y in range(p):
            if y**2 % p == y2:
                order += 1
    return order


if __name__ == "__main__":
    alphabet = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    initials = "ИИА"
    codes = [alphabet.index(letter) + 1 for letter in initials]
    start = int("".join(map(str, codes)))
    p = next_prime(start)
    a, b = 1, 0
    P = proba(a, b, p)
    print(f"{initials} → {codes} → {start}. Следующее простое p = {p}.")
    print(f"P = {P}")

    print("151 = 128 + 16 + 4 + 2 + 1")
    doubled = {1: P}
    for n in (2, 4, 8, 16, 32, 64, 128):
        doubled[n] = add(doubled[n // 2], doubled[n // 2], a, p)
        print(f"{n}P = {display(doubled[n])}")
    result = None
    for n in (128, 16, 4, 2, 1):
        result = add(result, doubled[n], a, p)
    print("151P =", display(result))

    print("Порядок кривой:", porjadok(a, b, p))
    assert doubled[4] is None and doubled[2] is not None
    print("Порядок P = 4 по критерию приложения 3: 4P = E, 2P ≠ E.")
