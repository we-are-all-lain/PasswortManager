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


def init_db() -> None:
    """Create the password table or migrate it to the required columns."""
    connection = sqlite3.connect(DB_PATH)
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

        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
