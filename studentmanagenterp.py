import os
import sys
import csv
import pickle
import requests
from functools import partial

from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QCompleter, QComboBox, QTextEdit,
    QTableWidgetItem, QFormLayout, QTableWidget, QFileDialog, QDateEdit,
    QScrollArea, QFrame, QCheckBox, QStackedWidget, QMenu, QAction,QCalendarWidget
)

from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import os
import sqlite3

def create_marks_table():
    conn = sqlite3.connect("school.db")
    cur = conn.cursor()

    # Optional: Uncomment below to drop the table and recreate it
    # cur.execute("DROP TABLE IF EXISTS marks")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            class TEXT NOT NULL,
            subject TEXT NOT NULL,
            marks_obtained INTEGER NOT NULL,
            total_marks INTEGER NOT NULL,
            grade TEXT
        )
    """)

    conn.commit()
    conn.close()

# ✅ Corrected constant name
USER_FILE = "users.txt"
MASTER_PASSWORD = "123"
MARKS_FILE = "marks_data.dat"


# ✅ Ensure the file with default users is created
import os
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QLineEdit, QMessageBox, QCompleter
)
from PyQt5.QtCore import Qt

USER_FILE = "users.txt"

def ensure_data_file():
    default_users = {
        "admin@gmail.com": ("123", "admin"),
        "teacher@gmail.com": ("123", "teacher"),
        "student@gmail.com": ("123", "student")
    }
    if not os.path.exists(USER_FILE):
        with open(USER_FILE, "w") as f:
            for email, (password, role) in default_users.items():
                f.write(f"{email},{password},{role}\n")

class LoginPage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("🎓 School ERP Login")
        self.setGeometry(400, 200, 420, 320)
        self.setStyleSheet("background-color: #f0f8f5;")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        title = QLabel("🔐 Welcome to School ERP")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2e7d32;")
        title.setAlignment(Qt.AlignCenter)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter email")
        self.email_input.setStyleSheet("padding: 8px; font-size: 14px;")

        emails = ["admin@gmail.com", "teacher@gmail.com", "student@gmail.com", "demo@gmail.com"]
        completer = QCompleter(emails)
        completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.email_input.setCompleter(completer)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet("padding: 8px; font-size: 14px;")

        toggle_layout = QHBoxLayout()
        self.toggle_button = QPushButton("Show")
        self.toggle_button.setCheckable(True)
        self.toggle_button.clicked.connect(self.toggle_password_visibility)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.toggle_button)

        login_button = QPushButton("Login")
        login_button.setStyleSheet("""
            background-color: #4caf50; color: white;
            padding: 10px; font-weight: bold; font-size: 16px;
        """)
        login_button.clicked.connect(self.bypass_login)

        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(self.email_input)
        layout.addWidget(self.password_input)
        layout.addLayout(toggle_layout)
        layout.addSpacing(10)
        layout.addWidget(login_button)
        layout.addStretch()

        self.setLayout(layout)

    def toggle_password_visibility(self):
        if self.toggle_button.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_button.setText("Hide")
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_button.setText("Show")

    def bypass_login(self):
        email = self.email_input.text().strip().lower()
        password = self.password_input.text().strip()
        print(f"[DEBUG] Bypass Login -> Email: {email}, Password: {password}")

        if not email or not password:
            QMessageBox.warning(self, "Login Failed", "Please enter both email and password.")
            return

        # Bypass logic: allow any login and assign role based on email
        if "admin" in email:
            role = "admin"
        elif "teacher" in email:
            role = "teacher"
        elif "student" in email:
            role = "student"
        else:
            role = "demo"

        QMessageBox.information(self, "Login Successful", f"Logged in as {role}")
        if self.app_ref:
            self.app_ref.goto_dashboard(email, role)

            
class SettingsPanel(QWidget):
    def __init__(self, email, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("⚙️ User Settings")
        self.setGeometry(300, 200, 400, 300)
        self.email = email

        layout = QVBoxLayout()

        self.email_label = QLabel("Update Email:")
        self.email_input = QLineEdit()
        self.email_input.setText(email)
        layout.addWidget(self.email_label)
        layout.addWidget(self.email_input)

        self.password_label = QLabel("Update Password:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter new password")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_label)
        layout.addWidget(self.password_input)

        update_btn = QPushButton("🔄 Update Account")
        update_btn.setStyleSheet("background-color: #0984e3; color: white; font-weight: bold;")
        update_btn.clicked.connect(self.update_account)
        layout.addWidget(update_btn)

        self.setLayout(layout)

    def update_account(self):
        new_email = self.email_input.text().strip()
        new_password = self.password_input.text().strip()

        if not new_email or not new_password:
            QMessageBox.warning(self, "Invalid Input", "Both fields are required.")
            return

        if not os.path.exists(USER_FILE):
            QMessageBox.critical(self, "Error", "User data file not found.")
            return

        updated = False
        new_lines = []

        with open(USER_FILE, "r") as file:
            for line in file:
                print("[📁 Reading Line]", line.strip())
                parts = line.strip().split(",")
                if len(parts) != 3:
                    continue

                email, password, role = parts
                if email == self.email:
                    new_lines.append(f"{new_email},{new_password},{role}\n")
                    updated = True
                else:
                    new_lines.append(line)

        if updated:
            with open(USER_FILE, "w") as file:
                file.writelines(new_lines)
            QMessageBox.information(self, "Success", "Account updated successfully.")
            self.email = new_email
            self.close()
        else:
            QMessageBox.warning(self, "Not Found", "User not found in database.")


from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QLineEdit, QCheckBox,
    QScrollArea, QMenu, QStackedWidget, QMessageBox
)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import random

class Dashboard(QWidget):
    def __init__(self, user_email, user_role, app_ref=None, parent=None):
        super().__init__(parent)
        self.user_email = user_email
        self.user_role = user_role
        self.app_ref = app_ref
        self.setWindowTitle("\U0001F3EB School Management Dashboard")
        self.setGeometry(100, 100, 1280, 800)
        self.setStyleSheet("""
            QWidget {
                background-color: #ecf0f1;
                font-family: 'Segoe UI', sans-serif;
            }
        """)

        outer_layout = QVBoxLayout(self)

        # Topbar
        dashboard_topbar = QHBoxLayout()
        dashboard_topbar.setContentsMargins(20, 10, 20, 10)
        dashboard_topbar.setSpacing(10)

        welcome_label = QLabel(f"\U0001F44B Welcome, {self.user_email} ({self.user_role})")
        welcome_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search modules...")
        self.search_bar.setStyleSheet("""
            QLineEdit {
                padding: 6px 12px;
                font-size: 14px;
                border-radius: 8px;
                border: 1px solid #ccc;
                min-width: 180px;
                max-width: 250px;
            }
        """)
        self.search_bar.textChanged.connect(self.filter_modules)

        # 📅 Calendar icon
        calendar_btn = QPushButton("📅")
        calendar_btn.setFixedSize(30, 30)
        calendar_btn.setStyleSheet("font-size: 18px; background: transparent; border: none;")
        calendar_btn.clicked.connect(self.show_calendar_page)

        menu_btn = QPushButton("⋮")
        menu_btn.setStyleSheet("color: #2c3e50; font-size: 18px; background: transparent; border: none;")
        menu_btn.setFixedSize(30, 30)

        menu = QMenu()
        settings_action = menu.addAction("⚙️ Settings")
        settings_action.triggered.connect(self.open_settings_panel)
        logout_action = menu.addAction("\U0001F512 Logout")
        logout_action.triggered.connect(self.logout_user)
        menu_btn.setMenu(menu)

        dashboard_topbar.addWidget(welcome_label)
        dashboard_topbar.addStretch()
        dashboard_topbar.addWidget(self.search_bar)
        dashboard_topbar.addWidget(calendar_btn)
        dashboard_topbar.addWidget(menu_btn)
        outer_layout.addLayout(dashboard_topbar)

        self.full_scroll_area = QScrollArea()
        self.full_scroll_area.setWidgetResizable(True)
        self.scrollable_container = QWidget()
        main_layout = QHBoxLayout(self.scrollable_container)

        # Sidebar
        sidebar = QVBoxLayout()
        sidebar.setSpacing(15)
        sidebar.setContentsMargins(20, 20, 20, 20)

        # Step 1 — Define your existing modules list
        self.modules = [
            ("\U0001F393 Student Admission", AdmissionForm),
            ("\U0001F4CB Attendance", AttendanceForm),
            ("\U0001F4B0 Fees Management", FeesPage),
            ("\U0001F469‍\U0001F3EB Teacher Management", TeacherPage),
            ("\U0001F5D3️ Timetable Management", TimetablePage),
            ("\U0001F4DD Exam Management", ExamPage),
            ("\U0001F389 Holiday Management", HolidayPage),
            ("\U0001F4DA Library Management", LibraryPage),
            ("\U0001F4DD Leave Application", LeaveApplicationPanel),
            ("\U0001F4DD Leave Approvals", LeaveApprovalPanel),
            ("\U0001F510 Generate Product Key", ProductKeyPage),
            ("\U0001F4E2 Advertisement", AdvertisementPage),
            ("\U0001F3A5 Video Panel", VideoPage),
            ("\U0001F4D2 Notes / Syllabus", NotesPage),
            ("\U0001F4C8 Marks & Report Card", MarksPage),
            ("\U0001F464 My Profile", lambda: ProfilePage(self.user_email, self.user_role)),
            ("\U0001F4AC Live Chat / Doubt Box", lambda: ChatPage(self.user_email, self.user_role))
        ]

        # Step 2 — Append your new Assignment Tracker module
        self.modules.append(("📚 Assignment Tracker", AssignmentTracker))

        self.module_buttons = []
        for text, Widget in self.modules:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: white;
                    padding: 10px;
                    border-radius: 6px;
                    font-size: 14px;
                    text-align: left;
                }
                QPushButton:hover {
                    background-color: #a29bfe;
                }
            """)
            btn.clicked.connect(lambda _, W=Widget: self.show_module(W))
            sidebar.addWidget(btn)
            self.module_buttons.append((btn, text.lower()))

        sidebar.addStretch()
        self.theme_toggle = QCheckBox("\U0001F319 Light / Dark")
        self.theme_toggle.setStyleSheet("color: white; font-weight: bold;")
        self.theme_toggle.stateChanged.connect(self.toggle_theme)
        sidebar.addWidget(self.theme_toggle)

        sidebar_container = QWidget()
        sidebar_container.setLayout(sidebar)
        sidebar_container.setStyleSheet("background-color: #6c5ce7;")

        sidebar_scroll = QScrollArea()
        sidebar_scroll.setWidgetResizable(True)
        sidebar_scroll.setWidget(sidebar_container)
        sidebar_scroll.setFixedWidth(260)
        sidebar_scroll.setStyleSheet("border: none; background-color: #6c5ce7;")

        # Right Panel
        right_panel = QVBoxLayout()
        self.stack = QStackedWidget()
        self.dashboard_widget = QWidget()
        dashboard_layout = QVBoxLayout(self.dashboard_widget)

        self.dashboard_placeholder = QLabel("\U0001F680 Welcome to Codevocado School ERP\nSmart Tools for Smarter Schools")
        self.dashboard_placeholder.setAlignment(Qt.AlignCenter)
        self.dashboard_placeholder.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #2d3436;
            background-color: #ffffff;
            padding: 30px;
            border-radius: 20px;
            margin: 20px;
        """)
        dashboard_layout.addWidget(self.dashboard_placeholder)

        self.chart_container = QVBoxLayout()
        self.chart_container.setContentsMargins(10, 10, 10, 10)
        self.chart_container.setSpacing(5)
        self.draw_static_chart()
        dashboard_layout.addLayout(self.chart_container)

        self.notice_layout = QVBoxLayout()
        self.notice_layout.setSpacing(10)
        self.notice_layout.setContentsMargins(10, 10, 10, 10)
        self.notice_layout.addStretch()

        scroll_widget = QWidget()
        scroll_widget.setLayout(self.notice_layout)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setStyleSheet("""
            background-color: #fff;
            border: 1px solid #dfe6e9;
            border-radius: 10px;
        """)
        scroll_area.setFixedHeight(180)

        input_layout = QHBoxLayout()
        self.notice_input = QLineEdit()
        self.notice_input.setPlaceholderText("Write a notice or reminder...")
        self.notice_input.setStyleSheet("""
            padding: 10px;
            font-size: 14px;
            border-radius: 10px;
            border: 1px solid #ccc;
        """)

        add_btn = QPushButton("\U0001F4CC Add Notice")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #00b894;
                color: white;
                padding: 10px;
                border-radius: 10px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #55efc4;
            }
        """)
        add_btn.clicked.connect(self.add_notice)
        input_layout.addWidget(self.notice_input)
        input_layout.addWidget(add_btn)

        dashboard_layout.addLayout(input_layout)
        dashboard_layout.addWidget(scroll_area)

        self.stack.addWidget(self.dashboard_widget)  # Index 0 = Dashboard
        self.calendar_widget = ScheduleCalendar()
        self.stack.addWidget(self.calendar_widget)  # Index 1 = Calendar Page
        right_panel.addWidget(self.stack)

        main_layout.addWidget(sidebar_scroll)
        main_layout.addLayout(right_panel)

        self.full_scroll_area.setWidget(self.scrollable_container)
        self.full_scroll_area.setStyleSheet("border: none;")
        outer_layout.addWidget(self.full_scroll_area)

    def show_calendar_page(self):
        self.stack.setCurrentIndex(1)

        layout = self.calendar_widget.layout()

        # Remove any existing Back buttons (prevents duplicates)
        for i in reversed(range(layout.count())):
            widget = layout.itemAt(i).widget()
            if isinstance(widget, QPushButton) and widget.text() == "⬅️ Back to Dashboard":
                layout.removeWidget(widget)
                widget.deleteLater()

        # Add Back button at the top
        back_btn = QPushButton("⬅️ Back to Dashboard")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #d63031;
                color: white;
                padding: 10px 20px;
                border-radius: 10px;
                font-weight: bold;
                font-size: 14px;
                margin-bottom: 10px;
            }
            QPushButton:hover {
                background-color: #e17055;
            }
        """)
        back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        layout.insertWidget(0, back_btn)

        # Ensure calendar shows navigation bar (month, year)
        self.calendar_widget.calendar.setNavigationBarVisible(True)

    def open_settings_panel(self):
        self.settings_window = SettingsPanel(email=self.user_email, app_ref=self.app_ref)
        self.settings_window.show()

    def logout_user(self):
        confirm = QMessageBox.question(self, "Logout", "Are you sure you want to logout?", QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes and self.app_ref:
            self.app_ref.setCentralWidget(LoginPage(self.app_ref))

    def toggle_theme(self, state):
        if state == Qt.Checked:
            self.setStyleSheet("background-color: #2c3e50; color: white;")
        else:
            self.setStyleSheet("")

    def add_notice(self):
        text = self.notice_input.text().strip()
        if text:
            row_layout = QHBoxLayout()
            label = QLabel(f"\U0001F514 {text}")
            label.setStyleSheet("font-size: 14px; background-color: #ffeaa7; padding: 8px; border-radius: 8px;")
            del_btn = QPushButton("❌")
            del_btn.setFixedSize(30, 30)
            del_btn.setStyleSheet("background-color: transparent; color: red; font-weight: bold;")
            del_btn.clicked.connect(lambda _, l=label, b=del_btn: self.remove_notice(l, b))
            container = QWidget()
            row_layout.addWidget(label)
            row_layout.addWidget(del_btn)
            container.setLayout(row_layout)
            self.notice_layout.insertWidget(0, container)
            self.notice_input.clear()

    def remove_notice(self, label, button):
        container = button.parent()
        self.notice_layout.removeWidget(container)
        container.setParent(None)

    def show_module(self, WidgetClass):
        self.module_window = QWidget()
        self.module_window.setWindowTitle("\U0001F4C2 Module Window")
        self.module_window.setGeometry(200, 100, 1000, 700)

        layout = QVBoxLayout()
        module_widget = WidgetClass()

        back_btn = QPushButton("⬅️ Back to Dashboard")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #d63031;
                color: white;
                padding: 10px;
                border-radius: 10px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #e17055;
            }
        """)
        back_btn.setFixedHeight(40)
        back_btn.clicked.connect(self.module_window.close)

        layout.addWidget(back_btn)
        layout.addWidget(module_widget)

        self.module_window.setLayout(layout)
        self.module_window.show()

    def draw_static_chart(self):
        figure = Figure(figsize=(6, 3.5))
        canvas = FigureCanvas(figure)
        ax = figure.add_subplot(111)

        classes = [str(i) for i in range(1, 11)]
        x = list(range(len(classes)))
        present = [random.randint(15, 25) for _ in classes]
        absent = [30 - p for p in present]

        bar_width = 0.4
        ax.bar([i - bar_width / 2 for i in x], present, width=bar_width, color="skyblue", label="Present")
        ax.bar([i + bar_width / 2 for i in x], absent, width=bar_width, color="pink", label="Absent")

        ax.set_title("Class-wise Attendance")
        ax.set_xlabel("Class")
        ax.set_ylabel("Students")
        ax.set_xticks(x)
        ax.set_xticklabels(classes)
        ax.legend()

        canvas.setStyleSheet("border-radius: 12px; background: white;")
        self.chart_container.addWidget(canvas)

    def filter_modules(self, text):
        text = text.lower()
        for btn, label in self.module_buttons:
            btn.setVisible(text in label)
    # ... rest of the Dashboard class remains unchanged ...

