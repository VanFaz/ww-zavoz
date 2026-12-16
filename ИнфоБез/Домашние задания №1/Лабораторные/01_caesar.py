RU = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
EN = "abcdefghijklmnopqrstuvwxyz"


def caesar(text, key=3, mode="encrypt", russian_alphabet=RU):
    if mode == "decrypt":
        key = -key

    result = ""

    for char in text:
        lower = char.lower()

        if lower in russian_alphabet:
            alphabet = russian_alphabet
        elif lower in EN:
            alphabet = EN
        else:
            result += char
            continue

        index = alphabet.index(lower)
        new_char = alphabet[(index + key) % len(alphabet)]

        if char.isupper():
            new_char = new_char.upper()

        result += new_char

    return result


text = "ИВАНОВ ИВАН АЛЕКСАНДРОВИЧ"
cypher = caesar(text, key=1001)
decrypted = caesar(cypher, key=1001, mode="decrypt")

print("Исходный текст", text)
print("По Python-образцу, ключ 1001", repr(cypher))
print("Расшифровано", repr(decrypted))

# В PDF пробел стоит после «Я» и тоже сдвигается.
pdf_alphabet = RU + " "
pdf_cypher = caesar(text, key=3, russian_alphabet=pdf_alphabet).upper()
pdf_decrypted = caesar(pdf_cypher, key=3, mode="decrypt", russian_alphabet=pdf_alphabet).upper()

print("По примеру из PDF, ключ 3", repr(pdf_cypher))
print("Расшифровано", repr(pdf_decrypted))
