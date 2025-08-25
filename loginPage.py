import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QVBoxLayout, QHBoxLayout,
    QCheckBox, QPushButton, QMessageBox, QSpacerItem, QSizePolicy
)
from PyQt5.QtGui import QPixmap, QFont, QCursor
from PyQt5.QtCore import Qt

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - Smart Mentoring System")
        self.setGeometry(100, 100, 400, 500)
        self.setStyleSheet("background-color: #f5f8fa;")

        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()

        # Logo
        logo = QLabel(self)
        pixmap = QPixmap("logo.png")  # Ensure this path is correct
        pixmap = pixmap.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo.setPixmap(pixmap)
        logo.setAlignment(Qt.AlignCenter)
        layout.addWidget(logo)

        # Title
        title = QLabel("Smart Mentoring System")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)

        layout.addSpacing(20)

        # Email Field
        email_label = QLabel("Email address")
        email_label.setFont(QFont("Arial", 10))
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your email")
        self.email_input.setFixedHeight(35)
        self.email_input.setStyleSheet("padding: 5px; font-size: 12px;")
        layout.addWidget(email_label)
        layout.addWidget(self.email_input)

        # Password Field
        password_label = QLabel("Password")
        password_label.setFont(QFont("Arial", 10))
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(35)
        self.password_input.setStyleSheet("padding: 5px; font-size: 12px;")
        layout.addWidget(password_label)
        layout.addWidget(self.password_input)

        # Remember me and Forgot password
        options_layout = QHBoxLayout()
        self.remember_checkbox = QCheckBox("Remember me")
        self.remember_checkbox.setFont(QFont("Arial", 9))
        options_layout.addWidget(self.remember_checkbox)

        spacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        options_layout.addItem(spacer)

        self.forgot_label = QLabel('<a href="#">Forgot password?</a>')
        self.forgot_label.setTextInteractionFlags(Qt.TextBrowserInteraction)
        self.forgot_label.setOpenExternalLinks(True)
        self.forgot_label.setFont(QFont("Arial", 9))
        options_layout.addWidget(self.forgot_label)

        layout.addLayout(options_layout)

        # Login Button
        self.login_button = QPushButton("Login")
        self.login_button.setCursor(QCursor(Qt.PointingHandCursor))
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #3c8dbc;
                color: white;
                padding: 10px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #367fa9;
            }
        """)
        self.login_button.clicked.connect(self.handle_login)
        layout.addSpacing(20)
        layout.addWidget(self.login_button)

        layout.addStretch()
        self.setLayout(layout)

    def handle_login(self):
        email = self.email_input.text()
        password = self.password_input.text()

        if email == "admin@example.com" and password == "password":
            QMessageBox.information(self, "Login Success", "Welcome to Smart Mentoring System!")
        else:
            QMessageBox.warning(self, "Login Failed", "Invalid email or password.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())
