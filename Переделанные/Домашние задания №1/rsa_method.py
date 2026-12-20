# Задание №3. Шифрование RSA.
ALPHABET = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
P, Q, D = 5, 97, 11
N = P * Q
PHI = (P - 1) * (Q - 1)


def euclid(a, b):
    """Стр. 4. Деления с остатком и коэффициенты Безу."""
    first, second = (1, 0), (0, 1)
    while b:
        quotient, remainder = divmod(a, b)
        print(f"{a} = {quotient} · {b} + {remainder}")
        a, b = b, remainder
        first, second = second, tuple(x - quotient * y for x, y in zip(first, second))
    return a, *first


def power_mod(a, exponent, modulus):
    """Стр. 5–6. Последовательные квадраты и таблица a_k, i, s, p."""
    ak, i, result = a % modulus, exponent, 1
    print(f"{'k':>2} {'a_k':>5} {'i':>5} {'s':>3} {'p':>5}")
    step = 1
    while i:
        s = i % 2
        if s == 1:
            result = result * ak % modulus
        print(f"{step:>2} {ak:>5} {i:>5} {s:>3} {result:>5}")
        ak = ak * ak % modulus
        i = (i - s) // 2
        step += 1
    return result


def public_exponent():
    gcd_value, coeff_phi, coeff_d = euclid(PHI, D)
    if gcd_value != 1:
        raise ArithmeticError("d и φ(n) должны быть взаимно просты")
    e = coeff_d % PHI
    print(f"1 = ({coeff_phi}) · {PHI} + ({coeff_d}) · {D}, e = {e}")
    return e


if __name__ == "__main__":
    print(f"p = {P}, q = {Q}, n = {N}, φ(n) = {PHI}, d = {D}")
    e = public_exponent()
    print(f"Открытый ключ ({e}, {N}), закрытый ключ ({D}, {N})")
    initials = "ИИА"
    message = [ALPHABET.index(letter) + 1 for letter in initials]
    ciphertext = []
    for letter, m in zip(initials, message):
        print(f"\n{letter}: {m}^{e} mod {N}")
        ciphertext.append(power_mod(m, e, N))
    print(f"Ответ: {tuple(ciphertext)}")

    plaintext = []
    for value in ciphertext:
        print(f"\nРасшифрование: {value}^{D} mod {N}")
        plaintext.append(power_mod(value, D, N))
    print("Контроль:", "".join(ALPHABET[value - 1] for value in plaintext))
