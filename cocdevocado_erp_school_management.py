from db_manager import create_users_table, validate_user
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QMessageBox, QComboBox, QCheckBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
import sys
import os 
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Codevocado School ERP - Login")
        self.setFixedSize(400, 350)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Title
        title = QLabel("Welcome to Codevocado School ERP")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Role selection
        role_layout = QHBoxLayout()
        role_label = QLabel("Role:")
        self.role_combo = QComboBox()
        self.role_combo.addItems(["Admin", "Teacher", "Student"])
        role_layout.addWidget(role_label)
        role_layout.addWidget(self.role_combo)
        layout.addLayout(role_layout)

        # Username
        layout.addWidget(QLabel("Username:"))
        self.username_input = QLineEdit()
        layout.addWidget(self.username_input)

        # Password
        layout.addWidget(QLabel("Password:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)

        # Show password checkbox
        self.show_checkbox = QCheckBox("Show Password")
        self.show_checkbox.toggled.connect(self.toggle_password)
        layout.addWidget(self.show_checkbox)

        # Login button
        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self.check_login)
        layout.addWidget(self.login_btn)

        self.setLayout(layout)

    def toggle_password(self):
        if self.show_checkbox.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.Password)

    def check_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        role = self.role_combo.currentText()

        # Simple hardcoded check
        if username == "admin" and password == "admin123" and role == "Admin":
            QMessageBox.information(self, "Login Successful", f"Welcome {role}")
        else:
            QMessageBox.warning(self, "Login Failed", "Invalid credentials")

if __name__ == "__main__":
 
    app = QApplication(sys.argv)

    # Load style
    style_path = os.path.join(os.path.dirname(__file__), "style.qss")
    with open(style_path, "r") as f:
       
     app = QApplication(sys.argv)
    window = LoginWindow()
    create_users_table()

    window.show()
    sys.exit(app.exec_())
