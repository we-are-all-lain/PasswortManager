import os
import sys
from PySide6.QtCore import QFile
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from crypto import encrypt_password
from login import authenticate, is_registered, register_master_password
from storage import add_password_entry, init_db
from validator import check_password

UI_PATH = os.path.join(os.path.dirname(__file__), "main_window.ui")


class AuthDialog(QDialog):
    """Dialog for first-time master password setup or subsequent login."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.derived_key: bytes | None = None
        self.registration_mode = not is_registered()

        layout = QVBoxLayout(self)

        if self.registration_mode:
            self.setWindowTitle("Masterpasswort einrichten")
            info_label = QLabel(
                "Erster Start: Bitte lege ein sicheres Masterpasswort für deinen Tresor fest."
            )
        else:
            self.setWindowTitle("Passwort-Manager – Login")
            info_label = QLabel(
                "Bitte gib dein Masterpasswort ein, um den Tresor zu entsperren."
            )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        layout.addWidget(QLabel("Masterpasswort:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)

        self.confirm_input: QLineEdit | None = None
        if self.registration_mode:
            layout.addWidget(QLabel("Masterpasswort wiederholen:"))
            self.confirm_input = QLineEdit()
            self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
            layout.addWidget(self.confirm_input)

        self.show_password_checkbox = QCheckBox("Passwort anzeigen")
        self.show_password_checkbox.toggled.connect(self.toggle_password_visibility)
        layout.addWidget(self.show_password_checkbox)

        button_text = "Tresor erstellen" if self.registration_mode else "Entsperren"
        self.submit_button = QPushButton(button_text)
        self.submit_button.setDefault(True)
        self.submit_button.clicked.connect(self.on_submit)
        layout.addWidget(self.submit_button)

        self.setMinimumWidth(360)

    def toggle_password_visibility(self, checked: bool) -> None:
        mode = QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        self.password_input.setEchoMode(mode)
        if self.confirm_input is not None:
            self.confirm_input.setEchoMode(mode)

    def on_submit(self) -> None:
        master_password = self.password_input.text()

        if self.registration_mode:
            confirm_password = (
                self.confirm_input.text() if self.confirm_input is not None else ""
            )
            success, messages, key = register_master_password(
                master_password,
                confirm_password=confirm_password,
            )
            if success and key is not None:
                self.derived_key = key
                QMessageBox.information(
                    self,
                    "Tresor eingerichtet",
                    "Masterpasswort wurde erfolgreich eingerichtet.",
                )
                self.accept()
            else:
                QMessageBox.warning(
                    self,
                    "Ungültiges Masterpasswort",
                    "\n".join(messages),
                )
        else:
            key = authenticate(master_password)
            if key is not None:
                self.derived_key = key
                self.accept()
            else:
                QMessageBox.warning(
                    self,
                    "Login fehlgeschlagen",
                    "Das eingegebene Masterpasswort ist falsch.",
                )
                self.password_input.clear()
                self.password_input.setFocus()


class MainWindow(QDialog):
    def __init__(self, encryption_key: bytes | None = None):
        super().__init__()
        self.encryption_key = encryption_key

        # 1. Die .ui-Datei aus dem Designer laden
        ui_file = QFile(UI_PATH)
        if not ui_file.open(QFile.OpenModeFlag.ReadOnly):
            raise RuntimeError(f"Konnte UI-Datei nicht öffnen: {UI_PATH}")
        loader = QUiLoader()
        self.ui = loader.load(ui_file, self)
        ui_file.close()

        # 2. Widgets mit Funktionen verbinden
        self.ui.pushButton.clicked.connect(self.on_confirm_clicked)
        self.ui.checkBox.toggled.connect(self.toggle_password_visibility)

    def toggle_password_visibility(self, checked: bool) -> None:
        if checked:
            self.ui.lineEdit.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.ui.lineEdit.setEchoMode(QLineEdit.EchoMode.Password)

    def on_confirm_clicked(self):
        username = self.ui.lineEdit_2.text().strip()
        entered_password = self.ui.lineEdit.text()

        if not username:
            QMessageBox.warning(
                self.ui,
                "Fehlender Benutzername",
                "Bitte gib einen Benutzernamen ein.",
            )
            return

        # Mit unserer validator.py prüfen:
        is_valid, feedback = check_password(entered_password)

        if not is_valid:
            # Fehlerliste für das Popup zusammenfügen
            error_msg = "\n".join(feedback)
            QMessageBox.warning(self.ui, "Ungültiges Passwort", error_msg)
            return

        if self.encryption_key is not None:
            encrypted_pw = encrypt_password(entered_password, self.encryption_key)
            add_password_entry(username, encrypted_pw)
            self.ui.lineEdit_2.clear()
            self.ui.lineEdit.clear()
            QMessageBox.information(
                self.ui,
                "Gespeichert",
                f"Zugangsdaten für '{username}' wurden verschlüsselt gespeichert!",
            )
        else:
            QMessageBox.information(self.ui, "Erfolg", "Passwort ist sicher und gültig!")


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