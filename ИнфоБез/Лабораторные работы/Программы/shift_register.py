from math import prod
from random import Random


A, B, C = 412, 5, 2
INITIAL = (0, 0, 1)
INDEX = 2027
# Разложения p³ − 1 по формуле (p − 1)(p² + p + 1).
ORDER_FACTORS = {
    43: {2: 1, 3: 2, 7: 1, 631: 1},
    101: {2: 2, 5: 2, 10303: 1},
    2027: {2: 1, 7: 2, 43: 1, 1013: 1, 1951: 1},
    12097171: {2: 1, 3: 3, 5: 1, 7: 1, 139: 1, 541: 1, 967: 1, 12881045533: 1},
    10461401807: {2: 1, 541: 1, 673: 1, 13327: 1, 27277: 1, 392489: 1, 11019726937: 1},
    53233938250151360833: {
        2: 6, 3: 3, 13: 2, 546864092806453: 1, 944617393873642709676012657617305938241: 1
    },
}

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
    # Как в числовой матрице PDF: сверху коэффициенты при 1, затем при x, … .
    matrix = tuple(tuple(col[row] if row < len(col) else 0 for col in columns) for row in range(n))
    return common, matrix, rank_mod(matrix, p)


def find_root(f, p):
    def evaluate(x):
        return sum(coefficient * pow(x, i, p) for i, coefficient in enumerate(f)) % p

    if p <= 2027:
        return next(x for x in range(p) if evaluate(x) == 0)

    # НОД с x^p − x выделяет произведение всех различных линейных множителей.
    linear_part = poly_gcd(f, subtract(poly_power(X, p, f, p), 1, p), p)
    rng = Random(p)
    while len(linear_part) > 2:
        shift = rng.randrange(p)
        divisor = poly_gcd(linear_part, (shift, 1), p)
        if divisor != ONE:
            linear_part = divisor
            continue
        residues = poly_power((shift, 1), (p - 1) // 2, linear_part, p)
        divisor = poly_gcd(linear_part, subtract(residues, 0, p), p)
        if 1 < len(divisor) < len(linear_part):
            linear_part = divisor
    root = -linear_part[0] % p
    if evaluate(root) != 0:
        raise ArithmeticError("Ошибка проверки корня.")
    return root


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
    factors = ORDER_FACTORS[p]
    order = prod(q ** e for q, e in factors.items())
    if order != p ** 3 - 1 or matrix_power(matrix, order, p) != IDENTITY:
        raise ArithmeticError("Неверная начальная граница периода.")
    for q in factors:
        while order % q == 0 and matrix_power(matrix, order // q, p) == IDENTITY:
            order //= q
    return order


def explicit_impulse(index, f, p):
    # Для (0,0,1) система Вандермонда даёт βᵢ = 1/f'(αᵢ).
    derivative = normalize((i * f[i] for i in range(1, len(f))), p)
    beta = poly_power(derivative, p ** 3 - 2, f, p)
    term = poly_multiply(beta, poly_power(X, index, f, p), f, p)
    terms = [poly_power(term, p ** i, f, p) for i in range(3)]
    padded = [coefficients + (0,) * (3 - len(coefficients)) for coefficients in terms]
    return normalize((sum(values) for values in zip(*padded)), p)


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
        print("f приводим. Корень в GF(p):", find_root(f, p))
        return

    roots = [poly_power(X, p ** i, f, p) for i in range(3)]
    print("f неприводим.")
    print("Корни α, α^p, α^(p²) в базисе (1, α, α²):",
          [root + (0,) * (3 - len(root)) for root in roots])
    if explicit_impulse(INDEX, f, p) != normalize((nth,), p):
        raise ArithmeticError("Явная формула дала другой результат.")
    print(f"Проверка по явной формуле: S{INDEX} = {nth}")
    order = period(matrix, p)
    print("Главный период (порядок сопровождающей матрицы):", order)
    print("Наименьший период импульсной последовательности:", order)


if __name__ == "__main__":
    print(f"a = {A}, b = {B}, c = {C}, S₀, S₁, S₂ = {INITIAL}")
    for field in ORDER_FACTORS:
        run(field)
