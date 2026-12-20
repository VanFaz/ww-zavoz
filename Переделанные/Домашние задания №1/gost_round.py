# Приложение В, стр. 11. Столбцы идут в порядке 8, 7, …, 1.
S = (
    (1, 13, 4, 6, 7, 5, 14, 4),
    (15, 11, 11, 12, 13, 8, 11, 10),
    (13, 4, 10, 7, 10, 1, 4, 9),
    (0, 1, 0, 1, 1, 13, 12, 2),
    (5, 3, 7, 5, 0, 10, 6, 13),
    (7, 15, 2, 15, 8, 3, 13, 8),
    (10, 5, 1, 13, 9, 4, 15, 0),
    (4, 9, 13, 8, 15, 2, 10, 14),
    (9, 0, 3, 4, 14, 14, 2, 6),
    (2, 10, 6, 10, 4, 15, 3, 11),
    (3, 14, 8, 9, 6, 12, 8, 1),
    (14, 7, 5, 14, 12, 7, 1, 12),
    (6, 6, 9, 0, 11, 6, 0, 7),
    (11, 8, 12, 3, 2, 0, 7, 15),
    (8, 2, 15, 11, 5, 9, 5, 5),
    (12, 12, 14, 2, 3, 11, 9, 3),
)

def byte_bits(text):
    return "".join(f"{value:08b}" for value in text.encode("cp1251"))


def groups(bits, width):
    return " ".join(bits[i:i + width] for i in range(0, len(bits), width))


def first_round(block, subkey):
    raw = byte_bits(block)
    left, right = raw[:32], raw[32:]
    key = byte_bits(subkey)
    for name, value in (("L0", left), ("R0", right), ("X0", key)):
        print(f"{name} = {groups(value, 4)}")

    total = (int(right, 2) + int(key, 2)) % 2**32
    total_bits = f"{total:032b}"
    print(f"(R0 + X0) mod 2³² = {groups(total_bits, 4)}")

    inputs = [int(total_bits[i:i + 4], 2) for i in range(0, 32, 4)]
    values = [S[row][column] for column, row in enumerate(inputs)]
    print("Номера узлов:", *range(8, 0, -1))
    print("Номера строк:", *inputs)
    print("Значения из приложения В:", *values)
    substituted = "".join(f"{value:04b}" for value in values)
    print("После подстановки:", groups(substituted, 4))

    shifted = substituted[11:] + substituted[:11]
    print("f(R0, X0) после циклического сдвига:", groups(shifted, 4))
    result = "".join(str(int(x) ^ int(y)) for x, y in zip(shifted, left))
    print("L1 = R0:", groups(right, 4))
    print("R1 = f(R0, X0) XOR L0:", groups(result, 4))
    return right, result


if __name__ == "__main__":
    fio = "ИВАНОВ ИВАН АЛЕКСАНДРОВИЧ"
    block = fio[:8]
    # После первого блока продолжаем буквами ФИО, как в примере на стр. 2.
    key = "".join(fio[8:].split()) + "ШИФРОВАНИЕДАННЫХ"
    assert len(key) == 32
    print(f"Исходный блок «{block}», ключ «{key}», X0 «{key[:4]}»")
    for title, message in (("Блок", block), ("Подключ", key[:4])):
        print(title)
        for char in message:
            print("пробел" if char == " " else char, byte_bits(char))
    first_round(block, key[:4])
