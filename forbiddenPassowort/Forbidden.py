import hashlib
import json

password = ["12345", "password", "Haus1"]

hashwerte = [
    hashlib.sha256(passwort.encode("utf-8")).hexdigest()
    for passwort in password
]

with open("sperrliste.json", "w", encoding="utf-8") as datei:
    json.dump(hashwerte, datei, indent=2)

print("Sperrliste erstellt.")