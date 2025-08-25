from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton
from PyQt5.QtGui import QFont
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
