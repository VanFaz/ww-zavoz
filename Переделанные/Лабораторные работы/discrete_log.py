from bisect import bisect_left
from math import isqrt


def show_case(g, a, p):
    # Пример на стр. 2. Сначала весь ряд u_i, потом v_j до совпадения.
    m = isqrt(p) + 1
    b = pow(g, m, p)
    u = []
    current = 1
    for i in range(1, m + 1):
        current = current * b % p
        u.append(current)
    # Стр. 1, способ 1: отсортировать (i, u_i) по значению, сохранив i.
    ordered = sorted((value, i) for i, value in enumerate(u, start=1))
    v = []
    value = a
    for j in range(1, m + 1):
        value = value * g % p
        v.append(value)
        position = bisect_left(ordered, (value, 0))
        if position < len(ordered) and ordered[position][0] == value:
            i = ordered[position][1]
            break
    else:
        raise ArithmeticError("В таблицах нет совпадения")

    print(f"\n{g}^x ≡ {a} (mod {p}), m = {m}, b = {b}")
    print("i, j |", " ".join(f"{n:>3}" for n in range(1, m + 1)))
    print("u_i  |", " ".join(f"{n:>3}" for n in u))
    print("v_j  |", " ".join(f"{n:>3}" for n in v))
    print(f"Совпадение: u_{i} = v_{j} = {value}")
    n = p - 1
    answer = (m * i - j) % n
    print(f"x = ({m} · {i} − {j}) mod {n} = {answer}")
    print(f"Проверка: {g}^{answer} mod {p} = {pow(g, answer, p)}")
    return answer


if __name__ == "__main__":
    print("Вариант №2, обе страницы задания")
    show_case(11, 56, 251)
    show_case(7, 253, 263)
