import os
import base64
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

VERIFICATION_TEXT = "MASTER_PASSWORD_VERIFIED"


def generate_salt(length: int = 16) -> bytes:
    return os.urandom(length)


def derive_key(master_password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480_000,
    )
    raw_key = kdf.derive(master_password.encode("utf-8"))
    return base64.urlsafe_b64encode(raw_key)


def encrypt_password(password: str, key: bytes) -> bytes:
    f = Fernet(key)
    return f.encrypt(password.encode("utf-8"))


def decrypt_password(token: bytes, key: bytes) -> str:
    f = Fernet(key)
    decrypted_bytes = f.decrypt(token)
    return decrypted_bytes.decode("utf-8")


def create_master_credentials(master_password: str) -> tuple[bytes, bytes, bytes]:
    """Create salt, verification token, and derived key for a new master password."""
    salt = generate_salt()
    key = derive_key(master_password, salt)
    verification_token = encrypt_password(VERIFICATION_TEXT, key)
    return salt, verification_token, key


def verify_master_password(
    master_password: str,
    salt: bytes,
    verification_token: bytes,
) -> bytes | None:
    """Return the derived key if master_password matches, otherwise None."""
    key = derive_key(master_password, salt)
    try:
        decrypted = decrypt_password(verification_token, key)
    except InvalidToken:
        return None

    if decrypted == VERIFICATION_TEXT:
        return key
    return None


# KI-Generierter Test für die Verschlüsselung
if __name__ == "__main__":
    print("--- STARTE KRYPTO-TEST ---")

    # 1. Wir brauchen ein zufälliges Salt (16 Bytes)
    test_salt = generate_salt()
    print("1. Salt generiert:", test_salt)

    # 2. Schlüssel aus einem Masterpasswort erzeugen
    master_pw = "MeinSuperGeheimesMasterPasswort123!"
    key = derive_key(master_pw, test_salt)
    print("2. AES-Key abgeleitet:", key)

    # 3. Ein geheimes Passwort verschlüsseln
    geheimnis = "SuperSicheresGooglePasswort!2026"
    verschluesselt = encrypt_password(geheimnis, key)
    print("3. Verschlüsselt (Chiffretext):", verschluesselt)

    # 4. Wieder entschlüsseln
    entschluesselt = decrypt_password(verschluesselt, key)
    print("4. Wieder entschlüsselt:", entschluesselt)

    # 5. Was passiert bei falschem Masterpasswort?
    print("\n--- TEST: FALSCHES PASSWORT ---")
    falscher_key = derive_key("FalschesMasterPasswort123!", test_salt)
    try:
        decrypt_password(verschluesselt, falscher_key)
    except InvalidToken:
        print("Erfolg: Fernet hat das falsche Passwort erkannt und Zugriff verweigert!")