import os
import sys
from PySide6.QtCore import QFile
from PySide6.QtUiTools import QUiLoader
from cryptography.fernet import InvalidToken
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHeaderView,
    QLineEdit,
    QMessageBox,
    QTableWidgetItem,
)

from crypto import decrypt_password, encrypt_password
from login import authenticate, is_registered, register_master_password
from storage import (
    add_password_entry,
    delete_password_entry,
    get_password_entries,
    init_db,
)
from validator import check_password, generate_password

UI_PATH = os.path.join(os.path.dirname(__file__), "main_window.ui")
AUTH_UI_PATH = os.path.join(os.path.dirname(__file__), "auth_dialog.ui")


class AuthDialog(QDialog):
    """Dialog for first-time master password setup or subsequent login."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.derived_key: bytes | None = None
        self.registration_mode = not is_registered()

        ui_file = QFile(AUTH_UI_PATH)
        if not ui_file.open(QFile.OpenModeFlag.ReadOnly):
            raise RuntimeError(f"Konnte UI-Datei nicht öffnen: {AUTH_UI_PATH}")
        loader = QUiLoader()
        self.ui = loader.load(ui_file, parent)
        ui_file.close()
        if self.ui is None:
            raise RuntimeError(f"Konnte UI-Datei nicht laden: {AUTH_UI_PATH}")

        if not self.registration_mode:
            self.ui.setWindowTitle("Passwort-Manager – Login")
            self.ui.infoLabel.setText(
                "Bitte gib dein Masterpasswort ein, um den Tresor zu entsperren."
            )
            self.ui.confirmLabel.setVisible(False)
            self.ui.confirmInput.setVisible(False)
            self.ui.submitButton.setText("Entsperren")
            self.ui.adjustSize()

        self.ui.showPasswordCheckBox.toggled.connect(self.toggle_password_visibility)
        self.ui.submitButton.clicked.connect(self.on_submit)

    def exec(self) -> int:
        return self.ui.exec()

    def toggle_password_visibility(self, checked: bool) -> None:
        mode = QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        self.ui.passwordInput.setEchoMode(mode)
        self.ui.confirmInput.setEchoMode(mode)

    def on_submit(self) -> None:
        master_password = self.ui.passwordInput.text()

        if self.registration_mode:
            confirm_password = self.ui.confirmInput.text()
            success, messages, key = register_master_password(
                master_password,
                confirm_password=confirm_password,
            )
            if success and key is not None:
                self.derived_key = key
                QMessageBox.information(
                    self.ui,
                    "Tresor eingerichtet",
                    "Masterpasswort wurde erfolgreich eingerichtet.",
                )
                self.ui.accept()
            else:
                QMessageBox.warning(
                    self.ui,
                    "Ungültiges Masterpasswort",
                    "\n".join(messages),
                )
        else:
            key = authenticate(master_password)
            if key is not None:
                self.derived_key = key
                self.ui.accept()
            else:
                QMessageBox.warning(
                    self.ui,
                    "Login fehlgeschlagen",
                    "Das eingegebene Masterpasswort ist falsch.",
                )
                self.ui.passwordInput.clear()
                self.ui.passwordInput.setFocus()


class MainWindow(QDialog):
    def __init__(self, encryption_key: bytes | None = None):
        super().__init__()
        self.encryption_key = encryption_key
        self._entries: list[tuple[int, str, str | None]] = []

        # 1. Die .ui-Datei aus dem Designer laden
        ui_file = QFile(UI_PATH)
        if not ui_file.open(QFile.OpenModeFlag.ReadOnly):
            raise RuntimeError(f"Konnte UI-Datei nicht öffnen: {UI_PATH}")
        loader = QUiLoader()
        self.ui = loader.load(ui_file, None)
        ui_file.close()
        if self.ui is None:
            raise RuntimeError(f"Konnte UI-Datei nicht laden: {UI_PATH}")

        # 2. Tabelle konfigurieren
        header = self.ui.entriesTable.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.ui.entriesTable.verticalHeader().setVisible(False)

        # 3. Widgets mit Funktionen verbinden
        self.ui.passwordFeedbackLabel.setVisible(False)
        self.ui.generateButton.clicked.connect(self.on_generate_clicked)
        self.ui.saveButton.clicked.connect(self.on_confirm_clicked)
        self.ui.passwordInput.textChanged.connect(self.update_password_feedback)
        self.ui.showPasswordCheckBox.toggled.connect(self.toggle_password_visibility)
        self.ui.revealPasswordsCheckBox.toggled.connect(self.refresh_table_passwords)
        self.ui.copyButton.clicked.connect(self.on_copy_clicked)
        self.ui.deleteButton.clicked.connect(self.on_delete_clicked)

        # 4. Gespeicherte Einträge laden
        self.load_entries()

    def on_generate_clicked(self) -> None:
        self.ui.passwordInput.setText(generate_password())

    def toggle_password_visibility(self, checked: bool) -> None:
        mode = QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        self.ui.passwordInput.setEchoMode(mode)

    def update_password_feedback(self, password: str) -> None:
        if not password:
            self.ui.passwordFeedbackLabel.clear()
            self.ui.passwordFeedbackLabel.setVisible(False)
            return

        is_valid, feedback = check_password(password)
        if is_valid:
            self.ui.passwordFeedbackLabel.setText("✓ Starkes Passwort")
            self.ui.passwordFeedbackLabel.setStyleSheet("color: #2e7d32;")
        else:
            hints = feedback if isinstance(feedback, list) else [str(feedback)]
            self.ui.passwordFeedbackLabel.setText(
                "Hinweis (schwaches Passwort): " + " · ".join(hints)
            )
            self.ui.passwordFeedbackLabel.setStyleSheet("color: #b26a00;")
        self.ui.passwordFeedbackLabel.setVisible(True)

    def load_entries(self) -> None:
        self._entries.clear()
        self.ui.entriesTable.setRowCount(0)

        if self.encryption_key is None:
            return

        rows = get_password_entries()
        reveal = self.ui.revealPasswordsCheckBox.isChecked()
        self.ui.entriesTable.setRowCount(len(rows))

        for row_idx, (entry_id, username, encrypted_pw) in enumerate(rows):
            try:
                decrypted: str | None = decrypt_password(encrypted_pw, self.encryption_key)
            except InvalidToken:
                decrypted = None

            self._entries.append((entry_id, username, decrypted))
            self.ui.entriesTable.setItem(row_idx, 0, QTableWidgetItem(str(entry_id)))
            self.ui.entriesTable.setItem(row_idx, 1, QTableWidgetItem(username))
            pw_display = (
                "<Nicht entschlüsselbar>"
                if decrypted is None
                else (decrypted if reveal else "••••••••")
            )
            self.ui.entriesTable.setItem(row_idx, 2, QTableWidgetItem(pw_display))

    def refresh_table_passwords(self, reveal: bool) -> None:
        for row_idx, (_, _, decrypted) in enumerate(self._entries):
            pw_display = (
                "<Nicht entschlüsselbar>"
                if decrypted is None
                else (decrypted if reveal else "••••••••")
            )
            self.ui.entriesTable.setItem(row_idx, 2, QTableWidgetItem(pw_display))

    def _get_selected_row(self) -> int | None:
        row = self.ui.entriesTable.currentRow()
        if row < 0 or row >= len(self._entries):
            return None
        return row

    def on_copy_clicked(self) -> None:
        row = self._get_selected_row()
        if row is None:
            QMessageBox.information(
                self.ui,
                "Kein Eintrag ausgewählt",
                "Bitte wähle zuerst einen Eintrag aus der Tabelle aus.",
            )
            return

        _, username, decrypted = self._entries[row]
        if decrypted is None:
            QMessageBox.warning(
                self.ui,
                "Fehler",
                f"Das Passwort für '{username}' konnte nicht entschlüsselt werden.",
            )
            return

        QApplication.clipboard().setText(decrypted)
        QMessageBox.information(
            self.ui,
            "Kopiert",
            f"Passwort für '{username}' wurde in die Zwischenablage kopiert.",
        )

    def on_delete_clicked(self) -> None:
        row = self._get_selected_row()
        if row is None:
            QMessageBox.information(
                self.ui,
                "Kein Eintrag ausgewählt",
                "Bitte wähle zuerst einen Eintrag zum Löschen aus.",
            )
            return

        entry_id, username, _ = self._entries[row]
        reply = QMessageBox.question(
            self.ui,
            "Eintrag löschen",
            f"Möchtest du den Eintrag '{username}' (Nr. {entry_id}) wirklich löschen?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            delete_password_entry(entry_id)
            self.load_entries()

    def on_confirm_clicked(self):
        username = self.ui.usernameInput.text().strip()
        entered_password = self.ui.passwordInput.text()

        if not username:
            QMessageBox.warning(
                self.ui,
                "Fehlender Benutzername",
                "Bitte gib einen Benutzernamen ein.",
            )
            return

        if not entered_password:
            QMessageBox.warning(
                self.ui,
                "Fehlendes Passwort",
                "Bitte gib ein Passwort ein.",
            )
            return

        if self.encryption_key is not None:
            encrypted_pw = encrypt_password(entered_password, self.encryption_key)
            add_password_entry(username, encrypted_pw)
            self.ui.usernameInput.clear()
            self.ui.passwordInput.clear()
            self.load_entries()
            QMessageBox.information(
                self.ui,
                "Gespeichert",
                f"Zugangsdaten für '{username}' wurden verschlüsselt gespeichert!",
            )
        else:
            QMessageBox.information(self.ui, "Erfolg", "Passwort wurde geprüft!")


def start_app():
    init_db()
    app = QApplication(sys.argv)

    auth_dialog = AuthDialog()
    if auth_dialog.exec() != QDialog.DialogCode.Accepted or auth_dialog.derived_key is None:
        sys.exit(0)

    window = MainWindow(encryption_key=auth_dialog.derived_key)
    window.ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    start_app()