import sys
import requests
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QApplication, QTextEdit, QFrame
)
from PyQt5.QtCore import Qt


class ProductKeyPage(QWidget):
    def __init__(self, app_ref=None, parent=None):
        super().__init__(parent)
        self.app_ref = app_ref
        self.setWindowTitle("🔑 API-Based Product Key Generator")
        self.setGeometry(300, 100, 550, 750)
        self.setStyleSheet("background-color: #f8f8f8; font-size: 14px;")

        layout = QVBoxLayout()

        # Title
        title = QLabel("🔐 School Product Key Generator")
        title.setStyleSheet("font-size: 20px; font-weight: bold; padding: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Input Fields
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name")
        layout.addWidget(self.name_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email ID")
        layout.addWidget(self.email_input)

        self.mobile_input = QLineEdit()
        self.mobile_input.setPlaceholderText("Mobile Number")
        layout.addWidget(self.mobile_input)

        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Full Address")
        layout.addWidget(self.address_input)

        self.school_input = QLineEdit()
        self.school_input.setPlaceholderText("School Name")
        layout.addWidget(self.school_input)

        self.pincode_input = QLineEdit()
        self.pincode_input.setPlaceholderText("Pincode")
        layout.addWidget(self.pincode_input)

        self.state_input = QLineEdit()
        self.state_input.setPlaceholderText("State")
        layout.addWidget(self.state_input)

        self.district_input = QLineEdit()
        self.district_input.setPlaceholderText("District")
        layout.addWidget(self.district_input)

        # Generate Button
        generate_button = QPushButton("🔄 Generate Product Key")
        generate_button.clicked.connect(self.generate_key)
        generate_button.setStyleSheet("padding: 10px; background-color: #d0f0c0;")
        layout.addWidget(generate_button)

        # Response Display
        self.response_label = QTextEdit()
        self.response_label.setReadOnly(True)
        self.response_label.setStyleSheet("background-color: #ffffff; padding: 10px;")
        layout.addWidget(self.response_label)

        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)

        # Title for Key Lookup
        lookup_title = QLabel("🔍 Get User Details by Product Key")
        lookup_title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        lookup_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lookup_title)

        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("Enter Product Key")
        layout.addWidget(self.key_input)

        fetch_button = QPushButton("📋 Fetch Details")
        fetch_button.clicked.connect(self.fetch_details)
        fetch_button.setStyleSheet("padding: 10px; background-color: #cce5ff;")
        layout.addWidget(fetch_button)

        self.details_output = QTextEdit()
        self.details_output.setReadOnly(True)
        self.details_output.setStyleSheet("background-color: #ffffff; padding: 10px;")
        layout.addWidget(self.details_output)

        self.setLayout(layout)

    def generate_key(self):
        url = "https://webapi.codevocado.in/school-api/generate-key"
        headers = {"Content-Type": "application/json"}
        data = {
            "name": self.name_input.text().strip(),
            "email": self.email_input.text().strip(),
            "mobile": self.mobile_input.text().strip(),
            "address": self.address_input.text().strip(),
            "schoolname": self.school_input.text().strip(),
            "pincode": self.pincode_input.text().strip(),
            "state": self.state_input.text().strip(),
            "district": self.district_input.text().strip(),
        }

        # Validate inputs
        if not all(data.values()):
            QMessageBox.warning(self, "Missing Info", "⚠️ Please fill all the fields.")
            return

        try:
            response = requests.post(url, json=data, headers=headers)
            if response.status_code == 200:
                product_key = response.json().get("product_key", "No key returned.")
                self.response_label.setText(f"✅ Product Key:\n{product_key}")
                self.key_input.setText(product_key)  # Auto-fill for lookup
            else:
                self.response_label.setText(f"❌ Error: {response.status_code}\n{response.text}")
        except Exception as e:
            self.response_label.setText(f"⚠️ Exception occurred:\n{str(e)}")

    def fetch_details(self):
        key = self.key_input.text().strip()
        if not key:
            QMessageBox.warning(self, "Missing Key", "⚠️ Please enter a product key.")
            return

        url = f"https://webapi.codevocado.in/school-api/get-details?key={key}"

        try:
            response = requests.get(url)
            if response.status_code == 200:
                details = response.json()
                formatted = "\n".join([f"{k.capitalize()}: {v}" for k, v in details.items()])
                self.details_output.setText(f"✅ User Details:\n{formatted}")
            else:
                self.details_output.setText(f"❌ Error: {response.status_code}\n{response.text}")
        except Exception as e:
            self.details_output.setText(f"⚠️ Exception occurred:\n{str(e)}")

class AdvertisementPage(QWidget):
    def __init__(self, app_ref=None, parent=None):
        super().__init__(parent)
        self.app_ref = app_ref
        self.setWindowTitle("📢 Advertisement Panel")
        self.setStyleSheet("background-color: #f2f2f2;")
        layout = QVBoxLayout()

        # Product Key Input
        self.product_key_input = QLineEdit()
        self.product_key_input.setPlaceholderText("Enter your product key")
        self.product_key_input.setStyleSheet("padding: 8px; font-size: 14px;")
        layout.addWidget(self.product_key_input)

        # Fetch Button
        fetch_btn = QPushButton("Fetch Advertisements")
        fetch_btn.setStyleSheet("""
            padding: 10px; 
            background-color: #007bff; 
            color: white; 
            font-size: 16px; 
            border-radius: 8px;
        """)
        fetch_btn.clicked.connect(self.fetch_ads)
        layout.addWidget(fetch_btn)

        # Scrollable Area
        self.ads_area = QScrollArea()
        self.ads_area.setWidgetResizable(True)

        self.ads_widget = QWidget()
        self.ads_container = QVBoxLayout()
        self.ads_widget.setLayout(self.ads_container)

        self.ads_area.setWidget(self.ads_widget)
        layout.addWidget(self.ads_area)

        # Status Label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: green; padding: 5px;")
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    def fetch_ads(self):
        key = self.product_key_input.text().strip()
        if not key:
            self.status_label.setText("⚠️ Product key is required.")
            return

        # Clear existing ads
        self.clear_ads()

        try:
            url = f"https://webapi.codevocado.in/school-api/get-ads?key={key}"
            response = requests.get(url)

            if response.status_code == 200:
                data = response.json()
                ads = data.get("ads", {})
                images = ads.get("images", [])
                videos = ads.get("videos", [])

                if not images and not videos:
                    self.status_label.setText("ℹ️ No advertisements found for this key.")
                    return

                # Display images
                for img_url in images:
                    try:
                        img_data = requests.get(img_url).content
                        pixmap = QPixmap()
                        pixmap.loadFromData(img_data)
                        label = QLabel()
                        label.setPixmap(pixmap.scaledToHeight(180, Qt.SmoothTransformation))
                        self.ads_container.addWidget(label)
                    except Exception as e:
                        err_label = QLabel(f"⚠️ Failed to load image: {img_url}")
                        self.ads_container.addWidget(err_label)

                # Display video URLs as text (or use media player if needed)
                for video_url in videos:
                    video_label = QLabel(f"🎥 Video Ad: {video_url}")
                    video_label.setStyleSheet("font-style: italic; color: #444;")
                    self.ads_container.addWidget(video_label)

                self.status_label.setText("✅ Advertisements loaded successfully.")
            else:
                error_message = response.json().get("error", "Failed to load advertisements.")
                self.status_label.setText(f"❌ {error_message}")

        except Exception as e:
            self.status_label.setText(f"❌ Network error: {str(e)}")

    def clear_ads(self):
        while self.ads_container.count():
            child = self.ads_container.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox,
    QListWidget, QListWidgetItem, QHBoxLayout, QSizePolicy
)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import Qt
import requests


class VideoPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎥 Advertisement Viewer")
        self.setGeometry(100, 50, 1200, 800)
        self.setStyleSheet("font-size: 14px; background-color: #f5f5f5;")

        self.layout = QVBoxLayout(self)

        # Top input and button layout
        input_layout = QHBoxLayout()
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("🔑 Enter your product key here...")
        self.key_input.setMinimumHeight(40)
        input_layout.addWidget(self.key_input)

        self.validate_button = QPushButton("✔️ Fetch Advertisements")
        self.validate_button.setMinimumHeight(40)
        self.validate_button.clicked.connect(self.fetch_ads)
        input_layout.addWidget(self.validate_button)

        self.layout.addLayout(input_layout)

        # List of ads (small height)
        self.ad_list = QListWidget()
        self.ad_list.setMaximumHeight(150)
        self.ad_list.itemClicked.connect(self.play_selected_video)
        self.layout.addWidget(self.ad_list)

        # Fullscreen-style video player
        self.video_player = QWebEngineView()
        self.video_player.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.layout.addWidget(self.video_player, stretch=1)

    def fetch_ads(self):
        key = self.key_input.text().strip()
        if not key:
            QMessageBox.warning(self, "Missing Key", "Please enter a product key.")
            return

        ads_url = f"https://webapi.codevocado.in/school-api/get-ads?key={key}"
        try:
            response = requests.get(ads_url)
            data = response.json()
            self.ad_list.clear()

            if "ads" in data and "videos" in data["ads"]:
                videos = data["ads"]["videos"]
                if not videos:
                    QMessageBox.information(self, "No Ads", "No video advertisements found.")
                    return

                for video_url in videos:
                    item = QListWidgetItem(video_url)
                    self.ad_list.addItem(item)

                QMessageBox.information(self, "Success", "✅ Video ads fetched successfully.")
            else:
                QMessageBox.warning(self, "Invalid", "❌ Invalid product key or no ads available.")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error fetching ads:\n{str(e)}")

    def play_selected_video(self, item):
        video_url = item.text()

        if "youtube.com" in video_url or "youtu.be" in video_url:
            # Extract YouTube video ID
            video_id = ""
            if "watch?v=" in video_url:
                video_id = video_url.split("watch?v=")[-1].split("&")[0]
            elif "youtu.be/" in video_url:
                video_id = video_url.split("youtu.be/")[-1].split("?")[0]

            if video_id:
                embed_url = f"https://www.youtube.com/embed/{video_id}?autoplay=1&rel=0&modestbranding=1&fs=1"
                html = f"""
                <html>
                <head>
                    <style>
                        html, body {{
                            margin: 0;
                            height: 100%;
                            background-color: black;
                            overflow: hidden;
                        }}
                        iframe {{
                            position: absolute;
                            top: 0; left: 0;
                            width: 100%;
                            height: 100%;
                            border: none;
                        }}
                    </style>
                </head>
                <body>
                    <iframe src="{embed_url}" allow="autoplay; fullscreen" allowfullscreen></iframe>
                </body>
                </html>
                """
                self.video_player.setHtml(html)
            else:
                QMessageBox.warning(self, "Invalid URL", "Could not parse YouTube video ID.")
        else:
            # Assume it's a direct .mp4 link
            html = f"""
            <html>
            <head>
                <style>
                    html, body {{
                        margin: 0;
                        height: 100%;
                        background-color: black;
                        overflow: hidden;
                    }}
                    video {{
                        width: 100%;
                        height: 100%;
                        object-fit: cover;
                    }}
                </style>
            </head>
            <body>
                <video controls autoplay playsinline muted>
                    <source src="{video_url}" type="video/mp4">
                    Your browser does not support the video tag.
                </video>
            </body>
            </html>
            """
            self.video_player.setHtml(html)
            
