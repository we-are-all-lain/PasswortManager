# Passwort-Manager

Ein sicherer und benutzerfreundlicher Passwort-Manager zur Verwaltung und Speicherung von Anmeldedaten mit integrierten Sicherheitsrichtlinien zur Passwortstärke.

---

## 📖 Projektbeschreibung

Dieses Projekt bietet eine sichere Anwendung zum Erstellen, Verwalten und persistenten Speichern von Zugangsdaten. Im Fokus stehen hohe kryptografische Sicherheitsstandards sowie Richtlinien für starke, widerstandsfähige Passwörter.

---

## ✨ Hauptfunktionen

### 🔐 Sicherheit & Speicherung
* **Passwort speichern:** Sicheres Hinzufügen, Verwalten und Abrufen von Benutzerkonten und Zugangsdaten.
* **Masterpasswort:** Ein zentrales Masterpasswort schützt den gesamten Tresor vor unbefugtem Zugriff.
* **Starke Verschlüsselung:** Alle gespeicherten Kennwörter und Daten werden lokal verschlüsselt abgelegt, sodass sie im Ruhezustand (at rest) vollständig geschützt sind.

### 🛡️ Passwort-Sicherheitsrichtlinien
Um maximale Sicherheit zu gewährleisten, müssen Passwörter folgende Richtlinien erfüllen bzw. werden bei der Generierung und Validierung anhand dieser Kriterien geprüft:
* **Mindestlänge:** Mindestens 12 Zeichen.
* **Sonderzeichen:** Mindestens ein Sonderzeichen (z. B. `!@#$%^&*()_+-=[]{}` etc.).
* **Keine Namen:** Vermeidung von realen Namen, Personennamen oder gängigen Begriffen aus Wörterbüchern.
* **Keine Muster oder Wiederholungen:** Ausschluss von einfachen Mustern (z. B. `12345`, `qwerty`) sowie wiederholten Zeichenketten (z. B. `aaaa`, `abcabc`).

---

## 🚀 Umsetzung

- [x] Definition der Sicherheitskriterien & Architektur
- [x] Implementierung der Passwort-Validierung & Passwort-Generierung nach den definierten Kriterien
- [x] Verschlüsselungsschicht (Fernet / AES + PBKDF2-HMAC-SHA256)
- [x] Authentifizierung via Masterpasswort
- [x] Sichere lokale Speicherung der Zugangsdaten (SQLite)
- [x] Grafische Benutzeroberfläche (PySide6 + Qt Designer `.ui`-Dateien)
