import os
import pickle
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QMessageBox, QToolButton,QMainWindow,QFileDialog,QFrame
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt
import sys


import os
import pickle
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QToolButton, QMessageBox,QGraphicsDropShadowEffect,
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt

import os
import pickle
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QToolButton
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt

LOGIN_FILE = "login_dat"

# Ensure login file exists with default users
def initialize_login_file():
    if not os.path.exists(LOGIN_FILE):
        users = {
            "admin@gmail.com": {
                "role": "admin", "password": "123", "name": "Admin", "phone": "9999999999"
            },
            "code_teacher@gmail.com": {
                "role": "teacher", "password": "123", "name": "Mr. Teacher", "phone": "8888888888"
            },
            "code_student@gmail.com": {
                "role": "student", "password": "123", "name": "Student One", "phone": "7777777777"
            },
            "code_owner@gmail.com": {
                "role": "owner", "password": "123", "name": "System Owner", "phone": "6666666666"
            }
        }
        with open(LOGIN_FILE, "wb") as f:
            pickle.dump(users, f)

initialize_login_file()

class LoginPage(QWidget):
    def __init__(self, app_ref):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("🔐 School ERP Login")
        self.setGeometry(100, 100, 500, 400)

        self.setStyleSheet("""
            QWidget {
                background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                    stop:0 #e0f7fa, stop:1 #e1bee7);
                font-family: 'Segoe UI';
            }
            QLineEdit, QPushButton {
                font-size: 14px;
                padding: 10px;
                border-radius: 8px;
            }
            QPushButton {
                background-color: #6a1b9a;
                color: white;
            }
            QPushButton:hover {
                background-color: #8e24aa;
            }
        """)

        self.build_ui()

    def build_ui(self):
        title = QLabel("School ERP Login")
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("📧 Email address")
        self.email_input.setFixedHeight(40)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("🔒 Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(40)

        # Toggle Password Visibility Button
        self.toggle_password_btn = QToolButton(self.password_input)
        self.toggle_password_btn.setIcon(QIcon.fromTheme("view-hidden", QIcon("eye-off.png")))
        self.toggle_password_btn.setCheckable(True)
        self.toggle_password_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_password_btn.clicked.connect(self.toggle_password)
        self.reposition_eye()
        self.password_input.textChanged.connect(self.reposition_eye)

        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self.check_login)

        self.forgot_btn = QPushButton("Forgot Password?")
        self.forgot_btn.setFlat(True)
        self.forgot_btn.setStyleSheet("color: #6a1b9a; text-decoration: underline;")
        self.forgot_btn.clicked.connect(self.forgot_password)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addSpacing(20)
        layout.addWidget(self.email_input)
        layout.addWidget(self.password_input)
        layout.addWidget(self.forgot_btn)
        layout.addSpacing(10)
        layout.addWidget(self.login_btn)
        layout.setContentsMargins(50, 40, 50, 40)

        self.setLayout(layout)

    def reposition_eye(self):
        self.toggle_password_btn.move(self.password_input.width() - 30, 8)

    def toggle_password(self):
        if self.toggle_password_btn.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_password_btn.setIcon(QIcon.fromTheme("view-visible", QIcon("eye.png")))
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_password_btn.setIcon(QIcon.fromTheme("view-hidden", QIcon("eye-off.png")))

    def forgot_password(self):
        QMessageBox.information(self, "Forgot Password", "Please contact your system administrator.")

    def check_login(self):
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()

        if not email or not password:
            QMessageBox.warning(self, "Input Error", "Please fill in both fields.")
            return

        try:
            with open(LOGIN_FILE, "rb") as f:
                users = pickle.load(f)
        except Exception as e:
            QMessageBox.critical(self, "File Error", f"Error reading login data.\n{e}")
            return

        if email in users:
            user_info = users[email]
            if user_info.get("password") == password:
                role = user_info.get("role", "admin")
                QMessageBox.information(self, "Login Success ✅", f"Logged in as {role.upper()}")
                self.app_ref.logged_in_user = email
                self.app_ref.user_role = role
                self.app_ref.goto_dashboard(email, role)
            else:
                QMessageBox.warning(self, "Wrong Password", "Incorrect password.")
        else:
            QMessageBox.warning(self, "User Not Found", "Email not found in the system.")

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QPushButton, QHBoxLayout,
    QListWidgetItem, QMessageBox, QDialog, QLabel, QLineEdit,
    QDateTimeEdit, QDialogButtonBox, QSystemTrayIcon, QApplication, QStyle
)
from PyQt5.QtCore import QTimer, QDateTime, Qt, QObject, pyqtSignal
from PyQt5.QtGui import QIcon
from datetime import datetime
import sys