class NoticeReminderPanel(QWidget):
    def __init__(self, storage_file='notices.pkl', parent=None):
        super().__init__(parent)
        self.storage_file = storage_file
        self.notices = []
        self.init_ui()
        self.load_notices()

    def init_ui(self):
        layout = QVBoxLayout()

        # Input form
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Title")
        self.message_input = QTextEdit()
        self.message_input.setPlaceholderText("Message")

        add_btn = QPushButton("Add Notice / Reminder")
        add_btn.clicked.connect(self.add_notice)

        layout.addWidget(QLabel("<h3>Add New Notice / Reminder</h3>"))
        layout.addWidget(self.title_input)
        layout.addWidget(self.message_input)
        layout.addWidget(add_btn)

        # Scrollable display area
        self.notice_area = QVBoxLayout()
        self.notice_area.setAlignment(Qt.AlignTop)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_content.setLayout(self.notice_area)
        scroll.setWidget(scroll_content)

        layout.addWidget(QLabel("<h3>All Notices / Reminders</h3>"))
        layout.addWidget(scroll)

        self.setLayout(layout)

    def add_notice(self):
        title = self.title_input.text().strip()
        message = self.message_input.toPlainText().strip()
        if not title or not message:
            QMessageBox.warning(self, "Missing Info", "Please fill in both title and message.")
            return

        notice = {"title": title, "message": message}
        self.notices.append(notice)
        self.save_notices()
        self.display_notice(notice)

        self.title_input.clear()
        self.message_input.clear()

    def display_notice(self, notice):
        card = QFrame()
        card.setFrameShape(QFrame.StyledPanel)
        card.setStyleSheet("background-color: #f1f1f1; border-radius: 10px; padding: 10px;")
        vbox = QVBoxLayout()

        title_label = QLabel(f"<b>{notice['title']}</b>")
        message_label = QLabel(notice['message'])
        message_label.setWordWrap(True)

        del_btn = QPushButton("Delete")
        del_btn.setStyleSheet("background-color: #e74c3c; color: white; padding: 5px;")
        del_btn.clicked.connect(lambda: self.delete_notice(notice, card))

        vbox.addWidget(title_label)
        vbox.addWidget(message_label)
        vbox.addWidget(del_btn)
        card.setLayout(vbox)

        self.notice_area.addWidget(card)

    def delete_notice(self, notice, widget):
        self.notices.remove(notice)
        self.save_notices()
        widget.setParent(None)

    def load_notices(self):
        if os.path.exists(self.storage_file):
            with open(self.storage_file, 'rb') as f:
                self.notices = pickle.load(f)
            for notice in self.notices:
                self.display_notice(notice)

    def save_notices(self):
        with open(self.storage_file, 'wb') as f:
            pickle.dump(self.notices, f)

