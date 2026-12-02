import os
import sqlite3


DB_PATH = os.path.join(os.path.dirname(__file__), "password.db")

CREATE_PASSWORD_TABLE = """
    CREATE TABLE password (
        Nr INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        password BLOB NOT NULL
    )
"""

CREATE_MASTER_AUTH_TABLE = """
    CREATE TABLE IF NOT EXISTS master_auth (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        salt BLOB NOT NULL,
        verification_token BLOB NOT NULL
    )
"""


def init_db(db_path: str = DB_PATH) -> None:
    """Create required tables or migrate the password table to the required columns."""
    connection = sqlite3.connect(db_path)
    try:
        connection.execute("BEGIN")

        table_exists = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
            ("password",),
        ).fetchone() is not None

        if not table_exists:
            connection.execute(CREATE_PASSWORD_TABLE)
        else:
            table_info = connection.execute(
                "PRAGMA table_info(password)"
            ).fetchall()
            column_names = [column[1] for column in table_info]
            nr_column = next(
                (column for column in table_info if column[1] == "Nr"),
                None,
            )
            already_correct = (
                column_names == ["Nr", "username", "password"]
                and nr_column is not None
                and nr_column[2].upper() == "INTEGER"
                and nr_column[5] == 1
                and table_info[1][2].upper() == "TEXT"
                and table_info[1][3] == 1
                and table_info[2][2].upper() == "BLOB"
                and table_info[2][3] == 1
            )

            if not already_correct:
                if not {"username", "password"}.issubset(column_names):
                    raise RuntimeError(
                        "Die bestehende password-Tabelle hat keine username- und password-Spalten."
                    )

                saved_rows = connection.execute(
                    "SELECT username, password FROM password ORDER BY rowid"
                ).fetchall()

                connection.execute("DROP TABLE password")
                connection.execute(CREATE_PASSWORD_TABLE)
                connection.executemany(
                    "INSERT INTO password (username, password) VALUES (?, ?)",
                    saved_rows,
                )

        connection.execute(CREATE_MASTER_AUTH_TABLE)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def has_master_password(db_path: str = DB_PATH) -> bool:
    """Return True if a master password has already been configured."""
    connection = sqlite3.connect(db_path)
    try:
        row = connection.execute(
            "SELECT 1 FROM master_auth WHERE id = 1"
        ).fetchone()
        return row is not None
    finally:
        connection.close()


def save_master_credentials(
    salt: bytes,
    verification_token: bytes,
    db_path: str = DB_PATH,
) -> None:
    """Store salt and verification token for the single master password."""
    connection = sqlite3.connect(db_path)
    try:
        existing = connection.execute(
            "SELECT 1 FROM master_auth WHERE id = 1"
        ).fetchone()
        if existing is not None:
            raise RuntimeError("Ein Masterpasswort wurde bereits eingerichtet.")

        connection.execute(
            "INSERT INTO master_auth (id, salt, verification_token) VALUES (1, ?, ?)",
            (salt, verification_token),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_master_credentials(db_path: str = DB_PATH) -> tuple[bytes, bytes] | None:
    """Return (salt, verification_token) or None if no master password exists."""
    connection = sqlite3.connect(db_path)
    try:
        row = connection.execute(
            "SELECT salt, verification_token FROM master_auth WHERE id = 1"
        ).fetchone()
        if row is None:
            return None
        return bytes(row[0]), bytes(row[1])
    finally:
        connection.close()


def add_password_entry(
    username: str,
    encrypted_password: bytes,
    db_path: str = DB_PATH,
) -> int:
    """Insert a new encrypted password entry and return its Nr."""
    connection = sqlite3.connect(db_path)
    try:
        cursor = connection.execute(
            "INSERT INTO password (username, password) VALUES (?, ?)",
            (username, encrypted_password),
        )
        connection.commit()
        return int(cursor.lastrowid)
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_password_entries(db_path: str = DB_PATH) -> list[tuple[int, str, bytes]]:
    """Return all stored (Nr, username, encrypted_password) entries."""
    connection = sqlite3.connect(db_path)
    try:
        rows = connection.execute(
            "SELECT Nr, username, password FROM password ORDER BY Nr"
        ).fetchall()
        return [(int(row[0]), str(row[1]), bytes(row[2])) for row in rows]
    finally:
        connection.close()


def delete_password_entry(entry_id: int, db_path: str = DB_PATH) -> bool:
    """Delete a password entry by Nr. Returns True if a row was deleted."""
    connection = sqlite3.connect(db_path)
    try:
        cursor = connection.execute(
            "DELETE FROM password WHERE Nr = ?",
            (entry_id,),
        )
        connection.commit()
        return cursor.rowcount > 0
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