# ---------------------- ReminderManager ----------------------

class ReminderManager(QObject):
    reminder_due = pyqtSignal(dict)
    reminder_added = pyqtSignal()
    reminder_changed = pyqtSignal(list)
    reminder_duplicate = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.reminders = []
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_reminders)
        self.timer.start(10 * 1000)  # Check every 10 seconds

    def add_reminder(self, title, dt_str):
        if any(r["title"] == title and r["datetime"] == dt_str for r in self.reminders):
            self.reminder_duplicate.emit(title)
            return

        self.reminders.append({
            "title": title,
            "datetime": dt_str,
            "done": False
        })
        self.reminder_added.emit()
        self.reminder_changed.emit(self.reminders)

    def delete_reminder(self, title, dt_str):
        original_len = len(self.reminders)
        self.reminders = [
            r for r in self.reminders
            if not (r["title"] == title and r["datetime"] == dt_str)
        ]
        if len(self.reminders) < original_len:
            self.reminder_changed.emit(self.reminders)

    def check_reminders(self):
        now = datetime.now()
        for r in self.reminders:
            if not r["done"]:
                due_time = datetime.fromisoformat(r["datetime"])
                if now >= due_time:
                    r["done"] = True
                    self.reminder_due.emit(r)
                    self.reminder_changed.emit(self.reminders)

    def clear_all(self):
        self.reminders = []
        self.reminder_changed.emit(self.reminders)

    def get_all_reminders(self):
        return [f"{r['title']} at {r['datetime']}" for r in self.reminders if not r["done"]]


# ---------------------- AddReminderDialog ----------------------

class AddReminderDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Reminder")
        self.setFixedSize(300, 200)

        layout = QVBoxLayout(self)

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Reminder Title")
        layout.addWidget(QLabel("Title:"))
        layout.addWidget(self.title_edit)

        self.datetime_edit = QDateTimeEdit(QDateTime.currentDateTime())
        self.datetime_edit.setCalendarPopup(True)
        layout.addWidget(QLabel("Date & Time:"))
        layout.addWidget(self.datetime_edit)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def get_data(self):
        return self.title_edit.text(), self.datetime_edit.dateTime().toString(Qt.ISODate)


# ---------------------- ReminderPanel ----------------------

class ReminderPanel(QWidget):
    def __init__(self, reminder_manager, tray_icon):
        super().__init__()
        self.reminder_manager = reminder_manager
        self.tray_icon = tray_icon
        self.setWindowTitle("⏰ Reminders")
        self.setGeometry(100, 100, 400, 300)

        self.setStyleSheet("""
            QWidget {
                background-color: #fffefc;
                font-family: 'Segoe UI';
                font-size: 13px;
            }
            QPushButton {
                padding: 6px 12px;
                background-color: #007bff;
                color: white;
                border-radius: 5px;
            }
            QListWidget {
                border: 1px solid #ccc;
                background-color: #f9f9f9;
            }
        """)

        layout = QVBoxLayout(self)
        self.reminder_list = QListWidget()
        layout.addWidget(self.reminder_list)

        self.add_btn = QPushButton("➕ Add Reminder")
        layout.addWidget(self.add_btn)

        self.add_btn.clicked.connect(self.show_add_dialog)
        self.reminder_manager.reminder_changed.connect(self.load_reminders)
        self.reminder_manager.reminder_due.connect(self.show_due_notification)

        self.load_reminders()

    def show_add_dialog(self):
        dialog = AddReminderDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            title, dt_str = dialog.get_data()
            if title:
                self.reminder_manager.add_reminder(title, dt_str)

    def load_reminders(self):
        self.reminder_list.clear()
        for reminder_text in self.reminder_manager.get_all_reminders():
            self.reminder_list.addItem(QListWidgetItem(reminder_text))

    def show_due_notification(self, reminder):
        message = f"Reminder: {reminder['title']} is due now!"
        self.tray_icon.showMessage("Reminder Due!", message, QSystemTrayIcon.Information)
