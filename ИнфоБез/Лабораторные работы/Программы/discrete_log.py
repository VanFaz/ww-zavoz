from bisect import bisect_left
from math import isqrt


def solve(g, a, p):
    # Обозначения из примера PDF: u_i = b^i, v_j = a·g^j.
    m = isqrt(p) + 1
    b = pow(g, m, p)
    u = []
    giant = 1
    for i in range(1, m + 1):
        giant = giant * b % p
        u.append((i, giant))
    sorted_u = sorted((value, i) for i, value in u)
    v = []

    residue = a
    for j in range(1, m + 1):
        residue = residue * g % p
        v.append((j, residue))
        position = bisect_left(sorted_u, (residue, 0))
        if position < len(sorted_u) and sorted_u[position][0] == residue:
            i = sorted_u[position][1]
            # Порядок мультипликативной группы по простому модулю p.
            x = (m * i - j) % (p - 1)
            return m, b, u, v, i, j, x
    raise ValueError("Совпадение не найдено.")


if __name__ == "__main__":
    print("Вариант №2")
    for g, a, p in ((11, 56, 251), (7, 253, 263)):
        m, b, u, v, i, j, x = solve(g, a, p)
        print(f"\n{g}^x ≡ {a} (mod {p})")
        print(f"m = {m}, b = {g}^{m} mod {p} = {b}")
        print("u_i (i, значение):", u)
        print("v_j (j, значение):", v)
        print(f"Совпадение: u_{i} = v_{j} = {v[-1][1]}")
        print(f"x = ({m} · {i} − {j}) mod {p - 1} = {x}")
        print(f"Проверка: {g}^{x} mod {p} = {pow(g, x, p)}")