class AdmissionForm(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("🎓 Student Admission")

        self.admission_data = []
        self.uploaded_file = ""

        self.setStyleSheet("""
            QWidget { background-color: #fffaf0; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QComboBox {
                border: 1.5px solid #ffa07a; border-radius: 8px;
                padding: 6px; background-color: white; color: #000066;
            }
            QPushButton {
                background-color: #ffa07a; color: white; padding: 8px;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #ff6347; }
        """)

        layout = QVBoxLayout(self)

        form_layout = QFormLayout()
        self.name_input = QLineEdit()
        self.class_input = QComboBox()
        self.class_input.addItems(["Select"] + [str(i) for i in range(1, 13)])
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()

        form_layout.addRow("Name:", self.name_input)
        form_layout.addRow("Class:", self.class_input)
        form_layout.addRow("Phone:", self.phone_input)
        form_layout.addRow("Email:", self.email_input)

        layout.addLayout(form_layout)

        self.upload_btn = QPushButton("📁 Upload Photo or Document")
        self.upload_btn.clicked.connect(self.upload_file)
        layout.addWidget(self.upload_btn)

        self.add_btn = QPushButton("➕ Submit Admission")
        self.add_btn.clicked.connect(self.save_admission)
        layout.addWidget(self.add_btn)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Class", "Phone", "Email", "File"])
        layout.addWidget(QLabel("🗂️ Admission Records"))
        layout.addWidget(self.table)

        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        layout.addWidget(self.export_btn)

        self.viewDataBtn = QPushButton("📄 View .dat File Data")
        self.viewDataBtn.clicked.connect(self.view_dat_file)
        layout.addWidget(self.viewDataBtn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        layout.addWidget(self.back_btn)

        self.load_admissions_from_file()

    def upload_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select File", "", "All Files (*.*)")
        if file_path:
            self.uploaded_file = file_path
            QMessageBox.information(self, "Uploaded", f"File attached: {os.path.basename(file_path)}")

    def save_admission(self):
        name = self.name_input.text()
        class_val = self.class_input.currentText()
        phone = self.phone_input.text()
        email = self.email_input.text()

        if class_val == "Select" or not all([name, phone, email]):
            QMessageBox.warning(self, "Incomplete", "Please fill all fields.")
            return

        self.admission_data.append([
            name, class_val, phone, email, os.path.basename(self.uploaded_file or "N/A")
        ])

        self.name_input.clear()
        self.class_input.setCurrentIndex(0)
        self.phone_input.clear()
        self.email_input.clear()
        self.uploaded_file = ""

        self.load_admissions()

        with open("student_data.dat", "wb") as file:
            pickle.dump(self.admission_data, file)

        QMessageBox.information(self, "Success", "Admission saved.")

    def load_admissions(self):
        self.table.setRowCount(len(self.admission_data))
        for row, data in enumerate(self.admission_data):
            for col, val in enumerate(data):
                self.table.setItem(row, col, QTableWidgetItem(str(val)))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save File", "admissions.csv", "CSV Files (*.csv)")
        if path:
            with open(path, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Name", "Class", "Phone", "Email", "Uploaded File"])
                writer.writerows(self.admission_data)
            QMessageBox.information(self, "Exported", f"CSV saved to {path}")

    def view_dat_file(self):
        try:
            with open("student_data.dat", "rb") as file:
                data = pickle.load(file)

            msg = QMessageBox()
            msg.setWindowTitle("Saved .dat File Content")
            msg.setText(f"📄 Data:\n\n{data}")
            msg.exec_()

        except FileNotFoundError:
            QMessageBox.warning(self, "File Not Found", "❌ student_data.dat file not found!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"⚠️ Failed to load file:\n{str(e)}")

    def load_admissions_from_file(self):
        try:
            with open("student_data.dat", "rb") as file:
                self.admission_data = pickle.load(file)
                self.load_admissions()
        except:
            pass

    def back_to_dashboard(self):
        self.close()
        if self.app_ref:
            self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)

from PyQt5.QtCore import QDate
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
import pickle

import csv

class AttendanceForm(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("📋 Attendance Management")

        self.data_file = "attendance.dat"
        self.attendance_data = self.load_attendance_data()

        self.setStyleSheet("""
            QWidget { background-color: #fffaf0; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QComboBox, QDateEdit {
                border: 1.5px solid #ffa07a; border-radius: 8px;
                padding: 6px; background-color: white; color: #000;
            }
            QPushButton {
                background-color: #ffa07a; color: white; padding: 8px;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #ff7f50; }
        """)

        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        form_layout = QVBoxLayout(content)

        # --- Input Fields ---
        self.name_input = QLineEdit()
        self.class_input = QComboBox()
        self.class_input.addItems(["Select"] + [str(i) for i in range(1, 11)])
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.status_input = QComboBox()
        self.status_input.addItems(["Present", "Absent", "Leave"])

        form = QFormLayout()
        form.addRow("Student Name:", self.name_input)
        form.addRow("Class:", self.class_input)
        form.addRow("Date:", self.date_input)
        form.addRow("Status:", self.status_input)
        form_layout.addLayout(form)

        # --- Buttons ---
        self.add_btn = QPushButton("➕ Mark Attendance")
        self.add_btn.clicked.connect(self.add_attendance)
        form_layout.addWidget(self.add_btn)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Name or Date")
        self.search_input.textChanged.connect(self.search_attendance)
        form_layout.addWidget(self.search_input)

        # --- Attendance Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Name", "Class", "Date", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        form_layout.addWidget(QLabel("📄 Attendance Records"))
        form_layout.addWidget(self.table)

        # --- Export CSV ---
        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        form_layout.addWidget(self.export_btn)

        # ✅ View .dat File Button
        self.view_dat_btn = QPushButton("📄 View .dat File Data")
        self.view_dat_btn.clicked.connect(self.view_dat_file)
        form_layout.addWidget(self.view_dat_btn)

        # --- Attendance Chart (Bar Graph) ---
        self.chart_widget = AttendanceChartWidget(self.attendance_data)
        form_layout.addWidget(self.chart_widget)

        # --- Back to Dashboard ---
        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        form_layout.addWidget(self.back_btn)

        scroll.setWidget(content)
        layout.addWidget(scroll)

        self.load_table()

    def load_attendance_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except Exception:
                return []
        return []

    def save_attendance_data(self):
        with open(self.data_file, "wb") as f:
            pickle.dump(self.attendance_data, f)

    def add_attendance(self):
        name = self.name_input.text().strip()
        cls = self.class_input.currentText()
        date = self.date_input.date().toString("yyyy-MM-dd")
        status = self.status_input.currentText()

        if not name or cls == "Select":
            QMessageBox.warning(self, "Error", "Please fill all fields.")
            return

        entry = {"name": name, "class": cls, "date": date, "status": status}
        self.attendance_data.append(entry)
        self.save_attendance_data()
        self.load_table()

        self.name_input.clear()
        self.class_input.setCurrentIndex(0)
        self.date_input.setDate(QDate.currentDate())
        self.status_input.setCurrentIndex(0)

        # Update the chart with new data
        self.chart_widget.plot_chart(self.attendance_data)

        QMessageBox.information(self, "Saved", "Attendance marked successfully.")

    def load_table(self):
        self.table.setRowCount(len(self.attendance_data))
        for row, record in enumerate(self.attendance_data):
            self.table.setItem(row, 0, QTableWidgetItem(record["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(record["class"]))
            self.table.setItem(row, 2, QTableWidgetItem(record["date"]))
            self.table.setItem(row, 3, QTableWidgetItem(record["status"]))

    def search_attendance(self, text):
        filtered = [
            r for r in self.attendance_data
            if text.lower() in r["name"].lower() or text in r["date"]
        ]
        self.table.setRowCount(len(filtered))
        for row, record in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(record["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(record["class"]))
            self.table.setItem(row, 2, QTableWidgetItem(record["date"]))
            self.table.setItem(row, 3, QTableWidgetItem(record["status"]))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "attendance.csv", "CSV Files (*.csv)")
        if path:
            with open(path, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Name", "Class", "Date", "Status"])
                for entry in self.attendance_data:
                    writer.writerow([entry["name"], entry["class"], entry["date"], entry["status"]])
            QMessageBox.information(self, "Exported", f"CSV saved to {path}")

    def view_dat_file(self):
        try:
            with open(self.data_file, "rb") as file:
                data = pickle.load(file)

            formatted_data = "\n".join(
                [f"{i+1}. {r['name']} | Class {r['class']} | {r['date']} | {r['status']}" for i, r in enumerate(data)]
            )

            msg = QMessageBox()
            msg.setWindowTitle("📋 Attendance .dat File Content")
            msg.setText(f"📄 Attendance Records:\n\n{formatted_data}")
            msg.exec_()

        except FileNotFoundError:
            QMessageBox.warning(self, "File Not Found", "❌ attendance.dat file not found!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"⚠️ Failed to load file:\n{str(e)}")

    def back_to_dashboard(self):
        self.close()
        if self.app_ref and hasattr(self.app_ref, "goto_dashboard"):
            self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)


# --- AttendanceChartWidget for Data Visualization ---
class AttendanceChartWidget(QWidget):
    def __init__(self, attendance_data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📊 Attendance Chart")
        self.setStyleSheet("background-color: #f0f8ff; font-size: 14px;")
        layout = QVBoxLayout()

        title = QLabel("📊 Class-wise Attendance Chart")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title)

        self.canvas = FigureCanvas(plt.figure(figsize=(8, 4)))
        layout.addWidget(self.canvas)

        self.setLayout(layout)

        if attendance_data is None:
            attendance_data = []
        
        self.plot_chart(attendance_data)

    def plot_chart(self, data):
        ax = self.canvas.figure.add_subplot(111)
        ax.clear()

        # Aggregate attendance data by class
        class_data = {}
        for entry in data:
            cls = entry["class"]
            status = entry["status"]
            if cls not in class_data:
                class_data[cls] = {"Present": 0, "Absent": 0, "Leave": 0}
            class_data[cls][status] += 1

        classes = sorted(class_data.keys())
        present = [class_data[cls]["Present"] for cls in classes]
        absent = [class_data[cls]["Absent"] for cls in classes]
        leave = [class_data[cls]["Leave"] for cls in classes]

        x = range(len(classes))
        bar_width = 0.25

        ax.bar(x, present, width=bar_width, label="Present", color="#4CAF50")
        ax.bar([p + bar_width for p in x], absent, width=bar_width, label="Absent", color="#F44336")
        ax.bar([p + 2 * bar_width for p in x], leave, width=bar_width, label="Leave", color="#FFEB3B")

        ax.set_xlabel("Class")
        ax.set_ylabel("No. of Students")
        ax.set_title("Class-wise Attendance")
        ax.set_xticks([p + bar_width for p in x])
        ax.set_xticklabels(classes)
        ax.legend()

        self.canvas.draw()

class FeesPage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.setWindowTitle("💰 Fees Management Panel")
        self.setGeometry(200, 100, 800, 500)
        self.app_ref = app_ref
        self.fees_file = "fees_data.dat"  # Stores data in .dat file using pickle

        # Form Elements
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter student name")

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Enter amount")

        self.class_input = QLineEdit()
        self.class_input.setPlaceholderText("Enter class")

        self.status_input = QComboBox()
        self.status_input.addItems(["Paid", "Pending"])

        # Buttons
        self.save_button = QPushButton("💾 Save")
        self.save_button.clicked.connect(self.save_data)

        self.export_button = QPushButton("📤 Export to CSV")
        self.export_button.clicked.connect(self.export_to_csv)

        self.back_button = QPushButton("⬅️ Back to Dashboard")
        self.back_button.clicked.connect(self.go_back)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Name", "Amount", "Class", "Status"])
        self.load_data()

        # Layouts
        form_layout = QHBoxLayout()
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(self.amount_input)
        form_layout.addWidget(self.class_input)
        form_layout.addWidget(self.status_input)
        form_layout.addWidget(self.save_button)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.export_button)
        button_layout.addWidget(self.back_button)

        main_layout = QVBoxLayout()
        main_layout.addLayout(form_layout)
        main_layout.addWidget(self.table)
        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def save_data(self):
        name = self.name_input.text()
        amount = self.amount_input.text()
        class_name = self.class_input.text()
        status = self.status_input.currentText()

        if not name or not amount or not class_name:
            QMessageBox.warning(self, "Input Error", "Please fill all the fields!")
            return

        try:
            amount = float(amount)
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Amount must be a number!")
            return

        data = {"name": name, "amount": amount, "class": class_name, "status": status}
        fees_data = self.load_data_from_file()
        fees_data.append(data)

        with open(self.fees_file, "wb") as f:
            pickle.dump(fees_data, f)

        self.name_input.clear()
        self.amount_input.clear()
        self.class_input.clear()
        self.status_input.setCurrentIndex(0)
        self.load_data()

    def load_data_from_file(self):
        try:
            with open(self.fees_file, "rb") as f:
                return pickle.load(f)
        except (FileNotFoundError, EOFError):
            return []

    def load_data(self):
        data = self.load_data_from_file()
        self.table.setRowCount(len(data))
        for row, entry in enumerate(data):
            self.table.setItem(row, 0, QTableWidgetItem(entry["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(str(entry["amount"])))
            self.table.setItem(row, 2, QTableWidgetItem(entry["class"]))
            self.table.setItem(row, 3, QTableWidgetItem(entry["status"]))

    def export_to_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "", "CSV Files (*.csv)")
        if path:
            data = self.load_data_from_file()
            with open(path, mode='w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["Name", "Amount", "Class", "Status"])
                for entry in data:
                    writer.writerow([entry["name"], entry["amount"], entry["class"], entry["status"]])
            QMessageBox.information(self, "Exported", "Data exported successfully!")

    def go_back(self):
        if self.app_ref:
            self.close()
            self.app_ref.goto_dashboard()
            
class TeacherPage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("👩‍🏫 Teacher Management")
        self.setGeometry(250, 120, 850, 600)

        self.data_file = "teachers.dat"
        self.teachers_data = self.load_teachers_data()

        self.setStyleSheet("""
            QWidget { background-color: #fffaf0; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QComboBox {
                border: 1.5px solid #cd853f; border-radius: 8px;
                padding: 6px; background-color: white; color: #4b2e1e;
            }
            QPushButton {
                background-color: #cd853f; color: white; padding: 8px;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #a0522d; }
        """)

        main_layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)

        # Form Section
        form_layout = QFormLayout()
        self.name_input = QLineEdit()
        self.subject_input = QLineEdit()
        self.qualification_input = QLineEdit()
        self.experience_input = QLineEdit()

        form_layout.addRow("Name:", self.name_input)
        form_layout.addRow("Subject:", self.subject_input)
        form_layout.addRow("Qualification:", self.qualification_input)
        form_layout.addRow("Experience (years):", self.experience_input)
        content_layout.addLayout(form_layout)

        # Buttons
        self.add_btn = QPushButton("➕ Add Teacher")
        self.add_btn.clicked.connect(self.add_teacher)
        content_layout.addWidget(self.add_btn)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Name or Subject")
        self.search_input.textChanged.connect(self.search_teachers)
        content_layout.addWidget(self.search_input)

        # Table
        content_layout.addWidget(QLabel("📘 Teachers List"))
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Name", "Subject", "Qualification", "Experience"])
        self.table.horizontalHeader().setStretchLastSection(True)
        content_layout.addWidget(self.table)

        # Export + Back
        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        content_layout.addWidget(self.export_btn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        content_layout.addWidget(self.back_btn)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)
        self.load_table()

    def back_to_dashboard(self):
        self.close()

    def load_teachers_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except Exception:
                return []
        return []

    def save_teachers_data(self):
        with open(self.data_file, "wb") as f:
            pickle.dump(self.teachers_data, f)

    def add_teacher(self):
        name = self.name_input.text().strip()
        subject = self.subject_input.text().strip()
        qualification = self.qualification_input.text().strip()
        experience = self.experience_input.text().strip()

        if not name or not subject or not qualification or not experience:
            QMessageBox.warning(self, "Incomplete", "Please fill all fields.")
            return

        if not experience.isdigit():
            QMessageBox.warning(self, "Invalid Input", "Experience must be a number.")
            return

        record = {
            "name": name,
            "subject": subject,
            "qualification": qualification,
            "experience": experience
        }

        self.teachers_data.append(record)
        self.save_teachers_data()
        self.load_table()

        self.name_input.clear()
        self.subject_input.clear()
        self.qualification_input.clear()
        self.experience_input.clear()

        QMessageBox.information(self, "Added", "Teacher record saved successfully.")

    def load_table(self):
        self.table.setRowCount(len(self.teachers_data))
        for row, t in enumerate(self.teachers_data):
            self.table.setItem(row, 0, QTableWidgetItem(t["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(t["subject"]))
            self.table.setItem(row, 2, QTableWidgetItem(t["qualification"]))
            self.table.setItem(row, 3, QTableWidgetItem(t["experience"]))

    def search_teachers(self, text):
        text = text.lower()
        filtered = [t for t in self.teachers_data if text in t["name"].lower() or text in t["subject"].lower()]
        self.table.setRowCount(len(filtered))
        for row, t in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(t["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(t["subject"]))
            self.table.setItem(row, 2, QTableWidgetItem(t["qualification"]))
            self.table.setItem(row, 3, QTableWidgetItem(t["experience"]))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "teachers.csv", "CSV Files (*.csv)")
        if path:
            try:
                with open(path, "w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Name", "Subject", "Qualification", "Experience"])
                    for t in self.teachers_data:
                        writer.writerow([t["name"], t["subject"], t["qualification"], t["experience"]])
                QMessageBox.information(self, "Exported", f"CSV saved to {path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))

class TimetablePage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("📅 Timetable Management")
        self.setGeometry(250, 100, 900, 600)

        self.data_file = "timetable.dat"
        self.timetable_data = self.load_timetable_data()

        self.setStyleSheet("""
            QWidget { background-color: #f5f5ff; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QComboBox {
                border: 1.5px solid #4169e1; border-radius: 8px;
                padding: 6px; background-color: white; color: #000066;
            }
            QPushButton {
                background-color: #4169e1; color: white; padding: 8px;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #27408b; }
        """)

        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)

        # --- Form Section ---
        form_layout = QFormLayout()
        self.class_input = QComboBox()
        self.class_input.addItems(["Select"] + [str(i) for i in range(1, 11)])

        self.day_input = QComboBox()
        self.day_input.addItems(["Select", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"])

        self.period_input = QComboBox()
        self.period_input.addItems(["Select"] + [str(i) for i in range(1, 9)])

        self.subject_input = QLineEdit()
        self.teacher_input = QLineEdit()

        form_layout.addRow("Class:", self.class_input)
        form_layout.addRow("Day:", self.day_input)
        form_layout.addRow("Period:", self.period_input)
        form_layout.addRow("Subject:", self.subject_input)
        form_layout.addRow("Teacher:", self.teacher_input)

        content_layout.addLayout(form_layout)

        self.add_btn = QPushButton("➕ Add to Timetable")
        self.add_btn.clicked.connect(self.add_period)
        content_layout.addWidget(self.add_btn)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Class or Teacher")
        self.search_input.textChanged.connect(self.search_timetable)
        content_layout.addWidget(self.search_input)

        # --- Table Section ---
        content_layout.addWidget(QLabel("📘 Timetable Records"))
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Class", "Day", "Period", "Subject", "Teacher"])
        self.table.horizontalHeader().setStretchLastSection(True)
        content_layout.addWidget(self.table)

        # --- Buttons ---
        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        content_layout.addWidget(self.export_btn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        content_layout.addWidget(self.back_btn)

        scroll.setWidget(content)
        layout.addWidget(scroll)
        self.load_table()

    def load_timetable_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except:
                return []
        return []

    def save_timetable_data(self):
        with open(self.data_file, "wb") as f:
            pickle.dump(self.timetable_data, f)

    def add_period(self):
        cls = self.class_input.currentText()
        day = self.day_input.currentText()
        period = self.period_input.currentText()
        subject = self.subject_input.text().strip()
        teacher = self.teacher_input.text().strip()

        if cls == "Select" or day == "Select" or period == "Select" or not subject or not teacher:
            QMessageBox.warning(self, "Error", "Please fill all fields.")
            return

        entry = {
            "class": cls,
            "day": day,
            "period": period,
            "subject": subject,
            "teacher": teacher
        }

        self.timetable_data.append(entry)
        self.save_timetable_data()
        self.load_table()

        self.class_input.setCurrentIndex(0)
        self.day_input.setCurrentIndex(0)
        self.period_input.setCurrentIndex(0)
        self.subject_input.clear()
        self.teacher_input.clear()

        QMessageBox.information(self, "Added", "Timetable entry added successfully.")

    def load_table(self):
        self.table.setRowCount(len(self.timetable_data))
        for row, t in enumerate(self.timetable_data):
            self.table.setItem(row, 0, QTableWidgetItem(t["class"]))
            self.table.setItem(row, 1, QTableWidgetItem(t["day"]))
            self.table.setItem(row, 2, QTableWidgetItem(t["period"]))
            self.table.setItem(row, 3, QTableWidgetItem(t["subject"]))
            self.table.setItem(row, 4, QTableWidgetItem(t["teacher"]))

    def search_timetable(self, text):
        text = text.lower()
        filtered = [
            t for t in self.timetable_data
            if text in t["class"].lower() or text in t["teacher"].lower()
        ]
        self.table.setRowCount(len(filtered))
        for row, t in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(t["class"]))
            self.table.setItem(row, 1, QTableWidgetItem(t["day"]))
            self.table.setItem(row, 2, QTableWidgetItem(t["period"]))
            self.table.setItem(row, 3, QTableWidgetItem(t["subject"]))
            self.table.setItem(row, 4, QTableWidgetItem(t["teacher"]))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "timetable.csv", "CSV Files (*.csv)")
        if path:
            try:
                with open(path, "w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Class", "Day", "Period", "Subject", "Teacher"])
                    for t in self.timetable_data:
                        writer.writerow([t["class"], t["day"], t["period"], t["subject"], t["teacher"]])
                QMessageBox.information(self, "Exported", f"CSV saved to {path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Export failed:\n{str(e)}")

    def back_to_dashboard(self):
        self.close()
        if self.app_ref and hasattr(self.app_ref, "goto_dashboard"):
            self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)

import pickle
from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QLineEdit, QTextEdit, QPushButton,
    QMessageBox, QScrollArea, QFileDialog, QHBoxLayout
)
from PyQt5.QtCore import Qt

NOTES_FILE = "notes_data.dat"

class NotesPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📚 Notes / Syllabus Manager")
        self.setStyleSheet("background-color: #fefefe;")
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("📘 Add & Manage Notes or Syllabus")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #2d3436;")
        layout.addWidget(title)

        # Input Section
        input_layout = QVBoxLayout()
        self.topic_input = QLineEdit()
        self.topic_input.setPlaceholderText("Enter topic name...")
        self.topic_input.setStyleSheet("""
            padding: 8px;
            border-radius: 6px;
            border: 1px solid #ccc;
            font-size: 14px;
        """)

        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Enter notes or syllabus content...")
        self.desc_input.setStyleSheet("""
            padding: 8px;
            border-radius: 6px;
            border: 1px solid #ccc;
            font-size: 14px;
        """)

        self.file_path = ""
        self.file_button = QPushButton("📁 Attach File")
        self.file_button.clicked.connect(self.browse_file)
        self.file_button.setStyleSheet("""
            background-color: #fdcb6e;
            font-weight: bold;
            padding: 5px;
            border-radius: 5px;
        """)

        add_btn = QPushButton("➕ Add Note")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #00cec9;
                color: white;
                font-size: 14px;
                padding: 8px;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0984e3;
            }
        """)
        add_btn.clicked.connect(self.add_note)

        input_layout.addWidget(self.topic_input)
        input_layout.addWidget(self.desc_input)
        input_layout.addWidget(self.file_button)
        input_layout.addWidget(add_btn)
        layout.addLayout(input_layout)

        # Scroll Area
        self.notes_layout = QVBoxLayout()
        self.notes_layout.setSpacing(10)
        scroll_widget = QWidget()
        scroll_widget.setLayout(self.notes_layout)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #fefefe;
                border: 1px solid #dcdde1;
                border-radius: 8px;
            }
        """)

        layout.addWidget(scroll_area)

        # Load existing notes
        self.notes_data = []
        self.load_notes()

    def browse_file(self):
        file_dialog = QFileDialog()
        path, _ = file_dialog.getOpenFileName(self, "Select File")
        if path:
            self.file_path = path
            QMessageBox.information(self, "File Attached", f"Attached: {os.path.basename(path)}")

    def add_note(self):
        topic = self.topic_input.text().strip()
        desc = self.desc_input.toPlainText().strip()
        file = self.file_path

        if topic and desc:
            note = {"topic": topic, "desc": desc, "file": file}
            self.notes_data.insert(0, note)
            self.save_notes()
            self.display_note(note)
            self.topic_input.clear()
            self.desc_input.clear()
            self.file_path = ""
        else:
            QMessageBox.warning(self, "Empty Input", "Please fill both topic and description.")

    def display_note(self, note):
        container = QWidget()
        layout = QVBoxLayout(container)

        topic_label = QLabel(f"📖 {note['topic']}")
        topic_label.setStyleSheet("font-weight: bold; font-size: 16px; color: #2d3436;")

        desc_label = QLabel(note['desc'])
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("font-size: 14px; background-color: #f1f2f6; padding: 8px; border-radius: 6px;")

        buttons_layout = QHBoxLayout()

        if note['file']:
            open_file_btn = QPushButton("📂 Open File")
            open_file_btn.clicked.connect(lambda _, f=note['file']: self.open_file(f))
            open_file_btn.setStyleSheet("background-color: #81ecec; border-radius: 6px; font-weight: bold;")
            buttons_layout.addWidget(open_file_btn)

        delete_btn = QPushButton("❌ Delete")
        delete_btn.setFixedWidth(100)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff6b6b;
                color: white;
                font-weight: bold;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #d63031;
            }
        """)
        delete_btn.clicked.connect(lambda _, w=container, n=note: self.remove_note(w, n))

        buttons_layout.addWidget(delete_btn)
        layout.addWidget(topic_label)
        layout.addWidget(desc_label)
        layout.addLayout(buttons_layout)
        layout.setSpacing(5)
        container.setStyleSheet("background-color: #ffffff; padding: 10px; border-radius: 8px;")

        self.notes_layout.insertWidget(0, container)

    def open_file(self, filepath):
        if os.path.exists(filepath):
            os.startfile(filepath)
        else:
            QMessageBox.warning(self, "File Not Found", "The attached file is missing.")

    def remove_note(self, widget, note):
        if note in self.notes_data:
            self.notes_data.remove(note)
            self.save_notes()
        self.notes_layout.removeWidget(widget)
        widget.setParent(None)

    def save_notes(self):
        try:
            with open(NOTES_FILE, "wb") as f:
                pickle.dump(self.notes_data, f)
        except Exception as e:
            QMessageBox.warning(self, "Save Error", f"Failed to save notes.\n{str(e)}")

    def load_notes(self):
        if os.path.exists(NOTES_FILE):
            try:
                with open(NOTES_FILE, "rb") as f:
                    self.notes_data = pickle.load(f)
                for note in self.notes_data:
                    self.display_note(note)
            except Exception as e:
                QMessageBox.warning(self, "Load Error", f"Failed to load notes.\n{str(e)}")

class ExamPage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("📝 Exam Management")

        self.data_file = "exams.dat"
        self.exam_data = self.load_exam_data()

        self.setStyleSheet("""
            QWidget { background-color: #f0fff0; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QComboBox {
                border: 1.5px solid #32cd32; border-radius: 8px;
                padding: 6px; background-color: white; color: #003300;
            }
            QPushButton {
                background-color: #32cd32; color: white; padding: 8px;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #228b22; }
        """)

        main_layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)

        # --- Form ---
        form_layout = QFormLayout()
        self.name_input = QLineEdit()
        self.class_input = QComboBox()
        self.class_input.addItems(["Select"] + [str(i) for i in range(1, 11)])
        self.subject_input = QLineEdit()
        self.marks_input = QLineEdit()
        self.grade_input = QLineEdit()

        form_layout.addRow("Student Name:", self.name_input)
        form_layout.addRow("Class:", self.class_input)
        form_layout.addRow("Subject:", self.subject_input)
        form_layout.addRow("Marks:", self.marks_input)
        form_layout.addRow("Grade:", self.grade_input)

        content_layout.addLayout(form_layout)

        self.add_btn = QPushButton("➕ Add Exam Record")
        self.add_btn.clicked.connect(self.add_exam)
        content_layout.addWidget(self.add_btn)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Name or Subject")
        self.search_input.textChanged.connect(self.search_exam)
        content_layout.addWidget(self.search_input)

        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Class", "Subject", "Marks", "Grade"])
        self.table.horizontalHeader().setStretchLastSection(True)
        content_layout.addWidget(QLabel("📄 Exam Records"))
        content_layout.addWidget(self.table)

        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        content_layout.addWidget(self.export_btn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        content_layout.addWidget(self.back_btn)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        self.load_table()

    def load_exam_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except:
                return []
        return []

    def save_exam_data(self):
        with open(self.data_file, "wb") as f:
            pickle.dump(self.exam_data, f)

    def add_exam(self):
        name = self.name_input.text().strip()
        cls = self.class_input.currentText()
        subject = self.subject_input.text().strip()
        marks = self.marks_input.text().strip()
        grade = self.grade_input.text().strip()

        if cls == "Select" or not all([name, subject, marks, grade]):
            QMessageBox.warning(self, "Incomplete", "Please fill all fields.")
            return

        entry = {
            "name": name,
            "class": cls,
            "subject": subject,
            "marks": marks,
            "grade": grade
        }

        self.exam_data.append(entry)
        self.save_exam_data()
        self.load_table()

        self.name_input.clear()
        self.class_input.setCurrentIndex(0)
        self.subject_input.clear()
        self.marks_input.clear()
        self.grade_input.clear()

        QMessageBox.information(self, "Success", "Exam record added.")

    def load_table(self):
        self.table.setRowCount(len(self.exam_data))
        for row, e in enumerate(self.exam_data):
            self.table.setItem(row, 0, QTableWidgetItem(e["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(e["class"]))
            self.table.setItem(row, 2, QTableWidgetItem(e["subject"]))
            self.table.setItem(row, 3, QTableWidgetItem(e["marks"]))
            self.table.setItem(row, 4, QTableWidgetItem(e["grade"]))

    def search_exam(self, text):
        filtered = [
            e for e in self.exam_data
            if text.lower() in e["name"].lower() or text.lower() in e["subject"].lower()
        ]
        self.table.setRowCount(len(filtered))
        for row, e in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(e["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(e["class"]))
            self.table.setItem(row, 2, QTableWidgetItem(e["subject"]))
            self.table.setItem(row, 3, QTableWidgetItem(e["marks"]))
            self.table.setItem(row, 4, QTableWidgetItem(e["grade"]))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "exam_records.csv", "CSV Files (*.csv)")
        if path:
            with open(path, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Name", "Class", "Subject", "Marks", "Grade"])
                for e in self.exam_data:
                    writer.writerow([e["name"], e["class"], e["subject"], e["marks"], e["grade"]])
            QMessageBox.information(self, "Saved", f"CSV exported to {path}")

    def back_to_dashboard(self):
        self.close()
        if self.app_ref:
            self.app_ref.show()
            
class HolidayPage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("🌤️ Holiday Management")

        self.data_file = "holidays.dat"
        self.holiday_data = self.load_data()

        self.setStyleSheet("""
            QWidget { background-color: #e0f7fa; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QTextEdit, QDateEdit {
                border: 1.5px solid #00bcd4; border-radius: 8px;
                padding: 6px; background-color: white; color: #004d40;
            }
            QPushButton {
                background-color: #00bcd4; color: white; padding: 8px;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #0097a7; }
        """)

        main_layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)

        # --- Form ---
        form_layout = QFormLayout()
        self.title_input = QLineEdit()
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.desc_input = QTextEdit()

        form_layout.addRow("Holiday Title:", self.title_input)
        form_layout.addRow("Date:", self.date_input)
        form_layout.addRow("Description:", self.desc_input)

        content_layout.addLayout(form_layout)

        self.add_btn = QPushButton("➕ Add Holiday")
        self.add_btn.clicked.connect(self.add_holiday)
        content_layout.addWidget(self.add_btn)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Title or Date")
        self.search_input.textChanged.connect(self.search_holidays)
        content_layout.addWidget(self.search_input)

        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Title", "Date", "Description"])
        self.table.horizontalHeader().setStretchLastSection(True)
        content_layout.addWidget(QLabel("📅 Holiday List"))
        content_layout.addWidget(self.table)

        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        content_layout.addWidget(self.export_btn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        content_layout.addWidget(self.back_btn)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        self.load_table()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except:
                return []
        return []

    def save_data(self):
        with open(self.data_file, "wb") as f:
            pickle.dump(self.holiday_data, f)

    def add_holiday(self):
        title = self.title_input.text().strip()
        date = self.date_input.date().toString("yyyy-MM-dd")
        desc = self.desc_input.toPlainText().strip()

        if not title or not desc:
            QMessageBox.warning(self, "Incomplete", "Please fill all fields.")
            return

        self.holiday_data.append({"title": title, "date": date, "desc": desc})
        self.save_data()
        self.load_table()

        self.title_input.clear()
        self.desc_input.clear()
        self.date_input.setDate(QDate.currentDate())

    def load_table(self, data=None):
        data = data if data is not None else self.holiday_data
        self.table.setRowCount(0)

        for row_num, entry in enumerate(data):
            self.table.insertRow(row_num)
            self.table.setItem(row_num, 0, QTableWidgetItem(entry["title"]))
            self.table.setItem(row_num, 1, QTableWidgetItem(entry["date"]))
            self.table.setItem(row_num, 2, QTableWidgetItem(entry["desc"]))

    def search_holidays(self, query):
        query = query.lower()
        filtered = [entry for entry in self.holiday_data if
                    query in entry["title"].lower() or query in entry["date"]]
        self.load_table(filtered)

    def export_csv(self):
        try:
            with open("holidays_export.csv", "w", encoding="utf-8") as f:
                f.write("Title,Date,Description\n")
                for entry in self.holiday_data:
                    line = f"{entry['title']},{entry['date']},{entry['desc']}\n"
                    f.write(line)
            QMessageBox.information(self, "Exported", "Holiday data exported to holidays_export.csv")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def back_to_dashboard(self):
        if self.app_ref:
            self.app_ref.goto_dashboard()
        self.close()
        
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QFileDialog, QLabel
)
        
class MarksPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📊 Marks Entry and Report Card")
        self.setStyleSheet("font-size: 14px;")
        self.editing_index = None  # To track row being edited

        layout = QVBoxLayout()

        # Search Bar
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Student ID or Name")
        self.search_input.textChanged.connect(self.load_data)
        search_layout.addWidget(self.search_input)

        export_btn = QPushButton("📤 Export to CSV")
        export_btn.clicked.connect(self.export_to_csv)
        search_layout.addWidget(export_btn)
        layout.addLayout(search_layout)

        # Input Form
        form_layout = QHBoxLayout()
        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("Student ID")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Student Name")

        self.subject_input = QComboBox()
        self.subject_input.addItems(["Math", "Science", "English", "History", "Computer"])

        self.marks_input = QLineEdit()
        self.marks_input.setPlaceholderText("Marks")

        add_btn = QPushButton("➕ Add Marks")
        add_btn.setStyleSheet("background-color: #00b894; color: white; font-weight: bold;")
        add_btn.clicked.connect(self.add_marks)

        form_layout.addWidget(self.id_input)
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(self.subject_input)
        form_layout.addWidget(self.marks_input)
        form_layout.addWidget(add_btn)
        layout.addLayout(form_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Student ID", "Name", "Subject", "Marks", "Grade", "Edit", "Delete"])
        layout.addWidget(self.table)

        # Buttons
        btn_layout = QHBoxLayout()

        report_btn = QPushButton("📄 Generate Report Card")
        report_btn.setStyleSheet("background-color: #0984e3; color: white; font-weight: bold;")
        report_btn.clicked.connect(self.generate_report_card)
        btn_layout.addWidget(report_btn)

        download_btn = QPushButton("📥 Download Report Card")
        download_btn.setStyleSheet("background-color: #6c5ce7; color: white; font-weight: bold;")
        download_btn.clicked.connect(self.download_report_card)
        btn_layout.addWidget(download_btn)

        self.avg_label = QLabel("Subject-wise Average: (select subject above)")
        btn_layout.addWidget(self.avg_label)

        layout.addLayout(btn_layout)
        self.setLayout(layout)
        self.load_data()

    def add_marks(self):
        sid = self.id_input.text().strip()
        name = self.name_input.text().strip()
        subject = self.subject_input.currentText()

        try:
            marks = int(self.marks_input.text().strip())
            if marks < 0 or marks > 100:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Marks must be a number between 0 and 100.")
            return

        if not sid or not name:
            QMessageBox.warning(self, "Missing Fields", "Please fill all fields.")
            return

        grade = self.get_grade(marks)
        record = {"id": sid, "name": name, "subject": subject, "marks": marks, "grade": grade}
        data = self.load_marks_data()

        if self.editing_index is not None:
            data[self.editing_index] = record
            self.editing_index = None
        else:
            data.append(record)

        self.save_marks_data(data)

        self.id_input.clear()
        self.name_input.clear()
        self.marks_input.clear()
        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        data = self.load_marks_data()
        query = self.search_input.text().strip().lower()

        subject_totals = {}
        subject_counts = {}

        for index, row in enumerate(data):
            sid = row.get("id", "")
            name = row.get("name", "")
            subject = row.get("subject", "")
            marks = row.get("marks", "")
            grade = row.get("grade", "")

            if query and query not in sid.lower() and query not in name.lower():
                continue

            row_num = self.table.rowCount()
            self.table.insertRow(row_num)
            self.table.setItem(row_num, 0, QTableWidgetItem(sid))
            self.table.setItem(row_num, 1, QTableWidgetItem(name))
            self.table.setItem(row_num, 2, QTableWidgetItem(subject))
            self.table.setItem(row_num, 3, QTableWidgetItem(str(marks)))
            self.table.setItem(row_num, 4, QTableWidgetItem(grade))

            # Edit button
            edit_btn = QPushButton("✏️ Edit")
            edit_btn.clicked.connect(lambda _, idx=index: self.edit_row(idx))
            self.table.setCellWidget(row_num, 5, edit_btn)

            # Delete button
            del_btn = QPushButton("🗑️ Delete")
            del_btn.clicked.connect(lambda _, idx=index: self.delete_row(idx))
            self.table.setCellWidget(row_num, 6, del_btn)

            if subject:
                subject_totals[subject] = subject_totals.get(subject, 0) + (marks if isinstance(marks, int) else 0)
                subject_counts[subject] = subject_counts.get(subject, 0) + 1

        subject = self.subject_input.currentText()
        if subject in subject_totals:
            avg = subject_totals[subject] / subject_counts[subject]
            self.avg_label.setText(f"📊 Avg for {subject}: {avg:.2f}")
        else:
            self.avg_label.setText("📊 No data for selected subject.")

    def edit_row(self, index):
        data = self.load_marks_data()
        row = data[index]
        self.id_input.setText(row.get("id", ""))
        self.name_input.setText(row.get("name", ""))
        self.subject_input.setCurrentText(row.get("subject", "Math"))
        self.marks_input.setText(str(row.get("marks", "")))
        self.editing_index = index

    def delete_row(self, index):
        data = self.load_marks_data()
        if 0 <= index < len(data):
            del data[index]
            self.save_marks_data(data)
            self.load_data()

    def generate_report_card(self):
        student_id = self.id_input.text().strip()
        if not student_id:
            QMessageBox.warning(self, "Missing ID", "Enter student ID to generate report.")
            return

        msg = self.create_report_msg(student_id)
        if not msg:
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "Save Report Card", f"Report_{student_id}.txt", "Text Files (*.txt)")
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(msg)
            QMessageBox.information(self, "Saved", f"Report card saved to:\n{file_path}")
        else:
            QMessageBox.information(self, "Report Card", msg)

    def download_report_card(self):
        student_id = self.id_input.text().strip()
        if not student_id:
            QMessageBox.warning(self, "Missing ID", "Enter student ID to download report.")
            return

        msg = self.create_report_msg(student_id)
        if not msg:
            return

        os.makedirs("downloads", exist_ok=True)
        file_path = os.path.join("downloads", f"Report_{student_id}.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(msg)
        QMessageBox.information(self, "Downloaded", f"Report card downloaded to:\n{file_path}")

    def create_report_msg(self, student_id):
        data = self.load_marks_data()
        student_records = [d for d in data if d.get("id") == student_id]

        if not student_records:
            QMessageBox.information(self, "No Data", "No marks found for this student.")
            return None

        total = sum([rec.get("marks", 0) for rec in student_records])
        avg = total / len(student_records)
        msg = f"📄 Report Card for Student ID: {student_id}\n\n"
        for rec in student_records:
            msg += f"{rec.get('subject')}: {rec.get('marks')} ({rec.get('grade')})\n"
        msg += f"\nTotal Marks: {total}\nAverage: {avg:.2f}\nOverall Grade: {self.get_grade(avg)}"
        return msg

    def export_to_csv(self):
        data = self.load_marks_data()
        file_path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "marks_export.csv", "CSV Files (*.csv)")
        if file_path:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Student ID", "Name", "Subject", "Marks", "Grade"])
                for row in data:
                    writer.writerow([
                        row.get("id", ""),
                        row.get("name", ""),
                        row.get("subject", ""),
                        row.get("marks", ""),
                        row.get("grade", "")
                    ])
            QMessageBox.information(self, "Exported", f"Data exported to {file_path}")

    def get_grade(self, marks):
        if marks >= 90:
            return "A+"
        elif marks >= 75:
            return "A"
        elif marks >= 60:
            return "B"
        elif marks >= 45:
            return "C"
        else:
            return "D"

    def load_marks_data(self):
        if not os.path.exists(MARKS_FILE):
            return []
        with open(MARKS_FILE, "rb") as f:
            try:
                return pickle.load(f)
            except Exception:
                return []

    def save_marks_data(self, data):
        with open(MARKS_FILE, "wb") as f:
            pickle.dump(data, f)
        
class BusServiceForm(QWidget):
    def __init__(self, dashboard):
        super().__init__()
        self.dashboard = dashboard
        self.data_file = "bus_services.dat"
        self.setStyleSheet("""
            QWidget { background-color: #fff9f9; font-family: 'Segoe UI'; font-size: 14px; }
            QLineEdit, QTextEdit {
                border: 1px solid #d88; border-radius: 6px; padding: 6px;
            }
            QPushButton {
                background-color: #cc66cc; color: white; padding: 8px 16px;
                border: none; border-radius: 6px; font-weight: bold;
            }
            QPushButton:hover { background-color: #b300b3; }
        """)

        layout = QVBoxLayout()

        title = QLabel("🚌 Add Bus Service")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)

        form = QFormLayout()
        self.bus_no = QLineEdit()
        self.route = QLineEdit()
        self.seats = QLineEdit()
        self.driver = QLineEdit()

        form.addRow("Bus Number:", self.bus_no)
        form.addRow("Route:", self.route)
        form.addRow("Total Seats:", self.seats)
        form.addRow("Driver Name:", self.driver)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()

        save_btn = QPushButton("💾 Save")
        save_btn.clicked.connect(self.save_bus)

        back_btn = QPushButton("🔙 Back")
        back_btn.clicked.connect(self.back_to_dashboard)

        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(back_btn)
        layout.addLayout(btn_layout)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        layout.addWidget(self.output)

        self.setLayout(layout)
        self.show_buses()

    def save_bus(self):
        bus = {
            "bus_no": self.bus_no.text().strip(),
            "route": self.route.text().strip(),
            "seats": self.seats.text().strip(),
            "driver": self.driver.text().strip()
        }

        if not all(bus.values()):
            QMessageBox.warning(self, "Input Error", "Please fill all fields.")
            return

        try:
            bus["seats"] = int(bus["seats"])
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Seats must be a number.")
            return

        data = self.load_data()
        data.append(bus)
        with open(self.data_file, "wb") as f:
            pickle.dump(data, f)

        QMessageBox.information(self, "Success", "Bus details saved.")
        self.clear_inputs()
        self.show_buses()

    def show_buses(self):
        self.output.clear()
        data = self.load_data()
        if not data:
            self.output.setText("No buses found.")
        else:
            for i, bus in enumerate(data, start=1):
                line = f"{i}. 🚌 {bus['bus_no']} | Route: {bus['route']} | Seats: {bus['seats']} | Driver: {bus['driver']}"
                self.output.append(line)

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except:
                return []
        return []

    def clear_inputs(self):
        self.bus_no.clear()
        self.route.clear()
        self.seats.clear()
        self.driver.clear()

    def back_to_dashboard(self):
        self.close()  # Close this form
        self.dashboard.show()  # Show dashboard window again if hidden

class LibraryPage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("📚 Library Management")
        self.data_file = "library.dat"
        self.library_data = self.load_library_data()

        self.setStyleSheet("""
            QWidget { background-color: #fff0f5; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QComboBox {
                border: 1.5px solid #db7093; border-radius: 8px;
                padding: 6px; background-color: white; color: #4b004b;
            }
            QPushButton {
                background-color: #db7093; color: white; padding: 8px;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #c71585; }
        """)

        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        form_layout = QVBoxLayout(content)

        self.book_title_input = QLineEdit()
        self.author_input = QLineEdit()
        self.category_input = QComboBox()
        self.category_input.addItems(["Select", "Science", "Math", "Fiction", "Biography", "Others"])
        self.status_input = QComboBox()
        self.status_input.addItems(["Available", "Issued"])

        form = QFormLayout()
        form.addRow("Book Title:", self.book_title_input)
        form.addRow("Author:", self.author_input)
        form.addRow("Category:", self.category_input)
        form.addRow("Status:", self.status_input)
        form_layout.addLayout(form)

        self.add_btn = QPushButton("➕ Add Book")
        self.add_btn.clicked.connect(self.add_book)
        form_layout.addWidget(self.add_btn)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Title or Author")
        self.search_input.textChanged.connect(self.search_books)
        form_layout.addWidget(self.search_input)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Title", "Author", "Category", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        form_layout.addWidget(QLabel("📚 Book Records"))
        form_layout.addWidget(self.table)

        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        form_layout.addWidget(self.export_btn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        form_layout.addWidget(self.back_btn)

        scroll.setWidget(content)
        layout.addWidget(scroll)
        self.load_table()

    def load_library_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except:
                return []
        return []

    def save_library_data(self):
        with open(self.data_file, "wb") as f:
            pickle.dump(self.library_data, f)

    def add_book(self):
        title = self.book_title_input.text().strip()
        author = self.author_input.text().strip()
        category = self.category_input.currentText()
        status = self.status_input.currentText()

        if not title or not author or category == "Select":
            QMessageBox.warning(self, "Error", "Please fill all fields.")
            return

        entry = {"title": title, "author": author, "category": category, "status": status}
        self.library_data.append(entry)
        self.save_library_data()
        self.load_table()

        self.book_title_input.clear()
        self.author_input.clear()
        self.category_input.setCurrentIndex(0)
        self.status_input.setCurrentIndex(0)

        QMessageBox.information(self, "Success", "Book added to library.")

    def load_table(self):
        self.table.setRowCount(len(self.library_data))
        for row, book in enumerate(self.library_data):
            self.table.setItem(row, 0, QTableWidgetItem(book["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(book["author"]))
            self.table.setItem(row, 2, QTableWidgetItem(book["category"]))
            self.table.setItem(row, 3, QTableWidgetItem(book["status"]))

    def search_books(self, text):
        filtered = [
            b for b in self.library_data
            if text.lower() in b["title"].lower() or text.lower() in b["author"].lower()
        ]
        self.table.setRowCount(len(filtered))
        for row, book in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(book["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(book["author"]))
            self.table.setItem(row, 2, QTableWidgetItem(book["category"]))
            self.table.setItem(row, 3, QTableWidgetItem(book["status"]))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "library.csv", "CSV Files (*.csv)")
        if path:
            with open(path, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Title", "Author", "Category", "Status"])
                for book in self.library_data:
                    writer.writerow([book["title"], book["author"], book["category"], book["status"]])
            QMessageBox.information(self, "Saved", f"Library data exported to {path}")

    def back_to_dashboard(self):
        self.close()
        if self.app_ref:
            self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)

class TransportServiceForm(QWidget):
    def __init__(self, dashboard):
        super().__init__()
        self.dashboard = dashboard
        self.data_file = "transport_services.dat"
        self.setStyleSheet("""
            QWidget { background-color: #f4fff9; font-family: 'Segoe UI'; font-size: 14px; }
            QLineEdit, QTextEdit {
                border: 1px solid #6fb98f; border-radius: 6px; padding: 6px;
            }
            QPushButton {
                background-color: #2e8b57; color: white; padding: 8px 16px;
                border: none; border-radius: 6px; font-weight: bold;
            }
            QPushButton:hover { background-color: #276749; }
        """)

        layout = QVBoxLayout()

        title = QLabel("🚐 Add Transport Service")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2e8b57;")
        layout.addWidget(title)

        form = QFormLayout()
        self.vehicle_no = QLineEdit()
        self.route = QLineEdit()
        self.capacity = QLineEdit()
        self.driver_name = QLineEdit()
        self.contact = QLineEdit()

        form.addRow("Vehicle Number:", self.vehicle_no)
        form.addRow("Route:", self.route)
        form.addRow("Capacity:", self.capacity)
        form.addRow("Driver Name:", self.driver_name)
        form.addRow("Driver Contact:", self.contact)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("💾 Save")
        save_btn.clicked.connect(self.save_transport)

        back_btn = QPushButton("🔙 Back")
        back_btn.clicked.connect(self.back_to_dashboard)

        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(back_btn)
        layout.addLayout(btn_layout)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        layout.addWidget(self.output)

        self.setLayout(layout)
        self.show_transports()

    def save_transport(self):
        entry = {
            "vehicle_no": self.vehicle_no.text().strip(),
            "route": self.route.text().strip(),
            "capacity": self.capacity.text().strip(),
            "driver_name": self.driver_name.text().strip(),
            "contact": self.contact.text().strip()
        }

        if not all(entry.values()):
            QMessageBox.warning(self, "Missing Info", "Please fill in all fields.")
            return

        try:
            entry["capacity"] = int(entry["capacity"])
        except:
            QMessageBox.warning(self, "Invalid Input", "Capacity must be a number.")
            return

        data = self.load_data()
        data.append(entry)
        with open(self.data_file, "wb") as f:
            pickle.dump(data, f)

        QMessageBox.information(self, "Success", "Transport service saved successfully.")
        self.clear_inputs()
        self.show_transports()

    def show_transports(self):
        self.output.clear()
        data = self.load_data()
        if not data:
            self.output.setText("No transport entries found.")
        else:
            for i, item in enumerate(data, 1):
                line = (
                    f"{i}. 🚐 Vehicle: {item['vehicle_no']} | Route: {item['route']} "
                    f"| Capacity: {item['capacity']} | Driver: {item['driver_name']} | 📞 {item['contact']}"
                )
                self.output.append(line)

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except:
                return []
        return []

    def clear_inputs(self):
        self.vehicle_no.clear()
        self.route.clear()
        self.capacity.clear()
        self.driver_name.clear()
        self.contact.clear()

    def back_to_dashboard(self):
        self.dashboard.load_page(QWidget())

class LeaveApplicationPanel(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref

        self.setWindowTitle("📝 Leave Application")
        self.setStyleSheet("""
            QWidget { background-color: #f4faff; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QTextEdit, QComboBox, QDateEdit {
                border: 1px solid #cce7ff; border-radius: 5px; padding: 6px;
            }
            QPushButton {
                background-color: #007acc; color: white; padding: 8px 15px;
                border-radius: 5px;
            }
            QPushButton:hover { background-color: #005f99; }
            QTableWidget { border: 1px solid #aaa; }
        """)

        self.data_file = "leave_applications.dat"
        self.leaves = []

        self.layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_input = QLineEdit()
        self.type_input = QComboBox()
        self.type_input.addItems(["Sick Leave", "Casual Leave", "Emergency Leave", "Other"])
        self.from_date = QDateEdit(QDate.currentDate())
        self.from_date.setCalendarPopup(True)
        self.to_date = QDateEdit(QDate.currentDate())
        self.to_date.setCalendarPopup(True)
        self.reason_input = QTextEdit()
        self.reason_input.setPlaceholderText("Enter reason for leave...")

        form.addRow("Name:", self.name_input)
        form.addRow("Leave Type:", self.type_input)
        form.addRow("From Date:", self.from_date)
        form.addRow("To Date:", self.to_date)
        form.addRow("Reason:", self.reason_input)
        self.layout.addLayout(form)

        self.submit_btn = QPushButton("Apply for Leave")
        self.submit_btn.clicked.connect(self.submit_leave)
        self.layout.addWidget(self.submit_btn)

        self.layout.addWidget(QLabel("📃 Submitted Leave Applications"))

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Name", "Type", "From", "To", "Reason", "Status"])
        self.layout.addWidget(self.table)

        self.refresh_btn = QPushButton("🔄 Refresh Table")
        self.refresh_btn.clicked.connect(self.load_leaves)
        self.layout.addWidget(self.refresh_btn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.go_back)
        self.layout.addWidget(self.back_btn)

        self.load_leaves()

    def submit_leave(self):
        name = self.name_input.text().strip()
        leave_type = self.type_input.currentText()
        from_date_q = self.from_date.date()
        to_date_q = self.to_date.date()
        from_date = from_date_q.toString("yyyy-MM-dd")
        to_date = to_date_q.toString("yyyy-MM-dd")
        reason = self.reason_input.toPlainText().strip()
        status = "Pending"

        if not name or not reason:
            QMessageBox.warning(self, "Missing Fields", "Name and Reason are required.")
            return

        if from_date_q > to_date_q:
            QMessageBox.warning(self, "Date Error", "From date cannot be after To date.")
            return

        self.leaves.append((name, leave_type, from_date, to_date, reason, status))
        self.save_leaves()
        self.update_table()
        QMessageBox.information(self, "Success", "Leave application submitted!")

        self.name_input.clear()
        self.reason_input.clear()
        self.from_date.setDate(QDate.currentDate())
        self.to_date.setDate(QDate.currentDate())
        self.type_input.setCurrentIndex(0)

    def update_table(self):
        self.table.setRowCount(len(self.leaves))
        for row, (name, leave_type, from_date, to_date, reason, status) in enumerate(self.leaves):
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(leave_type))
            self.table.setItem(row, 2, QTableWidgetItem(from_date))
            self.table.setItem(row, 3, QTableWidgetItem(to_date))
            self.table.setItem(row, 4, QTableWidgetItem(reason))
            self.table.setItem(row, 5, QTableWidgetItem(status))
        self.table.resizeColumnsToContents()

    def save_leaves(self):
        try:
            with open(self.data_file, "wb") as f:
                pickle.dump(self.leaves, f)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not save data: {e}")

    def load_leaves(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    loaded = pickle.load(f)
                    self.leaves = [item if len(item) == 6 else (*item, "Pending") for item in loaded]
                    self.update_table()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not load data: {e}")

    def go_back(self):
        if self.app_ref and hasattr(self.app_ref, "goto_dashboard"):
            self.close()
            self.app_ref.goto_dashboard(
                getattr(self.app_ref, "logged_in_user", "user@example.com"),
                getattr(self.app_ref, "user_role", "student")
            )
            
class LeaveApprovalPanel(QWidget):
    def __init__(self, parent=None, data_file="leave_applications.dat"):
        super().__init__(parent)
        self.setWindowTitle("🔍 Admin Leave Approval Panel")
        self.data_file = data_file
        self.leaves = []

        self.setStyleSheet("""
            QWidget { background-color: #fff6f0; font-family: 'Segoe UI'; font-size: 13px; }
            QPushButton {
                padding: 5px 10px; border-radius: 5px;
            }
            QPushButton#Approve { background-color: #28a745; color: white; }
            QPushButton#Reject { background-color: #dc3545; color: white; }
            QTableWidget { border: 1px solid #aaa; }
        """)

        layout = QVBoxLayout(self)

        # Title label
        title = QLabel("🛠️ Review and Approve Leave Applications")
        title.setFont(QFont("Segoe UI", 16))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Table setup
        self.table = QTableWidget()
        layout.addWidget(self.table)

        # Load leave data into table
        self.load_leaves()

    def load_leaves(self):
        """Load leave records from file and populate the table."""
        if os.path.exists(self.data_file):
            with open(self.data_file, "rb") as f:
                loaded = pickle.load(f)
                self.leaves = [item if len(item) == 6 else (*item, "Pending") for item in loaded]
        else:
            self.leaves = []

        self.table.setRowCount(len(self.leaves))
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Name", "Type", "From", "To", "Reason", "Status", "Approve", "Reject"
        ])

        for row, (name, leave_type, from_date, to_date, reason, status) in enumerate(self.leaves):
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(leave_type))
            self.table.setItem(row, 2, QTableWidgetItem(from_date))
            self.table.setItem(row, 3, QTableWidgetItem(to_date))
            self.table.setItem(row, 4, QTableWidgetItem(reason))
            self.table.setItem(row, 5, QTableWidgetItem(status))

            # Approve button
            btn_approve = QPushButton("Approve")
            btn_approve.setObjectName("Approve")
            btn_approve.clicked.connect(partial(self.update_status, row, "Approved"))
            self.table.setCellWidget(row, 6, btn_approve)

            # Reject button
            btn_reject = QPushButton("Reject")
            btn_reject.setObjectName("Reject")
            btn_reject.clicked.connect(partial(self.update_status, row, "Rejected"))
            self.table.setCellWidget(row, 7, btn_reject)

        self.table.resizeColumnsToContents()

    def update_status(self, row, new_status):
        """Update the leave application status and save."""
        self.leaves[row] = (*self.leaves[row][:5], new_status)
        with open(self.data_file, "wb") as f:
            pickle.dump(self.leaves, f)

        self.load_leaves()  # Refresh table after update
        QMessageBox.information(self, "✅ Status Updated", f"Leave marked as {new_status}")
        
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QLineEdit,
    QMessageBox, QFileDialog, QComboBox, QTextEdit, QDateEdit,
    QScrollArea, QFrame
)
from PyQt5.QtCore import Qt, QDate, QTimer
from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtPrintSupport import QPrinter
import os, shutil, sqlite3

class ProfilePage(QWidget):
    def __init__(self, email, role):
        super().__init__()
        self.email = email
        self.role = role
        self.photo_path = None
        self.setWindowTitle("👤 Profile Page")
        self.setStyleSheet("font-size: 14px;")

        self.db_path = "profiles.db"
        self.setup_db()

        # Scroll Area and Inner Widget
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        layout = QVBoxLayout(scroll_content)
        layout.setContentsMargins(20, 20, 20, 20)

        # Toast message
        self.toast_label = QLabel("")
        self.toast_label.setStyleSheet("color: green; font-weight: bold;")
        layout.addWidget(self.toast_label)

        # Title
        title = QLabel("👤 My Profile")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title)

        # Fields
        self.name_input = QLineEdit()
        layout.addWidget(QLabel("Full Name:"))
        layout.addWidget(self.name_input)

        self.contact_input = QLineEdit()
        layout.addWidget(QLabel("Contact Number:"))
        layout.addWidget(self.contact_input)

        self.address_input = QTextEdit()
        layout.addWidget(QLabel("Address:"))
        layout.addWidget(self.address_input)

        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["Select", "Male", "Female", "Other"])
        layout.addWidget(QLabel("Gender:"))
        layout.addWidget(self.gender_combo)

        self.dob_input = QDateEdit()
        self.dob_input.setCalendarPopup(True)
        self.dob_input.setDate(QDate.currentDate())
        layout.addWidget(QLabel("Date of Birth:"))
        layout.addWidget(self.dob_input)

        # Photo
        self.photo_label = QLabel("No Photo Uploaded")
        self.photo_label.setAlignment(Qt.AlignCenter)
        self.photo_label.setFixedSize(150, 150)
        self.photo_label.setStyleSheet("border: 1px solid gray;")
        layout.addWidget(QLabel("Profile Photo:"))
        layout.addWidget(self.photo_label)

        upload_btn = QPushButton("📤 Upload Photo")
        upload_btn.clicked.connect(self.upload_photo)
        layout.addWidget(upload_btn)

        remove_btn = QPushButton("❌ Remove Photo")
        remove_btn.clicked.connect(self.remove_photo)
        layout.addWidget(remove_btn)

        # Role-Specific Fields
        if self.role == "student":
            self.grade_input = QLineEdit()
            layout.addWidget(QLabel("Grade/Class:"))
            layout.addWidget(self.grade_input)
        elif self.role == "teacher":
            self.subject_input = QLineEdit()
            layout.addWidget(QLabel("Subjects:"))
            layout.addWidget(self.subject_input)

        # Buttons
        save_btn = QPushButton("💾 Save Profile")
        save_btn.clicked.connect(self.save_profile)
        layout.addWidget(save_btn)

        export_btn = QPushButton("📄 Export to PDF")
        export_btn.clicked.connect(self.export_pdf)
        layout.addWidget(export_btn)

        reset_btn = QPushButton("🔄 Reset Profile")
        reset_btn.clicked.connect(self.reset_profile)
        layout.addWidget(reset_btn)

        layout.addStretch()

        scroll.setWidget(scroll_content)

        # Final layout for the ProfilePage
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll)
        self.setLayout(main_layout)

        self.load_profile()

    def show_toast(self, message):
        self.toast_label.setText(message)
        QTimer.singleShot(3000, lambda: self.toast_label.setText(""))

    def setup_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                email TEXT PRIMARY KEY,
                name TEXT,
                contact TEXT,
                address TEXT,
                gender TEXT,
                dob TEXT,
                photo TEXT,
                role TEXT,
                grade TEXT,
                subjects TEXT
            )
        """)
        conn.commit()
        conn.close()

    def save_profile(self):
        data = (
            self.email,
            self.name_input.text(),
            self.contact_input.text(),
            self.address_input.toPlainText(),
            self.gender_combo.currentText(),
            self.dob_input.date().toString("yyyy-MM-dd"),
            self.photo_path,
            self.role,
            self.grade_input.text() if self.role == "student" else "",
            self.subject_input.text() if self.role == "teacher" else ""
        )
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("REPLACE INTO profiles VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", data)
        conn.commit()
        conn.close()
        self.show_toast("✅ Profile saved successfully!")

    def load_profile(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT * FROM profiles WHERE email=?", (self.email,))
        result = c.fetchone()
        conn.close()

        if result:
            _, name, contact, address, gender, dob, photo, _, grade, subjects = result
            self.name_input.setText(name or "")
            self.contact_input.setText(contact or "")
            self.address_input.setText(address or "")
            self.gender_combo.setCurrentText(gender or "Select")
            if dob:
                self.dob_input.setDate(QDate.fromString(dob, "yyyy-MM-dd"))
            if photo and os.path.exists(photo):
                self.photo_path = photo
                pixmap = QPixmap(photo).scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.photo_label.setPixmap(pixmap)
            if self.role == "student" and hasattr(self, 'grade_input'):
                self.grade_input.setText(grade or "")
            if self.role == "teacher" and hasattr(self, 'subject_input'):
                self.subject_input.setText(subjects or "")

    def reset_profile(self):
        self.name_input.clear()
        self.contact_input.clear()
        self.address_input.clear()
        self.gender_combo.setCurrentIndex(0)
        self.dob_input.setDate(QDate.currentDate())
        self.photo_label.clear()
        self.photo_label.setText("No Photo Uploaded")
        self.photo_path = None
        if self.role == "student":
            self.grade_input.clear()
        if self.role == "teacher":
            self.subject_input.clear()
        self.show_toast("🔄 Profile reset")

    def upload_photo(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select Photo", "", "Images (*.png *.jpg *.jpeg)")
        if file:
            if not os.path.exists("photos"):
                os.makedirs("photos")
            filename = os.path.basename(file)
            saved_path = os.path.join("photos", filename)
            shutil.copy(file, saved_path)
            self.photo_path = saved_path
            pixmap = QPixmap(saved_path).scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.photo_label.setPixmap(pixmap)

    def remove_photo(self):
        self.photo_label.clear()
        self.photo_label.setText("No Photo Uploaded")
        self.photo_path = None
        self.show_toast("❌ Photo removed")

    def export_pdf(self):
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(f"{self.email.replace('@', '_')}_profile.pdf")

        painter = QPainter()
        if not painter.begin(printer):
            QMessageBox.warning(self, "Error", "Failed to create PDF.")
            return

        y = 100
        painter.setFont(self.font())
        painter.drawText(100, y, f"Profile for {self.email}")
        y += 40
        painter.drawText(100, y, f"Name: {self.name_input.text()}")
        y += 30
        painter.drawText(100, y, f"Contact: {self.contact_input.text()}")
        y += 30
        painter.drawText(100, y, f"Address: {self.address_input.toPlainText()}")
        y += 30
        painter.drawText(100, y, f"Gender: {self.gender_combo.currentText()}")
        y += 30
        painter.drawText(100, y, f"DOB: {self.dob_input.date().toString('yyyy-MM-dd')}")
        y += 30
        if self.role == "student":
            painter.drawText(100, y, f"Grade: {self.grade_input.text()}")
            y += 30
        elif self.role == "teacher":
            painter.drawText(100, y, f"Subjects: {self.subject_input.text()}")
            y += 30

        painter.end()
        self.show_toast("📄 PDF exported successfully!"
        )

from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QListWidget,
    QListWidgetItem, QCalendarWidget, QInputDialog, QMessageBox
)
from PyQt5.QtCore import Qt, QDate


class ScheduleCalendar(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📅 Schedule & Calendar View")
        self.setGeometry(200, 200, 600, 600)
        self.setStyleSheet("font-size: 14px;")

        self.events = []
        self.init_ui()
        self.populate_sample_events()

    def init_ui(self):
        layout = QVBoxLayout()

        # Title
        title = QLabel("📅 Monthly Calendar + Events")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)

        # Calendar Widget
        self.calendar = QCalendarWidget()
        self.calendar.setGridVisible(True)
        self.calendar.setStyleSheet("""
            QCalendarWidget QWidget {
                alternate-background-color: #f0f0f0;
            }
            QCalendarWidget QAbstractItemView:enabled {
                font-size: 14px;
                color: #2d3436;
                selection-background-color: #74b9ff;
                selection-color: black;
            }
            QCalendarWidget QToolButton {
                background-color: #0984e3;
                color: white;
                font-size: 16px;
                border-radius: 5px;
                padding: 5px;
            }
            QCalendarWidget QMenu {
                background-color: white;
                border: 1px solid #ccc;
            }
        """)
        layout.addWidget(self.calendar)

        # Event Section
        event_label = QLabel("📌 Upcoming Events:")
        event_label.setStyleSheet("font-weight: bold; padding-top: 10px;")
        layout.addWidget(event_label)

        self.event_list = QListWidget()
        self.event_list.setStyleSheet("background-color: #f9f9f9; border: 1px solid #ccc;")
        layout.addWidget(self.event_list)

        # Buttons
        button_layout = QHBoxLayout()

        self.add_btn = QPushButton("➕ Add Event")
        self.add_btn.setStyleSheet("background-color: #00b894; color: white; padding: 6px; border-radius: 6px;")
        self.add_btn.clicked.connect(self.add_event)

        self.delete_btn = QPushButton("❌ Delete Event")
        self.delete_btn.setStyleSheet("background-color: #d63031; color: white; padding: 6px; border-radius: 6px;")
        self.delete_btn.clicked.connect(self.delete_event)

        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.delete_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def populate_sample_events(self):
        self.events = [
            ("2025-08-10", "🏖️ Independence Day - Holiday"),
            ("2025-08-12", "🧪 Science Exam (Class 9A)"),
            ("2025-08-14", "📝 Leave Request: Teacher A"),
            ("2025-08-16", "🕒 Timetable: Class 9A - English"),
            ("2025-08-19", "📘 History Exam"),
            ("2025-08-21", "🏫 School Reopens After Holiday")
        ]
        self.refresh_event_list()

    def refresh_event_list(self):
        self.event_list.clear()
        sorted_events = sorted(self.events, key=lambda x: x[0])
        for date_str, event_desc in sorted_events:
            date = QDate.fromString(date_str, "yyyy-MM-dd")
            display_text = f"{date.toString('dd MMM yyyy')} - {event_desc}"
            self.event_list.addItem(QListWidgetItem(display_text))

    def add_event(self):
        selected_date = self.calendar.selectedDate()
        date_str = selected_date.toString("yyyy-MM-dd")
        text, ok = QInputDialog.getText(self, "➕ Add Event", f"Enter event on {selected_date.toString('dd MMM yyyy')}:")
        if ok and text.strip():
            description = text.strip().capitalize()
            self.events.append((date_str, description))
            self.refresh_event_list()
        elif ok:
            QMessageBox.warning(self, "Empty Input", "Event description cannot be empty.")

    def delete_event(self):
        selected_row = self.event_list.currentRow()
        if selected_row >= 0:
            reply = QMessageBox.question(self, "❌ Delete Event", "Are you sure you want to delete this event?",
                                         QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                del self.events[selected_row]
                self.refresh_event_list()
        else:
            QMessageBox.information(self, "No Selection", "Please select an event to delete.")

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem, QLineEdit, QPushButton, QLabel
from datetime import datetime

class ChatPage(QWidget):
    def __init__(self, user_email, user_role):
        super().__init__()
        self.user_email = user_email
        self.user_role = user_role
        self.setStyleSheet("font-size: 14px;")

        layout = QVBoxLayout()
        title = QLabel("💬 Live Chat / Doubt Box")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2d3436; margin-bottom: 10px;")
        layout.addWidget(title)

        self.chat_list = QListWidget()
        self.chat_list.setStyleSheet("""
            QListWidget {
                background-color: #f1f2f6;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        layout.addWidget(self.chat_list)

        input_layout = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Type your message...")
        self.chat_input.setStyleSheet("padding: 10px; border-radius: 8px; border: 1px solid #ccc;")

        send_btn = QPushButton("Send")
        send_btn.setStyleSheet("""
            QPushButton {
                background-color: #0984e3;
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #74b9ff;
            }
        """)
        send_btn.clicked.connect(self.send_message)

        input_layout.addWidget(self.chat_input)
        input_layout.addWidget(send_btn)

        layout.addLayout(input_layout)
        self.setLayout(layout)

    def send_message(self):
        text = self.chat_input.text().strip()
        if text:
            timestamp = datetime.now().strftime("%H:%M")
            display_text = f"{self.user_role.title()} ({self.user_email}) [{timestamp}]: {text}"
            item = QListWidgetItem(display_text)
            item.setTextAlignment(Qt.AlignLeft if self.user_role == "student" else Qt.AlignRight)
            self.chat_list.addItem(item)
            self.chat_input.clear()
import os
import pickle
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
    QListWidgetItem, QLineEdit, QPushButton, QLabel, QMessageBox
)
from PyQt5.QtCore import Qt
from datetime import datetime

class ChatPage(QWidget):
    def __init__(self, user_email, user_role):
        super().__init__()
        self.user_email = user_email
        self.user_role = user_role.lower()
        self.is_admin = self.user_role == "admin"
        self.chat_file = "chat_all.dat"  # Shared file for all users
        self.setStyleSheet("font-size: 14px;")

        layout = QVBoxLayout()

        # Title and optional Clear Chat button
        title_layout = QHBoxLayout()
        title = QLabel("💬 Live Chat / Doubt Box")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2d3436;")
        title_layout.addWidget(title)
        title_layout.addStretch()

        # Only show clear button to admin
        if self.is_admin:
            clear_btn = QPushButton("🗑️ Clear Chat")
            clear_btn.setStyleSheet("""
                QPushButton {
                    background-color: #d63031;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 6px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #e17055;
                }
            """)
            clear_btn.clicked.connect(self.clear_chat_history)
            title_layout.addWidget(clear_btn)

        layout.addLayout(title_layout)

        # Chat messages area
        self.chat_list = QListWidget()
        self.chat_list.setStyleSheet("""
            QListWidget {
                background-color: #f1f2f6;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        layout.addWidget(self.chat_list)

        # Message input + send button
        input_layout = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Type your message...")
        self.chat_input.setStyleSheet("padding: 10px; border-radius: 8px; border: 1px solid #ccc;")

        send_btn = QPushButton("Send")
        send_btn.setStyleSheet("""
            QPushButton {
                background-color: #0984e3;
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #74b9ff;
            }
        """)
        send_btn.clicked.connect(self.send_message)

        input_layout.addWidget(self.chat_input)
        input_layout.addWidget(send_btn)

        layout.addLayout(input_layout)
        self.setLayout(layout)

        # Load messages
        self.load_chat_history()

    def send_message(self):
        text = self.chat_input.text().strip()
        if not text:
            return

        timestamp = datetime.now().strftime("%H:%M")
        role_display = self.user_role.title()
        display_text = f"{role_display} ({self.user_email}) [{timestamp}]: {text}"

        item = QListWidgetItem(display_text)
        item.setTextAlignment(Qt.AlignLeft if self.user_role == "student" else Qt.AlignRight)
        self.chat_list.addItem(item)

        self.chat_input.clear()
        self.save_message(display_text)

    def save_message(self, message):
        try:
            messages = []
            if os.path.exists(self.chat_file):
                with open(self.chat_file, "rb") as f:
                    messages = pickle.load(f)

            messages.append(message)

            with open(self.chat_file, "wb") as f:
                pickle.dump(messages, f)

        except Exception as e:
            print("⚠️ Error saving chat:", e)

    def load_chat_history(self):
        if not os.path.exists(self.chat_file):
            return

        try:
            with open(self.chat_file, "rb") as f:
                messages = pickle.load(f)
                for msg in messages:
                    item = QListWidgetItem(msg)
                    if "Student" in msg:
                        item.setTextAlignment(Qt.AlignLeft)
                    else:
                        item.setTextAlignment(Qt.AlignRight)
                    self.chat_list.addItem(item)
        except Exception as e:
            print("⚠️ Error loading chat history:", e)

    def clear_chat_history(self):
        confirm = QMessageBox.question(
            self,
            "Clear Chat?",
            "Are you sure you want to delete the entire chat history?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                if os.path.exists(self.chat_file):
                    os.remove(self.chat_file)
                self.chat_list.clear()
            except Exception as e:
                print("⚠️ Error deleting chat file:", e)  

import os
import sqlite3
import webbrowser
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QHBoxLayout, QPushButton,
    QListWidget, QMessageBox, QDateEdit, QComboBox, QListWidgetItem, QFileDialog
)
from PyQt5.QtCore import QDate

class AssignmentTracker(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📚 Assignment Tracker")
        self.setStyleSheet("font-size: 14px;")
        self.db_file = "assignments.db"

        self.init_db()

        layout = QVBoxLayout()

        # Title
        title = QLabel("📚 Assignment Tracker")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        # Assignment input
        self.assignment_input = QLineEdit()
        self.assignment_input.setPlaceholderText("✏️ Enter assignment details...")
        layout.addWidget(self.assignment_input)

        # Due date picker
        self.due_date = QDateEdit()
        self.due_date.setCalendarPopup(True)
        self.due_date.setDate(QDate.currentDate())
        layout.addWidget(self.due_date)

        # Status dropdown
        self.status_box = QComboBox()
        self.status_box.addItems(["Pending", "Completed", "Submitted"])
        layout.addWidget(self.status_box)

        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("➕ Add")
        add_btn.setStyleSheet("background-color: #27ae60; color: white; padding: 5px; border-radius: 5px;")
        add_btn.clicked.connect(self.add_assignment)

        attach_btn = QPushButton("📎 Attach File")
        attach_btn.setStyleSheet("background-color: #2980b9; color: white; padding: 5px; border-radius: 5px;")
        attach_btn.clicked.connect(self.attach_file)

        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.setStyleSheet("background-color: #c0392b; color: white; padding: 5px; border-radius: 5px;")
        delete_btn.clicked.connect(self.delete_assignment)

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(attach_btn)
        btn_layout.addWidget(delete_btn)
        layout.addLayout(btn_layout)

        # Assignment list
        self.assignment_list = QListWidget()
        self.assignment_list.itemDoubleClicked.connect(self.handle_item_double_click)
        layout.addWidget(self.assignment_list)

        self.setLayout(layout)

        self.load_assignments()

    def init_db(self):
        """Create or update table so new columns are added automatically"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                details TEXT,
                due_date TEXT,
                status TEXT
            )
        """)
        # Ensure file_path column exists
        cursor.execute("PRAGMA table_info(assignments)")
        existing_columns = [col[1] for col in cursor.fetchall()]
        if "file_path" not in existing_columns:
            cursor.execute("ALTER TABLE assignments ADD COLUMN file_path TEXT")
        conn.commit()
        conn.close()

    def add_assignment(self):
        text = self.assignment_input.text().strip()
        due = self.due_date.date().toString("yyyy-MM-dd")
        status = self.status_box.currentText()

        if text:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO assignments (details, due_date, status, file_path)
                VALUES (?, ?, ?, ?)
            """, (text, due, status, None))
            conn.commit()
            conn.close()
            self.assignment_input.clear()
            self.load_assignments()
        else:
            QMessageBox.warning(self, "⚠️ Warning", "Please enter assignment details!")

    def attach_file(self):
        selected_item = self.assignment_list.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "⚠️ Warning", "Please select an assignment to attach a file.")
            return

        file_path, _ = QFileDialog.getOpenFileName(self, "Select File", "", "All Files (*.*)")
        if file_path:
            assignment_id = selected_item.data(1000)
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute("UPDATE assignments SET file_path = ? WHERE id = ?", (file_path, assignment_id))
            conn.commit()
            conn.close()
            self.load_assignments()

    def delete_assignment(self):
        selected_item = self.assignment_list.currentItem()
        if selected_item:
            assignment_id = selected_item.data(1000)
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM assignments WHERE id = ?", (assignment_id,))
            conn.commit()
            conn.close()
            self.load_assignments()
        else:
            QMessageBox.warning(self, "⚠️ Warning", "Please select an assignment to delete.")

    def handle_item_double_click(self, item):
        """Double-click: open file if attached, else toggle status"""
        assignment_id = item.data(1000)
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT file_path, status FROM assignments WHERE id = ?", (assignment_id,))
        file_path, status = cursor.fetchone()
        conn.close()

        if file_path and os.path.exists(file_path):
            webbrowser.open(file_path)
        else:
            new_status = "Completed" if status == "Pending" else "Submitted" if status == "Completed" else "Pending"
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute("UPDATE assignments SET status = ? WHERE id = ?", (new_status, assignment_id))
            conn.commit()
            conn.close()
            self.load_assignments()

    def load_assignments(self):
        """Reload assignments from database"""
        self.assignment_list.clear()
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT id, details, due_date, status, file_path FROM assignments")
        for row in cursor.fetchall():
            assignment_id, details, due_date, status, file_path = row
            display_text = f"{details} (Due: {due_date}) [{status}]"
            if file_path:
                file_name = os.path.basename(file_path)  # show file name
                display_text += f" 📎 ({file_name})"
            if status == "Completed":
                display_text += " ✅"
            elif status == "Submitted":
                display_text += " 📤"
            item = QListWidgetItem(display_text)
            item.setData(1000, assignment_id)
            self.assignment_list.addItem(item)
        conn.close()

    
class StudentERPApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.logged_in_user = None
        self.user_role = None
        self.dashboard = None

        self.setWindowTitle("🏫 School Management System")
        self.setGeometry(100, 100, 1200, 800)

        self.show_login_page()  # show login first

    def show_login_page(self): # Replace with correct import if needed
        self.login_widget = LoginPage(app_ref=self)
        self.setCentralWidget(self.login_widget)

    def goto_dashboard(self, user_email, user_role):
        # Replace with correct import if needed
        self.logged_in_user = user_email
        self.user_role = user_role
        self.dashboard = Dashboard(user_email=user_email, user_role=user_role, app_ref=self)
        self.setCentralWidget(self.dashboard)

    def logout(self):
        self.logged_in_user = None
        self.user_role = None
        self.show_login_page()
        

if __name__ == "__main__":
    ensure_data_file()  # optional utility to make sure users.dat exists
    app = QApplication(sys.argv)
    window = StudentERPApp()  # ✅ Not LoginPage
    window.show()
    sys.exit(app.exec_())