class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎓 Codevocado ERP System")
        self.setGeometry(100, 100, 1200, 800)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.login_page = LoginPage(app_ref=self)
        self.stack.addWidget(self.login_page)
        self.stack.setCurrentWidget(self.login_page)

        self.tray_icon = QSystemTrayIcon(QIcon.fromTheme("dialog-information"), self)
        self.tray_icon.setToolTip("🔔 Reminder Notifier")
        self.tray_icon.show()

        self.reminder_mgr = ReminderManager()
        self.reminder_panel = ReminderPanel(self.reminder_mgr, self.tray_icon)

        self.theme = "light"
        self.light_style = """
            QWidget { background-color: #f0f8ff; color: #000; }
            QPushButton { background-color: #e6f2ff; border-radius: 6px; padding: 6px; }
        """
        self.dark_style = """
            QWidget { background-color: #2e2e2e; color: #ffffff; }
            QPushButton { background-color: #444444; border-radius: 6px; padding: 6px; }
        """
        self.setStyleSheet(self.light_style)

        self.logged_in_user = None
        self.user_role = None
        self.product_key = None
        self.dashboard = None
        self.school_api = None

    def goto_dashboard(self, email, role, product_key=None):
        self.logged_in_user = email
        self.user_role = role
        self.product_key = product_key

        if product_key:
            self.school_api = SchoolAPI(product_key)
            ads = self.school_api.get_ads()
            print("🔰 Ads loaded from API:", ads)

        if self.dashboard:
            self.stack.removeWidget(self.dashboard)
            self.dashboard.deleteLater()

        from dashboard import Dashboard  # Avoid circular import
        self.dashboard = Dashboard(email, parent=self)
        self.stack.addWidget(self.dashboard)
        self.stack.setCurrentWidget(self.dashboard)

        self.reminder_mgr.reminder_changed.connect(self.dashboard.update_reminders_from_data)

    def logout(self):
        self.logged_in_user = None
        self.user_role = None
        self.product_key = None
        self.school_api = None

        if self.dashboard:
            self.stack.removeWidget(self.dashboard)
            self.dashboard.deleteLater()
            self.dashboard = None

        self.stack.removeWidget(self.login_page)
        self.login_page.deleteLater()

        self.login_page = LoginPage(app_ref=self)
        self.stack.addWidget(self.login_page)
        self.stack.setCurrentWidget(self.login_page)

    def open_reminder_panel(self):
        self.reminder_panel.show()

    def toggle_theme(self):
        if self.theme == "light":
            self.setStyleSheet(self.dark_style)
            self.theme = "dark"
        else:
            self.setStyleSheet(self.light_style)
            self.theme = "light"

    def open_admission(self):
        self.dashboard.load_page(AdmissionForm(app_ref=self))

    def open_attendance(self):
        self.dashboard.load_page(AttendanceForm(app_ref=self))

    def open_leave_application(self):
        self.dashboard.load_page(LeaveApplicationPanel(app_ref=self))

    def open_library(self):
        self.dashboard.load_page(LibraryPage(app_ref=self))

    def open_fees(self):
        self.dashboard.load_page(FeesPage(app_ref=self))

    def open_teachers(self):
        self.dashboard.load_page(TeacherPage(app_ref=self))

    def open_timetable(self):
        self.dashboard.load_page(TimetablePage(app_ref=self))

    def open_exam(self):
        self.dashboard.load_page(ExamPage(app_ref=self))

    def open_holidays(self):
        self.dashboard.load_page(HolidayPage(app_ref=self))

    def open_bus_services(self):
        self.dashboard.load_page(BusServiceForm(app_ref=self))
        
