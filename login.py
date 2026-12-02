from crypto import create_master_credentials, verify_master_password
from storage import (
    DB_PATH,
    get_master_credentials,
    has_master_password,
    save_master_credentials,
)
from validator import check_password


def is_registered(db_path: str = DB_PATH) -> bool:
    """Return True if a master password is already configured."""
    return has_master_password(db_path=db_path)


def register_master_password(
    master_password: str,
    confirm_password: str | None = None,
    db_path: str = DB_PATH,
) -> tuple[bool, list[str], bytes | None]:
    """Validate and set up the master password for first-time use."""
    if has_master_password(db_path=db_path):
        return False, ["Ein Masterpasswort wurde bereits eingerichtet."], None

    if confirm_password is not None and master_password != confirm_password:
        return False, ["Die eingegebenen Passwörter stimmen nicht überein."], None

    is_valid, feedback = check_password(master_password)
    if not is_valid:
        errors = feedback if isinstance(feedback, list) else [str(feedback)]
        return False, errors, None

    salt, verification_token, key = create_master_credentials(master_password)
    save_master_credentials(salt, verification_token, db_path=db_path)
    return True, ["Masterpasswort erfolgreich eingerichtet."], key


def authenticate(master_password: str, db_path: str = DB_PATH) -> bytes | None:
    """Verify the master password and return the derived encryption key if valid."""
    if not master_password:
        return None

    credentials = get_master_credentials(db_path=db_path)
    if credentials is None:
        return None

    salt, verification_token = credentials
    return verify_master_password(master_password, salt, verification_token)


def login(master_password: str, db_path: str = DB_PATH) -> bool:
    """Return True if the master password is correct."""
    return authenticate(master_password, db_path=db_path) is not None