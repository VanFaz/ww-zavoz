from surname_hash import hash_surname
from rsa_method import D, N, power_mod, public_exponent


if __name__ == "__main__":
    e = public_exponent()
    surname = "ИВАНОВ"
    r = hash_surname(surname)
    print(f"\nПодпись, s = {r}^{D} mod {N}")
    s = power_mod(r, D, N)
    print(f"s = {s}")
    print(f"\nПроверка, r' = {s}^{e} mod {N}")
    r_prime = power_mod(s, e, N)
    expected = hash_surname(surname)
    print(f"r' = {r_prime}, хеш сообщения = {expected}")
    print("Равенство хешей:", r_prime == expected)
