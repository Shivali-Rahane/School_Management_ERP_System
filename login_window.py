import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QMessageBox, QCheckBox
)
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtCore import Qt


class DashboardWindow(QWidget):
    def __init__(self, user, login_window):
        super().__init__()
        self.login_window = login_window
        self.setWindowTitle("Dashboard")
        self.setGeometry(200, 200, 400, 200)

        welcome = QLabel(f"Welcome, {user}!")
        welcome.setFont(QFont("Segoe UI", 16, QFont.Bold))
        welcome.setAlignment(Qt.AlignCenter)

        logout_button = QPushButton("Logout")
        logout_button.clicked.connect(self.logout)

        layout = QVBoxLayout()
        layout.addWidget(welcome)
        layout.addWidget(logout_button)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        self.setLayout(layout)

    def logout(self):
        self.close()
        self.login_window.show()


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login Page")
        self.setGeometry(100, 100, 400, 480)
        self.init_ui()
        self.apply_styles()

    def init_ui(self):
        self.logo_label = QLabel()
        try:
            pixmap = QPixmap("logo.png")
            self.logo_label.setPixmap(pixmap.scaled(100, 100, Qt.KeepAspectRatio))
        except:
            self.logo_label.setText("LOGO")
            self.logo_label.setFont(QFont("Arial", 24, QFont.Bold))
        self.logo_label.setAlignment(Qt.AlignCenter)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.handle_login)

        self.show_password_checkbox = QCheckBox("Show Password")
        self.show_password_checkbox.toggled.connect(self.toggle_password)

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.handle_login)

        layout = QVBoxLayout()
        layout.addWidget(self.logo_label)
        layout.addSpacing(10)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addWidget(self.show_password_checkbox)
        layout.addWidget(self.login_button)
        layout.setSpacing(15)
        layout.setContentsMargins(50, 40, 50, 40)
        self.setLayout(layout)

    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #eef2f7;
                font-family: 'Segoe UI';
                font-size: 14px;
                color: #333;
            }
            QLineEdit {
                padding: 10px;
                border: 1px solid #aaa;
                border-radius: 6px;
                background-color: #fff;
            }
            QPushButton {
                padding: 10px;
                background-color: #007acc;
                color: white;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #005b99;
            }
            QCheckBox {
                color: #444;
            }
        """)

    def toggle_password(self, checked):
        self.password_input.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if username and password:
            QMessageBox.information(self, "Success", f"Welcome {username}!")
            self.hide()
            self.dashboard = DashboardWindow(username, self)
            self.dashboard.show()
        else:
            QMessageBox.warning(self, "Login Failed", "Please enter both username and password.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())
