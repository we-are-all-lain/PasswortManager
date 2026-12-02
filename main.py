# Einstiegspunkt für den Passwort-Manager

from gui import start_app
from storage import init_db

if __name__ == "__main__":
    init_db()
    start_app()
