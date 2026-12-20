from math import prod
from sympy import Poly, factor_list, factorint, symbols


A, B, C = 412, 5, 2
INITIAL = (0, 0, 1)
INDEX = 2027
MODULI = (43, 101, 2027, 12097171, 10461401807, 53233938250151360833)

# Многочлены храним как коэффициенты при 1, x, x², … .
ONE = (1,)
X = (0, 1)
IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def normalize(poly, p):
    coefficients = [value % p for value in poly]
    while coefficients and coefficients[-1] == 0:
        coefficients.pop()
    return tuple(coefficients)


def reduce_poly(poly, f, p):
    remainder = list(normalize(poly, p))
    inverse = pow(f[-1], -1, p)
    while len(remainder) >= len(f):
        offset = len(remainder) - len(f)
        ratio = remainder[-1] * inverse % p
        for i, coefficient in enumerate(f):
            remainder[offset + i] = (remainder[offset + i] - ratio * coefficient) % p
        remainder = list(normalize(remainder, p))
    return tuple(remainder)


def poly_gcd(a, b, p):
    while b:
        a, b = b, reduce_poly(a, b, p)
    inverse = pow(a[-1], -1, p)
    return normalize((value * inverse for value in a), p)


def power(base, exponent, identity, multiply):
    result = identity
    while exponent:
        if exponent % 2:
            result = multiply(result, base)
        base = multiply(base, base)
        exponent //= 2
    return result


def poly_multiply(left, right, f, p):
    if not left or not right:
        return ()
    product = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            product[i + j] += a * b
    return reduce_poly(product, f, p)


def poly_power(base, exponent, f, p):
    return power(reduce_poly(base, f, p), exponent, ONE,
                 lambda left, right: poly_multiply(left, right, f, p))


def subtract(poly, index, p):
    coefficients = list(poly) + [0] * max(0, index + 1 - len(poly))
    coefficients[index] -= 1
    return normalize(coefficients, p)