from PyQt5.QtWidgets import (
    QWidget, QPushButton, QLabel, QVBoxLayout,
    QGridLayout, QHBoxLayout, QSizePolicy
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt


class Dashboard(QWidget):
    def __init__(self, user_email, user_role, parent=None, app_ref=None):
        super().__init__()
        self.user_email = user_email
        self.user_role = user_role
        self.parent = parent
        self.app_ref = app_ref

        self.setWindowTitle("School Management Dashboard")
        self.setGeometry(100, 100, 1200, 700)
        self.setStyleSheet("background-color: #f0f4f7;")

        # Layouts
        self.main_layout = QHBoxLayout(self)
        self.sidebar = QVBoxLayout()
        self.content_area = QStackedWidget()

        # Title Header
        self.title_label = QLabel("Welcome to the School Dashboard")
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #333;")
        self.title_label.setAlignment(Qt.AlignCenter)

        # Sidebar Buttons with Icons
        self.buttons = {
            "Admission": ("/icons/admission.png", self.app_ref.open_admission_panel),
            "Attendance": ("/icons/attendance.png", self.app_ref.open_attendance_panel),
            "Fees": ("/icons/fees.png", self.app_ref.open_fees_panel),
            "Teachers": ("/icons/teacher.png", self.app_ref.open_teacher_panel),
            "Leave Requests": ("/icons/leave.png", self.app_ref.open_leave_panel),
            "Leave Approvals": ("/icons/approval.png", self.app_ref.open_leave_approval_panel),
            "Notices": ("/icons/notice.png", self.app_ref.open_notice_panel),
            "Reminders": ("/icons/reminder.png", self.app_ref.open_reminder_panel),
            "Library": ("/icons/library.png", self.app_ref.open_library_panel),
            "Exams": ("/icons/exam.png", self.app_ref.open_exam_panel),
            "Timetable": ("/icons/timetable.png", self.app_ref.open_timetable_panel)
        }

        for name, (icon_path, handler) in self.buttons.items():
            btn = QPushButton(f"  {name}")
            btn.setIcon(QIcon(icon_path))
            btn.setIconSize(QSize(24, 24))
            btn.setStyleSheet("padding: 10px; text-align: left; font-weight: bold; background-color: #1976d2; color: white; border-radius: 5px;")
            btn.clicked.connect(handler)
            self.sidebar.addWidget(btn)

        self.sidebar.addStretch()

        # Sidebar Widget
        sidebar_widget = QWidget()
        sidebar_widget.setLayout(self.sidebar)
        sidebar_widget.setFixedWidth(230)
        sidebar_widget.setStyleSheet("background-color: #1565c0; padding: 10px;")

        # Content Area Styling
        content_container = QVBoxLayout()
        content_container.addWidget(self.title_label)
        content_container.addWidget(self.content_area)

        content_widget = QWidget()
        content_widget.setLayout(content_container)

        # Add to Main Layout
        self.main_layout.addWidget(sidebar_widget)
        self.main_layout.addWidget(content_widget)

        self.setLayout(self.main_layout)

    def display_panel(self, panel_widget):
        if self.content_area.indexOf(panel_widget) == -1:
            self.content_area.addWidget(panel_widget)
        self.content_area.setCurrentWidget(panel_widget)

    def refresh_dashboard(self):
        self.title_label.setText(f"Welcome {self.user_role.title()} - {self.user_email}")
        self.title_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #0d47a1; padding: 10px;")
        self.title_label.repaint()

    def set_default_panel(self):
        default_label = QLabel("Dashboard Overview")
        default_label.setAlignment(Qt.AlignCenter)
        default_label.setStyleSheet("font-size: 18px; color: #444;")
        container = QWidget()
        layout = QVBoxLayout()
        layout.addStretch()
        layout.addWidget(default_label)
        layout.addStretch()
        container.setLayout(layout)
        self.display_panel(container)

    def logout(self):
        confirmation = QMessageBox.question(self, "Logout", "Are you sure you want to logout?", QMessageBox.Yes | QMessageBox.No)
        if confirmation == QMessageBox.Yes:
            self.close()
            if self.parent:
                self.parent.show_login()

                
# school_api_module.py
import requests

BASE_URL = "https://webapi.codevocado.in/school-api"

def register_school(data):
    try:
        response = requests.post(f"{BASE_URL}/generate-key", json=data)
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def fetch_school_details(key):
    try:
        response = requests.get(f"{BASE_URL}/get-details", params={"key": key})
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def load_ads(key):
    try:
        response = requests.get(f"{BASE_URL}/get-ads", params={"key": key})
        return response.json()
    except Exception as e:
        return {"error": str(e)}

class SchoolAPI:
    def __init__(self, key):
        self.key = key

    def get_details(self):
        return fetch_school_details(self.key)

    def get_ads(self):
        return load_ads(self.key)

    @staticmethod
    def generate_product_key(data):
        return register_school(data)

    @staticmethod
    def get_user_details(key):
        return fetch_school_details(key)

    @staticmethod
    def get_ads_static(key):
        return load_ads(key)

        
# ------------------ Admission Form ---------------------
class AdmissionForm(QWidget):
    def __init__(self, app_ref):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("🎓 Student Admission")

        self.admission_data = []  # Store in-memory records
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

        # Form layout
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

        # Upload File Button
        self.upload_btn = QPushButton("📁 Upload Photo or Document")
        self.upload_btn.clicked.connect(self.upload_file)
        layout.addWidget(self.upload_btn)

        # Submit Button
        self.add_btn = QPushButton("➕ Submit Admission")
        self.add_btn.clicked.connect(self.save_admission)
        layout.addWidget(self.add_btn)

        # Admission Records Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Class", "Phone", "Email", "File"])
        layout.addWidget(QLabel("🗂️ Admission Records"))
        layout.addWidget(self.table)

        # Export CSV Button
        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        layout.addWidget(self.export_btn)

        # View .dat File Button
        self.viewDataBtn = QPushButton("📄 View .dat File Data")
        self.viewDataBtn.setStyleSheet("""
            QPushButton {
                background-color: #ffa07a;
                padding: 8px;
                border-radius: 8px;
                font-weight: bold;
            }
        """)
        self.viewDataBtn.clicked.connect(self.view_dat_file)
        layout.addWidget(self.viewDataBtn)

        # Back to Dashboard Button
        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        layout.addWidget(self.back_btn)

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

        # Save to in-memory list
        self.admission_data.append([
            name, class_val, phone, email, os.path.basename(self.uploaded_file or "N/A")
        ])

        # Clear form
        self.name_input.clear()
        self.class_input.setCurrentIndex(0)
        self.phone_input.clear()
        self.email_input.clear()
        self.uploaded_file = ""

        # Refresh table
        self.load_admissions()

        # Save to .dat file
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

    def back_to_dashboard(self):
        self.close()
        self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)
