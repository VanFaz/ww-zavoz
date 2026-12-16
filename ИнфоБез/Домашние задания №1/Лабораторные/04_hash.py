alphabet = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"

p = 5
q = 97
n = p * q


def hash_text(text, h0=23, show_steps=False):
    h = h0

    for i, letter in enumerate(text.upper(), start=1):
        m = alphabet.index(letter) + 1
        previous = h
        h = (previous + m) ** 2 % n
        if show_steps:
            print(f"H{i} = ({previous} + {m})² mod {n} = {h} ({letter})")

    return h


text = "ИВАНОВ"

print("Сообщение:", text)
print(f"n = {n}, H0 = 23")
h = hash_text(text, show_steps=True)
print("Хэш:", h)