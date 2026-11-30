import sys
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile

# Unser Passwort-Validator aus validator.py
from validator import check_password


class MainWindow(QDialog):
    def __init__(self):
        super().__init__()

        # 1. Die .ui-Datei aus dem Designer laden
        ui_file = QFile("main_window.ui")
        ui_file.open(QFile.ReadOnly)
        loader = QUiLoader()
        self.ui = loader.load(ui_file, self)
        ui_file.close()

        # 2. Den Button mit einer Funktion verbinden
        self.ui.pushButton.clicked.connect(self.on_confirm_clicked)

    def on_confirm_clicked(self):
        # Den Text aus dem QLineEdit auslesen:
        entered_password = self.ui.lineEdit.text()

        # Mit unserer validator.py prüfen:
        is_valid, feedback = check_password(entered_password)

        if is_valid:
            QMessageBox.information(self, "Erfolg", "Passwort ist sicher und gültig!")
        else:
            # Fehlerliste für das Popup zusammenfügen
            error_msg = "\n".join(feedback)
            QMessageBox.warning(self, "Ungültiges Passwort", error_msg)


def start_app():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    start_app()