# Part 4/5: AttendanceForm (with Scroll and working Back button)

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
        if self.app_ref:
            self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)
from PyQt5.QtCore import QDate

import os, pickle
from functools import partial
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QComboBox, QDateEdit,
    QTextEdit, QPushButton, QVBoxLayout, QFormLayout, QTableWidget, QTableWidgetItem,
    QMessageBox
)


# ------------------ Leave Application Panel (Student) ------------------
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

        # ✅ Refresh button added correctly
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
        if self.app_ref:
            self.app_ref.dashboard.show_dashboard_home

# ------------------ Leave Approval Panel (Admin) ------------------
class LeaveApprovalPanel(QWidget):
    def __init__(self, data_file="leave_applications.dat"):
        super().__init__()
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
        title = QLabel("🛠️ Review and Approve Leave Applications")
        title.setFont(QFont("Segoe UI", 16))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.table = QTableWidget()
        layout.addWidget(self.table)

        self.load_leaves()

    def load_leaves(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, "rb") as f:
                loaded = pickle.load(f)
                self.leaves = [item if len(item) == 6 else (*item, "Pending") for item in loaded]

        self.table.setRowCount(len(self.leaves))
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(["Name", "Type", "From", "To", "Reason", "Status", "Approve", "Reject"])

        for row, (name, leave_type, from_date, to_date, reason, status) in enumerate(self.leaves):
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(leave_type))
            self.table.setItem(row, 2, QTableWidgetItem(from_date))
            self.table.setItem(row, 3, QTableWidgetItem(to_date))
            self.table.setItem(row, 4, QTableWidgetItem(reason))
            self.table.setItem(row, 5, QTableWidgetItem(status))

            btn_approve = QPushButton("Approve")
            btn_approve.setObjectName("Approve")
            btn_approve.clicked.connect(partial(self.update_status, row, "Approved"))

            btn_reject = QPushButton("Reject")
            btn_reject.setObjectName("Reject")
            btn_reject.clicked.connect(partial(self.update_status, row, "Rejected"))

            self.table.setCellWidget(row, 6, btn_approve)
            self.table.setCellWidget(row, 7, btn_reject)

        self.table.resizeColumnsToContents()

    def update_status(self, row, new_status):
        self.leaves[row] = (*self.leaves[row][:5], new_status)
        with open(self.data_file, "wb") as f:
            pickle.dump(self.leaves, f)
        self.load_leaves()
        QMessageBox.information(self, "Status Updated", f"Leave marked as {new_status}")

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
        self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)


