# Passwort-Manager

Ein lokaler Desktop-Passwort-Manager in Python (PySide6) zur verschlüsselten Verwaltung und Speicherung von Zugangsdaten mit integrierter Passwortprüfung und Passwort-Generator.

---

## 📖 Projektbeschreibung

Dieses Projekt ist eine Desktop-Anwendung zum Erstellen, Verwalten und lokalen Speichern von Zugangsdaten. Beim ersten Start wird ein zentrales Masterpasswort eingerichtet, aus dem der Verschlüsselungsschlüssel für den lokalen Tresor (`password.db`) abgeleitet wird.

---

## ✨ Hauptfunktionen

### 🔐 Sicherheit & Speicherung
* **Masterpasswort & Login:** Beim ersten Start wird ein Masterpasswort eingerichtet, das den Zugriff auf den Tresor schützt.
* **Verschlüsselte Speicherung:** Gespeicherte Passwörter werden mit **Fernet (AES)** verschlüsselt und lokal in einer SQLite-Datenbank (`password.db`) abgelegt. Der Schlüssel wird über **PBKDF2-HMAC-SHA256** (480.000 Iterationen, zufälliges 16-Byte-Salt) aus dem Masterpasswort abgeleitet. *(Hinweis: Benutzernamen werden in der lokalen SQLite-Datenbank im Klartext gespeichert.)*
* **Verwaltung über GUI:** Einträge hinzufügen, Passwörter ein-/ausblenden, in die Zwischenablage kopieren und Einträge löschen.
* **Passwort-Generator:** Erzeugt kryptografisch zufällige Passwörter (über Python `secrets`), die alle definierten Sicherheitskriterien erfüllen.

### 🛡️ Passwort-Sicherheitsrichtlinien
Die integrierte Passwortprüfung kontrolliert Passwörter anhand folgender Kriterien:
* **Mindestlänge:** Mindestens 12 Zeichen.
* **Zeichenvielfalt:** Mindestens ein Großbuchstabe, ein Kleinbuchstabe, eine Zahl und ein Sonderzeichen.
* **Keine Muster oder Wiederholungen:** Keine 3 gleichen Zeichen direkt hintereinander (z. B. `aaa`) und keine unmittelbar wiederholten Zeichenfolgen (z. B. `abcabc`).
* **Blacklist-Prüfung:** Ausschluss häufiger Passwörter, Tastaturmuster (z. B. `qwerty`, `123456`) und gängiger Begriffe/Vornamen aus `blacklist.txt`.

> **Hinweis:** Für das **Masterpasswort** werden diese Richtlinien verbindlich erzwungen. Beim Speichern einzelner Zugangsdaten wird in Echtzeit Feedback zur Passwortstärke angezeigt, schwache Passwörter können bei Bedarf dennoch gespeichert werden.

---

## 🛠️ Voraussetzungen & Installation

* **Python 3.10 oder neuer**
* Abhängigkeiten aus `requirements.txt` (`cryptography`, `PySide6`)

### 1. Repository klonen
```bash
git clone https://github.com/we-are-all-lain/PasswortManager.git
cd PasswortManager
```

### 2. Virtuelle Umgebung erstellen & aktivieren
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Abhängigkeiten installieren
```bash
pip install -r requirements.txt
```

### 4. Anwendung starten
```bash
python main.py
```

Beim ersten Start wird automatisch eine lokale Datei `password.db` im Projektverzeichnis erstellt (diese ist in `.gitignore` ausgeschlossen).

---

## 📁 Projektstruktur

| Datei | Beschreibung |
| :--- | :--- |
| `main.py` | Einstiegspunkt der Anwendung (initialisiert Datenbank und GUI) |
| `gui.py` | PySide6-Oberfläche (`AuthDialog` für Setup/Login und `MainWindow` für den Tresor) |
| `auth_dialog.ui` / `main_window.ui` | Qt-Designer-Layoutdateien |
| `login.py` | Registrierung und Authentifizierung über das Masterpasswort |
| `crypto.py` | Schlüsselableitung (`PBKDF2-HMAC-SHA256`) und Ver-/Entschlüsselung (`Fernet`) |
| `storage.py` | SQLite-Datenbankzugriff (`master_auth`- und `password`-Tabellen) |
| `validator.py` | Passwort-Validierung und kryptografischer Passwort-Generator |
| `blacklist.txt` | Liste unzulässiger Begriffe, Tastaturmuster und Namen |

---

## ⚠️ Hinweis zur Sicherheit

Dieses Projekt ist ein **Lern- und Übungsprojekt** und wurde keinem professionellen Sicherheitsaudit unterzogen. Es besteht keine Gewährleistung oder Haftung. Für sensible oder produktive Zugangsdaten sollten etablierte, geprüfte Passwort-Manager (z. B. KeePassXC oder Bitwarden) verwendet werden.

Bekannte Einschränkungen der aktuellen Version:
* Benutzernamen liegen in `password.db` unverschlüsselt vor (nur die Passwörter sind verschlüsselt).
* In die Zwischenablage kopierte Passwörter werden nicht automatisch nach einer Zeitspanne geleert.

---

## 🚀 Umsetzung

- [x] Definition der Sicherheitskriterien & Architektur
- [x] Implementierung der Passwort-Validierung & Passwort-Generierung nach den definierten Kriterien
- [x] Verschlüsselungsschicht (Fernet / AES + PBKDF2-HMAC-SHA256)
- [x] Authentifizierung via Masterpasswort
- [x] Sichere lokale Speicherung der Zugangsdaten (SQLite)
- [x] Grafische Benutzeroberfläche (PySide6 + Qt Designer `.ui`-Dateien)
