import os
import sqlite3
from os import write


# Hier folgt die Speicher-Logik (Laden & Speichern des Tresors auf der Festplatte)
conn = sqlite3.connect("password.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS nutzer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    alter INTEGER,
    email TEXT UNIQUE
)
""")