class FeesPage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("💰 Fees Management")

        self.data_file = "fees.dat"
        self.fees_data = self.load_fees_data()

        self.setStyleSheet("""
            QWidget { background-color: #f0f8ff; font-family: 'Segoe UI'; font-size: 13px; }
            QLineEdit, QComboBox {
                border: 1.5px solid #4682b4; border-radius: 8px;
                padding: 6px; background-color: white; color: #003366;
            }
            QPushButton {
                background-color: #4682b4; color: white; padding: 8px;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #1e90ff; }
        """)

        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)

        # --- Form ---
        form_layout = QFormLayout()
        self.name_input = QLineEdit()
        self.class_input = QComboBox()
        self.class_input.addItems(["Select"] + [str(i) for i in range(1, 11)])
        self.amount_input = QLineEdit()
        self.status_input = QComboBox()
        self.status_input.addItems(["Paid", "Pending"])

        form_layout.addRow("Student Name:", self.name_input)
        form_layout.addRow("Class:", self.class_input)
        form_layout.addRow("Amount:", self.amount_input)
        form_layout.addRow("Payment Status:", self.status_input)

        content_layout.addLayout(form_layout)

        self.add_btn = QPushButton("➕ Add Fees Record")
        self.add_btn.clicked.connect(self.add_fees)
        content_layout.addWidget(self.add_btn)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Name or Class")
        self.search_input.textChanged.connect(self.search_fees)
        content_layout.addWidget(self.search_input)

        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Name", "Class", "Amount", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        content_layout.addWidget(QLabel("📄 Fees Records"))
        content_layout.addWidget(self.table)

        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        content_layout.addWidget(self.export_btn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        content_layout.addWidget(self.back_btn)

        scroll.setWidget(content)
        layout.addWidget(scroll)
        self.load_table()

    def load_fees_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except:
                return []
        return []

    def save_fees_data(self):
        with open(self.data_file, "wb") as f:
            pickle.dump(self.fees_data, f)

    def add_fees(self):
        name = self.name_input.text().strip()
        cls = self.class_input.currentText()
        amount = self.amount_input.text().strip()
        status = self.status_input.currentText()

        if not name or cls == "Select" or not amount:
            QMessageBox.warning(self, "Incomplete", "Please fill all fields.")
            return

        record = {"name": name, "class": cls, "amount": amount, "status": status}
        self.fees_data.append(record)
        self.save_fees_data()
        self.load_table()

        self.name_input.clear()
        self.class_input.setCurrentIndex(0)
        self.amount_input.clear()
        self.status_input.setCurrentIndex(0)

        QMessageBox.information(self, "Added", "Fees record saved.")

    def load_table(self):
        self.table.setRowCount(len(self.fees_data))
        for row, fee in enumerate(self.fees_data):
            self.table.setItem(row, 0, QTableWidgetItem(fee["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(fee["class"]))
            self.table.setItem(row, 2, QTableWidgetItem(fee["amount"]))
            self.table.setItem(row, 3, QTableWidgetItem(fee["status"]))

    def search_fees(self, text):
        filtered = [
            f for f in self.fees_data
            if text.lower() in f["name"].lower() or text.lower() in f["class"].lower()
        ]
        self.table.setRowCount(len(filtered))
        for row, fee in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(fee["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(fee["class"]))
            self.table.setItem(row, 2, QTableWidgetItem(fee["amount"]))
            self.table.setItem(row, 3, QTableWidgetItem(fee["status"]))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "fees_data.csv", "CSV Files (*.csv)")
        if path:
            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Name", "Class", "Amount", "Status"])
                for fee in self.fees_data:
                    writer.writerow([fee["name"], fee["class"], fee["amount"], fee["status"]])
            QMessageBox.information(self, "Exported", f"CSV saved at {path}")

    def back_to_dashboard(self):
        self.close()
        self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)


        
class TeacherPage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("👩‍🏫 Teacher Management")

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

        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)

        # --- Form Section ---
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

        self.add_btn = QPushButton("➕ Add Teacher")
        self.add_btn.clicked.connect(self.add_teacher)
        content_layout.addWidget(self.add_btn)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search by Name or Subject")
        self.search_input.textChanged.connect(self.search_teachers)
        content_layout.addWidget(self.search_input)

        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Name", "Subject", "Qualification", "Experience"])
        self.table.horizontalHeader().setStretchLastSection(True)
        content_layout.addWidget(QLabel("📘 Teachers List"))
        content_layout.addWidget(self.table)

        self.export_btn = QPushButton("⬇️ Export to CSV")
        self.export_btn.clicked.connect(self.export_csv)
        content_layout.addWidget(self.export_btn)

        self.back_btn = QPushButton("⬅️ Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        content_layout.addWidget(self.back_btn)

        scroll.setWidget(content)
        layout.addWidget(scroll)
        self.load_table()

    def load_teachers_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "rb") as f:
                    return pickle.load(f)
            except:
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

        QMessageBox.information(self, "Added", "Teacher record saved.")

    def load_table(self):
        self.table.setRowCount(len(self.teachers_data))
        for row, t in enumerate(self.teachers_data):
            self.table.setItem(row, 0, QTableWidgetItem(t["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(t["subject"]))
            self.table.setItem(row, 2, QTableWidgetItem(t["qualification"]))
            self.table.setItem(row, 3, QTableWidgetItem(t["experience"]))

    def search_teachers(self, text):
        filtered = [
            t for t in self.teachers_data
            if text.lower() in t["name"].lower() or text.lower() in t["subject"].lower()
        ]
        self.table.setRowCount(len(filtered))
        for row, t in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(t["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(t["subject"]))
            self.table.setItem(row, 2, QTableWidgetItem(t["qualification"]))
            self.table.setItem(row, 3, QTableWidgetItem(t["experience"]))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "teachers.csv", "CSV Files (*.csv)")
        if path:
            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Name", "Subject", "Qualification", "Experience"])
                for t in self.teachers_data:
                    writer.writerow([t["name"], t["subject"], t["qualification"], t["experience"]])
            QMessageBox.information(self, "Exported", f"CSV saved to {path}")

    def back_to_dashboard(self):
        self.close()
        self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)

class TimetablePage(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref
        self.setWindowTitle("📅 Timetable Management")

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

        # --- Form ---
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

        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Class", "Day", "Period", "Subject", "Teacher"])
        self.table.horizontalHeader().setStretchLastSection(True)
        content_layout.addWidget(QLabel("📘 Timetable Records"))
        content_layout.addWidget(self.table)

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

        QMessageBox.information(self, "Added", "Timetable entry added.")

    def load_table(self):
        self.table.setRowCount(len(self.timetable_data))
        for row, t in enumerate(self.timetable_data):
            self.table.setItem(row, 0, QTableWidgetItem(t["class"]))
            self.table.setItem(row, 1, QTableWidgetItem(t["day"]))
            self.table.setItem(row, 2, QTableWidgetItem(t["period"]))
            self.table.setItem(row, 3, QTableWidgetItem(t["subject"]))
            self.table.setItem(row, 4, QTableWidgetItem(t["teacher"]))

    def search_timetable(self, text):
        filtered = [
            t for t in self.timetable_data
            if text.lower() in t["class"].lower() or text.lower() in t["teacher"].lower()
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
            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Class", "Day", "Period", "Subject", "Teacher"])
                for t in self.timetable_data:
                    writer.writerow([t["class"], t["day"], t["period"], t["subject"], t["teacher"]])
            QMessageBox.information(self, "Saved", f"CSV exported to {path}")

    def back_to_dashboard(self):
        self.close()
        self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)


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
        self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)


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

        entry = {
            "title": title,
            "date": date,
            "description": desc
        }

        self.holiday_data.append(entry)
        self.save_data()
        self.load_table()

        self.title_input.clear()
        self.date_input.setDate(QDate.currentDate())
        self.desc_input.clear()

        QMessageBox.information(self, "Success", "Holiday added successfully.")

    def load_table(self):
        self.table.setRowCount(len(self.holiday_data))
        for row, e in enumerate(self.holiday_data):
            self.table.setItem(row, 0, QTableWidgetItem(e["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(e["date"]))
            self.table.setItem(row, 2, QTableWidgetItem(e["description"]))

    def search_holidays(self, text):
        filtered = [e for e in self.holiday_data if text.lower() in e["title"].lower() or text in e["date"]]
        self.table.setRowCount(len(filtered))
        for row, e in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(e["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(e["date"]))
            self.table.setItem(row, 2, QTableWidgetItem(e["description"]))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "holiday_list.csv", "CSV Files (*.csv)")
        if path:
            with open(path, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Title", "Date", "Description"])
                for e in self.holiday_data:
                    writer.writerow([e["title"], e["date"], e["description"]])
            QMessageBox.information(self, "Saved", f"CSV exported to {path}")

    def back_to_dashboard(self):
        self.close()
        self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)
        
        import sys, pickle, os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, 
    QMessageBox, QTextEdit, QScrollArea, QFormLayout, QHBoxLayout
)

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
        except:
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
        self.dashboard.load_page(QWidget())  # This clears and returns to original dashboard stats

import os
from PyQt5.QtWidgets import (
    QMainWindow, QStackedWidget, QSystemTrayIcon, QInputDialog, QMessageBox
)
from PyQt5.QtGui import QIcon

class SchoolApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Codevocado ERP")
        self.setGeometry(100, 100, 1200, 800)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.tray_icon = QSystemTrayIcon(QIcon("bell.png"), self)
        self.tray_icon.setToolTip("Codevocado ERP")
        self.tray_icon.show()

        self.reminder_mgr = ReminderManager()
        self.reminder_panel = ReminderPanel(self.reminder_mgr, self.tray_icon)

        self.logged_in_user = None
        self.user_role = None
        self.dashboard = None
        self.theme = "light"
        self.school_api = None

        # Load login page
        self.login_page = LoginPage(app_ref=self)
        self.stack.addWidget(self.login_page)
        self.stack.setCurrentWidget(self.login_page)

        self.product_key = self.load_product_key()

    # =========================== Dashboard Navigation ===========================

    def goto_dashboard(self, email, role):
        self.logged_in_user = email
        self.user_role = role

        if self.product_key:
            self.school_api = SchoolAPI(self.product_key)
            fetch_school_details(self.product_key)
            load_ads(self.product_key)

        if self.dashboard:
            self.stack.removeWidget(self.dashboard)
            self.dashboard.deleteLater()

        self.dashboard = Dashboard(user_email=email, user_role=role, parent=self, app_ref=self)
        self.stack.addWidget(self.dashboard)
        self.stack.setCurrentWidget(self.dashboard)

        self.reminder_mgr.reminder_changed.connect(self.dashboard.update_reminders_from_data)

    def back_to_dashboard(self):
        if self.dashboard:
            self.stack.setCurrentWidget(self.dashboard)

    # =========================== Theme ===========================

    def toggle_theme(self):
        if self.theme == "light":
            self.setStyleSheet("QWidget { background-color: #2c2c2c; color: white; }")
            self.theme = "dark"
        else:
            self.setStyleSheet("")
            self.theme = "light"

    # =========================== Page Navigation ===========================

    def open_admission_panel(self):
        self.dashboard.load_page(AdmissionForm(self))

    def open_attendance_panel(self):
        self.dashboard.load_page(AttendanceForm(self))

    def open_library_panel(self):
        self.dashboard.load_page(LibraryPage(self))

    def open_fees_panel(self):
        self.dashboard.load_page(FeesPage(self))

    def open_teacher_panel(self):
        self.dashboard.load_page(TeacherPage(self))

    def open_timetable_panel(self):
        self.dashboard.load_page(TimetablePage(self))

    def open_exam_panel(self):
        self.dashboard.load_page(ExamPage(self))

    def open_holiday_panel(self):
        self.dashboard.load_page(HolidayPage(self))

    def open_bus_service_panel(self):
        self.dashboard.load_page(BusServiceForm(self))

    def open_leave_panel(self):
        self.dashboard.load_page(LeaveApplicationPanel(self))

    def open_leave_approval_panel(self):
        self.dashboard.load_page(LeaveApplicationPanel(self, approval_mode=True))

    def open_notice_panel(self):
        self.dashboard.load_page(NoticePanel(self))

    def open_reminder_panel(self):
        try:
            self.reminder_panel.show()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open Reminder Panel:\n{str(e)}")

    # =========================== Authentication ===========================

    def logout(self):
        self.logged_in_user = None
        self.user_role = None
        self.school_api = None

        if self.dashboard:
            self.stack.removeWidget(self.dashboard)
            self.dashboard.deleteLater()
            self.dashboard = None

        self.stack.removeWidget(self.login_page)
        self.login_page.deleteLater()

        self.login_page = LoginPage(app_ref=self)
        self.stack.addWidget(self.login_page)
        self.stack.setCurrentWidget(self.login_page)

    # =========================== School Registration API ===========================

    def register_school_key(self):
        data, ok = self.prompt_school_data()
        if ok and data:
            result = register_school(data)
            if "product_key" in result:
                self.save_product_key(result["product_key"])
                QMessageBox.information(self, "Registration Successful", f"Product Key saved:\n{result['product_key']}")
            else:
                QMessageBox.warning(self, "Registration Failed", result.get("error", "Unknown error"))

    def prompt_school_data(self):
        name, ok1 = QInputDialog.getText(self, "Register", "Name:")
        email, ok2 = QInputDialog.getText(self, "Register", "Email:")
        mobile, ok3 = QInputDialog.getText(self, "Register", "Mobile:")
        address, ok4 = QInputDialog.getText(self, "Register", "Address:")
        schoolname, ok5 = QInputDialog.getText(self, "Register", "School Name:")
        pincode, ok6 = QInputDialog.getText(self, "Register", "Pincode:")
        state, ok7 = QInputDialog.getText(self, "Register", "State:")
        district, ok8 = QInputDialog.getText(self, "Register", "District:")

        if all([ok1, ok2, ok3, ok4, ok5, ok6, ok7, ok8]):
            return {
                "name": name,
                "email": email,
                "mobile": mobile,
                "address": address,
                "schoolname": schoolname,
                "pincode": pincode,
                "state": state,
                "district": district
            }, True
        return {}, False

    def save_product_key(self, key):
        try:
            with open("product_key.txt", "w") as f:
                f.write(key)
            self.product_key = key
        except Exception as e:
            print("Error saving product key:", e)

    def load_product_key(self):
        try:
            if os.path.exists("product_key.txt"):
                with open("product_key.txt", "r") as f:
                    return f.read().strip()
        except Exception as e:
            print("Error loading product key:", e)
        return None

    # 🔄 Run the application
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SchoolApp()
    window.show()
    sys.exit(app.exec_())
