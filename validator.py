import os
import re
import secrets
import string

DEFAULT_BLACKLIST_PATH = os.path.join(os.path.dirname(__file__), "blacklist.txt")
GENERATOR_SPECIAL_CHARS = "!@#$%&*?-_=+"


def load_blacklist(filepath=DEFAULT_BLACKLIST_PATH):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return [
                line.strip().lower()
                for line in f
                if line.strip() and not line.startswith("#")
            ]
    except FileNotFoundError:
        return []


BLACKLIST = load_blacklist()


def check_password(password):
    errors = []
    has_special = any(char in string.punctuation for char in password)
    has_upper = any(char.isupper() for char in password)
    has_lower = any(char.islower() for char in password)
    has_digit = any(char.isdigit() for char in password)
    password_lower = password.lower()

    if len(password) < 12:
        errors.append("Das Passwort muss mindestens 12 Zeichen lang sein.")
    if not has_special:
        errors.append("Das Passwort muss mindestens ein Sonderzeichen beinhalten.")
    if not has_upper:
        errors.append("Das Passwort muss mindestens einen Großbuchstaben verwenden.")
    if not has_lower:
        errors.append("Passwort nicht in Capslock.")
    if not has_digit:
        errors.append("Das Passwort muss mindestens eine Zahl enthalten.")
    if re.search(r"(.)\1{2,}", password):
        errors.append("Das Passwort darf keine 3 gleichen Zeichen hintereinander enthalten.")
    if re.search(r"(.{3,})\1", password):
        errors.append("Das Passwort darf keine wiederholten Zeichenfolgen enthalten.")

    for bad_word in BLACKLIST:
        if len(bad_word) >= 4 and bad_word in password_lower:
            errors.append(f"Das Passwort enthält einen unzulässigen Begriff {bad_word}.")
            break

    if len(errors) == 0:
        return True, "Passwort ist sicher!"
    else:
        return False, errors


def generate_password(length: int = 16) -> str:
    """Generate a cryptographically secure password that satisfies check_password."""
    if length < 12:
        raise ValueError("Die Passwortlänge muss mindestens 12 Zeichen betragen.")

    rng = secrets.SystemRandom()
    char_pools = [
        string.ascii_uppercase,
        string.ascii_lowercase,
        string.digits,
        GENERATOR_SPECIAL_CHARS,
    ]
    all_chars = "".join(char_pools)

    for _ in range(100):
        chars = [secrets.choice(pool) for pool in char_pools]
        chars.extend(secrets.choice(all_chars) for _ in range(length - len(chars)))
        rng.shuffle(chars)
        candidate = "".join(chars)
        is_valid, _ = check_password(candidate)
        if is_valid:
            return candidate

    raise RuntimeError("Konnte kein gültiges Passwort generieren.")


if __name__ == "__main__":
    test_pw = "AlexanderDerAdminIstGeil2005!"
    is_valid, message = check_password(test_pw)

    print("Gültig?", is_valid)
    print("Feedback:", message)
    print("Generiert:", generate_password())