def rank_mod(matrix, p):
    rows = [list(row) for row in matrix]
    rank = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        inverse = pow(rows[rank][column], -1, p)
        for i in range(rank + 1, len(rows)):
            ratio = rows[i][column] * inverse % p
            rows[i] = [(a - ratio * b) % p for a, b in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def butler(f, p):
    n = len(f) - 1
    derivative = normalize((i * f[i] for i in range(1, n + 1)), p)
    common = poly_gcd(f, derivative, p)
    columns = [()]
    for i in range(1, n):
        columns.append(subtract(poly_power(X, i * p, f, p), i, p))
    # По письменному условию критерия: строки в порядке x², x, 1.
    matrix = tuple(tuple(col[row] if row < len(col) else 0 for col in columns) for row in reversed(range(n)))
    return common, matrix, rank_mod(matrix, p)


def find_root(f, p):
    # Как в разделе о GF(5), в небольших полях проверяем подстановкой.
    if p <= 2027:
        return next(x for x in range(p) if sum(c * x**i for i, c in enumerate(f)) % p == 0)
    # Для больших модулей читаем корень из линейного множителя в GF(p).
    x = symbols("x")
    poly = Poly.from_list(f[::-1], x, modulus=p)
    _, factors = factor_list(poly)
    linear = next(factor for factor, _ in factors if factor.degree() == 1)
    leading, constant = map(int, linear.all_coeffs())
    return -constant * pow(leading, -1, p) % p


def direct(index, p):
    state = tuple(value % p for value in INITIAL)
    for _ in range(index):
        first, second, third = state
        state = (second, third, (A * third - B * second - C * first) % p)
    return state[0]


def matrix_power(matrix, exponent, p):
    def multiply(left, right):
        return tuple(
            tuple(sum(a * b for a, b in zip(row, column)) % p for column in zip(*right))
            for row in left
        )

    return power(matrix, exponent, IDENTITY, multiply)


def period(matrix, p):
    # Стр. 2 и 5: сравниваем степени сопровождающей матрицы с единичной.
    # Разлагаем границу порядка GF(p³)* по формуле (p−1)(p²+p+1).
    factors = {}
    for part in (p - 1, p * p + p + 1):
        for q, exponent in factorint(part).items():
            q = int(q)
            factors[q] = factors.get(q, 0) + int(exponent)
    print("Разложение p³ − 1:", sorted(factors.items()))
    order = prod(q ** e for q, e in factors.items())
    if order != p ** 3 - 1 or matrix_power(matrix, order, p) != IDENTITY:
        raise ArithmeticError("Неверная начальная граница периода.")
    for q in factors:
        while order % q == 0 and matrix_power(matrix, order // q, p) == IDENTITY:
            order //= q
    for q in sorted(factors):
        if order % q == 0:
            if matrix_power(matrix, order // q, p) == IDENTITY:
                raise ArithmeticError("Найденный порядок не минимален.")
            print(f"A^(T/{q}) ≠ I")
    return order


def explicit_value(index, roots, f, p):
    # Стр. 3–4. Разворачиваем три уравнения над GF(p³) в девять над GF(p).
    def coordinates(value):
        return value + (0,) * (3 - len(value))

    basis = (ONE, X, (0, 0, 1))
    columns = []
    for root in roots:
        for unit in basis:
            column = []
            for row in range(3):
                term = poly_multiply(poly_power(root, row, f, p), unit, f, p)
                column.extend(coordinates(term))
            columns.append(column)

    rhs = [0, 0, 0, 0, 0, 0, 1, 0, 0]
    rows = [list(row) + [value] for row, value in zip(zip(*columns), rhs)]
    for j in range(9):
        pivot = next(i for i in range(j, 9) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        inverse = pow(rows[j][j], -1, p)
        rows[j] = [value * inverse % p for value in rows[j]]
        for i in range(9):
            if i != j:
                coefficient = rows[i][j]
                rows[i] = [(a - coefficient * b) % p for a, b in zip(rows[i], rows[j])]

    coeffs = [row[-1] for row in rows]
    betas = [tuple(coeffs[i:i + 3]) for i in range(0, 9, 3)]
    result = []
    for beta, root in zip(betas, roots):
        term = poly_multiply(beta, poly_power(root, index, f, p), f, p)
        result.append(coordinates(term))
    total = normalize((sum(values) for values in zip(*result)), p)
    return betas, total


def run(p):
    f = normalize((C, B, -A, 1), p)
    matrix = ((0, 0, -C % p), (1, 0, -B % p), (0, 1, A % p))
    nth = direct(INDEX, p)
    first_column = (row[0] for row in matrix_power(matrix, INDEX, p))
    matrix_nth = sum(a * b for a, b in zip(INITIAL, first_column)) % p
    if nth != matrix_nth:
        raise ArithmeticError("Рекуррентный и матричный расчёты разошлись.")

    common, butler_matrix, rank = butler(f, p)
    print(f"\np = {p}, S{INDEX} = {nth} (прямая рекурсия и матрица)")
    print("Коэффициенты f по возрастанию степеней:", f)
    print("НОД(f, f'):", common)
    print("Матрица Батлера:", butler_matrix)
    print("Ранг по модулю p:", rank)
    if common != ONE or rank != 2:
        root = find_root(f, p)
        assert sum(c * root**i for i, c in enumerate(f)) % p == 0
        print("f приводим. Корень в GF(p):", root)
        return

    roots = [poly_power(X, p ** i, f, p) for i in range(3)]
    print("f неприводим.")
    print("Корни α, α^p, α^(p²) в базисе (1, α, α²):",
          [root + (0,) * (3 - len(root)) for root in roots])
    betas, explicit = explicit_value(INDEX, roots, f, p)
    print("Коэффициенты системы β1, β2, β3:", betas)
    if explicit != normalize((nth,), p):
        raise ArithmeticError("Явная формула дала другой результат.")
    print(f"Проверка по явной формуле: S{INDEX} = {nth}")
    order = period(matrix, p)
    print("Главный период (порядок сопровождающей матрицы):", order)
    print("Наименьший период импульсной последовательности:", order)


if __name__ == "__main__":
    print(f"a = {A}, b = {B}, c = {C}, S₀, S₁, S₂ = {INITIAL}")
    for field in MODULI:
        run(field)
