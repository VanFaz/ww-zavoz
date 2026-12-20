# Задание №4. Хеширование фамилии.
from rsa_method import ALPHABET, N, P, Q


def hash_surname(surname):
    # Стр. 6 и приложение Е. H0 = 23, как в расчёте примера.
    h = 23
    print(f"Фамилия: {surname}, p = {P}, q = {Q}, n = {N}, H0 = {h}")
    for i, letter in enumerate(surname.upper(), start=1):
        m = ALPHABET.index(letter) + 1
        square = (h + m) ** 2
        next_h = square % N
        print(f"H{i} = ({h} + {m})² mod {N} = {square} mod {N} = {next_h} ({letter})")
        h = next_h
    return h


if __name__ == "__main__":
    print("Хеш:", hash_surname("ИВАНОВ"))
