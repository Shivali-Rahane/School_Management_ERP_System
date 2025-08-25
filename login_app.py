
import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QMessageBox, QCheckBox
)
from PyQt5.QtCore import Qt

class DashboardWindow(QWidget):
    def __init__(self, user):
        super().__init__()
        self.setWindowTitle("Dashboard")
        self.setGeometry(150, 150, 300, 200)

        welcome_label = QLabel(f"Welcome, {user}!")
        welcome_label.setAlignment(Qt.AlignCenter)

        logout_button = QPushButton("Logout")
        logout_button.clicked.connect(self.logout)

        layout = QVBoxLayout()
        layout.addWidget(welcome_label)
        layout.addWidget(logout_button)
        self.setLayout(layout)

    def logout(self):
        self.close()
        login_window.show()

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login")
        self.setGeometry(100, 100, 350, 300)
        self.setup_ui()

    def setup_ui(self):
        self.username_label = QLabel("Username:")
        self.username_input = QLineEdit()

        self.password_label = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)

        self.show_password_checkbox = QCheckBox("Show Password")
        self.show_password_checkbox.toggled.connect(self.toggle_password_visibility)

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.login)

        layout = QVBoxLayout()
        layout.addWidget(self.username_label)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_label)
        layout.addWidget(self.password_input)
        layout.addWidget(self.show_password_checkbox)
        layout.addWidget(self.login_button)

        self.setLayout(layout)

    def toggle_password_visibility(self, checked):
        self.password_input.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)

    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if username == "" or password == "":
            QMessageBox.warning(self, "Error", "Please enter both username and password.")
            return

        try:
            with open("users.txt", "r") as file:
                users = file.readlines()
                for user in users:
                    saved_user, saved_pass = user.strip().split(":")
                    if username == saved_user and password == saved_pass:
                        QMessageBox.information(self, "Success", f"Welcome, {username}!")
                        self.hide()
                        self.dashboard = DashboardWindow(username)
                        self.dashboard.show()
                        return
        except FileNotFoundError:
            QMessageBox.critical(self, "Error", "users.txt file not found!")

        QMessageBox.warning(self, "Error", "Invalid username or password.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec_())
