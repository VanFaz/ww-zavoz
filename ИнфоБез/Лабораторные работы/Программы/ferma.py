from math import isqrt


def perfectSquare(x):
    return isqrt(x) ** 2 == x


def factorizeFerma(n):
    x = isqrt(n)
    if x * x < n:
        x += 1
    while not perfectSquare(x * x - n):
        x += 1

    y = isqrt(x * x - n)
    p = x - y
    q = x + y
    return p, q


if __name__ == "__main__":
    # Число n[2] из задания. Номер в журнале — 2.
    n = 1076259412231815019865125804167605592839315742411540973272839
    p, q = factorizeFerma(n)

    x0 = isqrt(n)
    if x0 * x0 < n:
        x0 += 1
    x = (p + q) // 2
    y = (q - p) // 2

    print(f"n[2] = {n}")
    print(f"x₀ = ⌈√n⌉ = {x0}")
    print(f"x = {x}, прибавлений единицы: {x - x0}")
    print(f"x² − n = {x * x - n} = {y}²")
    print(f"y = {y}")
    print(f"p = x − y = {p}")
    print(f"q = x + y = {q}")
    print(f"p * q = {p * q}")
