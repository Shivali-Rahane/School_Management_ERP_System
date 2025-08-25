import sys, os, csv, pickle, sqlite3
from functools import partial
from datetime import datetime

# 🔢 Data Visualization
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

# 🌐 API Integration
from school_api import SchoolAPI

# ⚙️ PyQt5 Core
from PyQt5.QtCore import Qt, QDate, QDateTime, QTimer, pyqtSignal, QObject

# 🎨 PyQt5 GUI & Icons
from PyQt5.QtGui import QFont, QPixmap, QIcon

# 🧱 PyQt5 Widgets
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QComboBox, QLabel, QPushButton, QTableWidget, QCheckBox,
    QTableWidgetItem, QScrollArea, QFileDialog, QMessageBox, QStackedWidget,
    QDateEdit, QFrame, QListWidget, QListWidgetItem, QDialog, QDialogButtonBox,
    QDateTimeEdit, QSystemTrayIcon, QStyle, QToolButton, QGroupBox, QMenu
)




LOGIN_FILE = "login_dat"

# ✅ Ensure login file exists with default users
def initialize_login_file():
    if not os.path.exists(LOGIN_FILE):
        users = {
            "admin@gmail.com": {"role": "admin", "password": "123"},
            "code_teacher@gmail.com": {"role": "teacher", "password": "123"},
            "code_student@gmail.com": {"role": "student", "password": "123"},
            "code_owner@gmail.com": {"role": "owner", "password": "123"}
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

        self.toggle_password_btn = QToolButton(self.password_input)
        self.toggle_password_btn.setIcon(QIcon.fromTheme("view-hidden"))
        self.toggle_password_btn.setCheckable(True)
        self.toggle_password_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_password_btn.clicked.connect(self.toggle_password)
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
        self.toggle_password_btn.move(self.password_input.width() - 30, 5)

    def toggle_password(self):
        if self.toggle_password_btn.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_password_btn.setIcon(QIcon.fromTheme("view-visible"))
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_password_btn.setIcon(QIcon.fromTheme("view-hidden"))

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
                self.app_ref.goto_dashboard(email, role)
            else:
                QMessageBox.warning(self, "Wrong Password", "Incorrect password.")
        else:
            QMessageBox.warning(self, "User Not Found", "Email not found in the system.")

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
        self.timer.start(10 * 1000)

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
        """Clear all reminders (used by admin from SettingsPanel)"""
        self.reminders = []
        self.reminder_changed.emit(self.reminders)


class ReminderPanel(QWidget):
    def __init__(self, mgr: ReminderManager, tray_icon: QSystemTrayIcon, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔔 Reminders")
        self.setMinimumSize(400, 300)

        self.mgr = mgr
        self.tray = tray_icon

        layout = QVBoxLayout(self)
        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("Add Reminder")
        self.add_btn.clicked.connect(self.open_add_dialog)

        self.delete_btn = QPushButton("Delete Selected")
        self.delete_btn.clicked.connect(self.delete_selected_reminder)

        btn_layout.addStretch()
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.delete_btn)
        layout.addLayout(btn_layout)

        self.mgr.reminder_due.connect(self.show_popup)
        self.mgr.reminder_added.connect(self.refresh)
        self.mgr.reminder_duplicate.connect(self.show_duplicate_warning)
        self.mgr.reminder_changed.connect(self.refresh)

        self.refresh()

    def refresh(self):
        self.list_widget.clear()
        for r in self.mgr.reminders:
            status = "✅" if r["done"] else "🕑"
            item_text = f'{status} {r["title"]} — {r["datetime"]}'
            self.list_widget.addItem(QListWidgetItem(item_text))

    def open_add_dialog(self):
        dlg = AddReminderDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            title, dt = dlg.get_data()
            if not title:
                QMessageBox.warning(self, "Error", "Reminder title cannot be empty.")
                return
            self.mgr.add_reminder(title, dt.isoformat())

    def delete_selected_reminder(self):
        selected_items = self.list_widget.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "No Selection", "Please select a reminder to delete.")
            return

        for item in selected_items:
            item_text = item.text()
            try:
                parts = item_text.split(' ', 1)[1].rsplit(" — ", 1)
                title = parts[0]
                dt_str = parts[1]
                self.mgr.delete_reminder(title, dt_str)
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not parse reminder: {e}")

    def show_popup(self, reminder_dict):
        self.refresh()
        self.tray.showMessage(
            "⏰ Reminder Due!",
            reminder_dict["title"],
            QSystemTrayIcon.Information,
            10000
        )

    def show_duplicate_warning(self, title):
        QMessageBox.warning(self, "Duplicate Reminder", f"Reminder '{title}' already exists.")


from PyQt5.QtWidgets import (
    QMainWindow, QStackedWidget, QMessageBox, QSystemTrayIcon
)
from PyQt5.QtGui import QIcon

# Import your required modules (assume they are defined elsewhere)
# from your_app_pages import LoginPage, Dashboard, StudentSetting, etc.

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Codevocado ERP System")
        self.setGeometry(100, 100, 1200, 800)

        # QStackedWidget for managing pages
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Initial login page
        self.login_page = LoginPage(app_ref=self)
        self.stack.addWidget(self.login_page)
        self.stack.setCurrentWidget(self.login_page)

        # Reminder system
        self.reminder_mgr = ReminderManager()
        self.tray_icon = QSystemTrayIcon(QIcon.fromTheme("dialog-information"), self)
        self.tray_icon.setToolTip("Reminder Notifier")
        self.tray_icon.show()

        self.reminder_panel = ReminderPanel(self.reminder_mgr, self.tray_icon)

        # Theme setup
        self.theme = "light"
        self.light_style = "QWidget { background-color: #f0f8ff; }"
        self.dark_style = "QWidget { background-color: #2e2e2e; color: white; }"

        # Session variables
        self.dashboard = None
        self.logged_in_user = None
        self.user_role = None

    # ---------- Navigation Methods ----------

    def goto_dashboard(self, email, role):
        self.logged_in_user = email
        self.user_role = role

        # Clean up old dashboard if any
        if self.dashboard:
            self.stack.removeWidget(self.dashboard)
            self.dashboard.deleteLater()

        self.dashboard = Dashboard(email, parent=self)
        self.stack.addWidget(self.dashboard)
        self.stack.setCurrentWidget(self.dashboard)

        # Link reminders to dashboard
        self.reminder_mgr.reminder_changed.connect(self.dashboard.update_reminders_from_data)

    def logout(self):
        self.logged_in_user = None
        self.user_role = None

        # Clean dashboard
        if self.dashboard:
            self.stack.removeWidget(self.dashboard)
            self.dashboard.deleteLater()
            self.dashboard = None

        # Remove and reset login page to avoid duplication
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

    # ---------- Page Loaders ----------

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

    def open_settings_panel(self):
        self.dashboard.load_page(SettingsPanel(app_ref=self))

    def open_student_setting(self):
        self.dashboard.load_page(StudentSetting(app_ref=self))



from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox, QDialog, QFormLayout
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

# Make sure ChangePasswordDialog and EditProfileDialog are already defined or imported above this code.

class SettingsPanel(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref

        self.setStyleSheet("""
            QWidget {
                background-color: #f5f5ff;
                font-family: 'Segoe UI';
                font-size: 14px;
            }
            QLabel {
                font-weight: bold;
                font-size: 16px;
                color: #333366;
            }
            QPushButton {
                background-color: #6666cc;
                color: white;
                padding: 10px 15px;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4d4db3;
            }
        """)

        layout = QVBoxLayout(self)

        # 🔙 Back Button
        back_btn = QPushButton("⬅️ Back to Dashboard")
        back_btn.clicked.connect(self.go_back_to_dashboard)
        layout.addWidget(back_btn)

        # ⚙️ Title
        title = QLabel("⚙️ Admin Settings Panel")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(20)

        # 🌗 Theme Toggle
        theme_btn = QPushButton("🌗 Toggle Theme")
        theme_btn.clicked.connect(self.toggle_theme)
        layout.addWidget(theme_btn)

        # 🔐 Change Password
        change_pass_btn = QPushButton("🔐 Change Password")
        change_pass_btn.clicked.connect(self.change_password)
        layout.addWidget(change_pass_btn)

        # 📝 Edit Admin Profile
        edit_profile_btn = QPushButton("📝 Edit Profile")
        edit_profile_btn.clicked.connect(self.edit_profile)
        layout.addWidget(edit_profile_btn)

        # 🧹 Clear All Reminders
        clear_btn = QPushButton("🧹 Clear All Reminders")
        clear_btn.clicked.connect(self.clear_all_reminders)
        layout.addWidget(clear_btn)

        # 🚪 Logout
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.clicked.connect(self.confirm_logout)
        layout.addWidget(logout_btn)

        layout.addStretch()

    def go_back_to_dashboard(self):
        if self.app_ref:
            self.app_ref.back_to_dashboard()

    def toggle_theme(self):
        if self.app_ref:
            self.app_ref.toggle_theme()

    def clear_all_reminders(self):
        if self.app_ref and hasattr(self.app_ref, "reminder_mgr"):
            self.app_ref.reminder_mgr.reminders.clear()
            self.app_ref.reminder_mgr.reminder_changed.emit([])
            QMessageBox.information(self, "Cleared", "✅ All reminders have been cleared.")

    def confirm_logout(self):
        confirm = QMessageBox.question(
            self,
            "Logout",
            "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes and self.app_ref:
            self.app_ref.logout()

    def change_password(self):
        dialog = ChangePasswordDialog(self)
        dialog.exec_()

    def edit_profile(self):
        dialog = EditProfileDialog(self)
        dialog.exec_()

class ChangePasswordDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔐 Change Password")
        self.setFixedSize(380, 280)

        self.setStyleSheet("""
            QDialog {
                background-color: #f0f4ff;
                font-family: 'Segoe UI';
                font-size: 13px;
            }
            QLabel {
                font-weight: bold;
                color: #333366;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #ccccff;
                border-radius: 5px;
            }
            QPushButton {
                background-color: #6666cc;
                color: white;
                padding: 8px 15px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #4d4db3;
            }
        """)

        layout = QFormLayout()

        # Old Password Field + Eye Button
        self.old_pass = QLineEdit()
        self.old_pass.setEchoMode(QLineEdit.Password)
        self.old_pass_btn = QPushButton("👁")
        self.old_pass_btn.setCheckable(True)
        self.old_pass_btn.clicked.connect(lambda: self.toggle_password(self.old_pass, self.old_pass_btn))

        old_layout = QHBoxLayout()
        old_layout.addWidget(self.old_pass)
        old_layout.addWidget(self.old_pass_btn)
        layout.addRow("Old Password:", old_layout)

        # New Password Field + Eye Button
        self.new_pass = QLineEdit()
        self.new_pass.setEchoMode(QLineEdit.Password)
        self.new_pass_btn = QPushButton("👁")
        self.new_pass_btn.setCheckable(True)
        self.new_pass_btn.clicked.connect(lambda: self.toggle_password(self.new_pass, self.new_pass_btn))

        new_layout = QHBoxLayout()
        new_layout.addWidget(self.new_pass)
        new_layout.addWidget(self.new_pass_btn)
        layout.addRow("New Password:", new_layout)

        # Confirm Password Field + Eye Button
        self.confirm_pass = QLineEdit()
        self.confirm_pass.setEchoMode(QLineEdit.Password)
        self.confirm_pass_btn = QPushButton("👁")
        self.confirm_pass_btn.setCheckable(True)
        self.confirm_pass_btn.clicked.connect(lambda: self.toggle_password(self.confirm_pass, self.confirm_pass_btn))

        confirm_layout = QHBoxLayout()
        confirm_layout.addWidget(self.confirm_pass)
        confirm_layout.addWidget(self.confirm_pass_btn)
        layout.addRow("Confirm Password:", confirm_layout)

        # Submit Button
        btn = QPushButton("Change Password")
        btn.clicked.connect(self.change_password)
        layout.addRow(btn)

        self.setLayout(layout)

    def toggle_password(self, line_edit, button):
        if button.isChecked():
            line_edit.setEchoMode(QLineEdit.Normal)
            button.setText("🙈")
        else:
            line_edit.setEchoMode(QLineEdit.Password)
            button.setText("👁")

    def change_password(self):
        import pickle, os

        old = self.old_pass.text()
        new = self.new_pass.text()
        confirm = self.confirm_pass.text()

        # Get email of current logged-in user from app_ref
        app_ref = self.parent().app_ref if self.parent() else None
        if not app_ref or not hasattr(app_ref, "logged_in_user"):
            QMessageBox.critical(self, "Error", "App reference or user session missing.")
            return

        email = app_ref.logged_in_user
        LOGIN_FILE = "login_dat"

        if not old or not new or not confirm:
            QMessageBox.warning(self, "Error", "All fields are required.")
            return

        if new != confirm:
            QMessageBox.warning(self, "Mismatch", "New passwords do not match.")
            return

        try:
            if not os.path.exists(LOGIN_FILE):
                QMessageBox.critical(self, "Error", "Login file not found.")
                return

            with open(LOGIN_FILE, "rb") as f:
                users = pickle.load(f)

            if email in users and users[email]["password"] == old:
                users[email]["password"] = new
                with open(LOGIN_FILE, "wb") as f:
                    pickle.dump(users, f)
                QMessageBox.information(self, "Success ✅", "Password changed successfully.")
                self.accept()
            else:
                QMessageBox.warning(self, "Error", "Old password is incorrect.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update password.\n{e}")

class EditProfileDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📝 Edit Admin Profile")
        self.setFixedSize(400, 260)

        self.setStyleSheet("""
            QDialog {
                background-color: #f8f8ff;
                font-family: 'Segoe UI';
                font-size: 13px;
            }
            QLabel {
                font-weight: bold;
                color: #003366;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #aaaaff;
                border-radius: 5px;
            }
            QPushButton {
                background-color: #6666cc;
                color: white;
                padding: 8px 15px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #4d4db3;
            }
        """)

        layout = QFormLayout()

        self.name = QLineEdit()
        self.email = QLineEdit()
        self.phone = QLineEdit()

        layout.addRow("Name:", self.name)
        layout.addRow("Email:", self.email)
        layout.addRow("Phone:", self.phone)

        btn = QPushButton("Save Profile")
        btn.clicked.connect(self.save_profile)

        layout.addRow(btn)
        self.setLayout(layout)

    def save_profile(self):
        name = self.name.text()
        email = self.email.text()
        phone = self.phone.text()

        if not name or not email or not phone:
            QMessageBox.warning(self, "Error", "All fields are required.")
            return

        QMessageBox.information(self, "Saved", "✅ Profile updated successfully.")
        self.accept()

from PyQt5.QtWidgets import *
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
import os, pickle

class Dashboard(QWidget):
    def __init__(self, user_email, parent):
        super().__init__()
        self.parent = parent
        self.user_email = user_email

        self.setStyleSheet("""
            QWidget { background-color: #ffe6f0; font-family: 'Segoe UI'; font-size: 14px; color: #4b004b; }
            QLabel#Header { font-size: 24px; font-weight: bold; color: #800080; }
            QPushButton {
                background-color: #cc66cc; color: white; padding: 10px;
                border: none; border-radius: 10px; font-weight: bold;
            }
            QPushButton:hover { background-color: #b300b3; }
        """)

        main_layout = QVBoxLayout(self)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        main_layout.addWidget(scroll_area)

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(20, 20, 20, 20)
        scroll_layout.setSpacing(20)
        scroll_area.setWidget(scroll_content)

        # Logo & Title
        logo = QLabel(alignment=Qt.AlignCenter)
        pixmap = QPixmap("codevocado.jpg")
        logo.setPixmap(pixmap.scaled(180, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)) if not pixmap.isNull() else logo.setText("CODEVOCADO SYSTEM")

        title = QLabel("💻🥑 Codevocado ERP Dashboard", alignment=Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        scroll_layout.addWidget(logo)
        scroll_layout.addWidget(title)

        # Top Bar
        top_bar = QHBoxLayout()
        self.header = QLabel(f"🎓 Welcome, {user_email}", objectName="Header", alignment=Qt.AlignLeft)
        top_bar.addWidget(self.header)
        top_bar.addStretch()

        theme_btn = QPushButton("🌗 Theme")
        theme_btn.clicked.connect(self.parent.toggle_theme)
        theme_btn.setFixedWidth(120)
        top_bar.addWidget(theme_btn)

        menu_btn = QToolButton()
        menu_btn.setText("⋮")
        menu_btn.setFont(QFont("Segoe UI", 20, QFont.Bold))
        menu_btn.setPopupMode(QToolButton.InstantPopup)
        menu_btn.setFixedSize(40, 40)
        menu_btn.setStyleSheet("""
            QToolButton {
                background: transparent;
                color: #4b004b;
                border: none;
            }
            QToolButton::menu-indicator { image: none; }
        """)
        menu = QMenu(menu_btn)
        menu.setStyleSheet("""
            QMenu { background-color: #fff0f5; font-family: 'Segoe UI'; font-size: 13px; }
            QMenu::item { padding: 8px 20px; }
            QMenu::item:selected { background-color: #ffccff; }
        """)
        menu.addAction("⚙️ Student Settings", lambda: self.parent.open_student_setting())
        menu.addAction("🚪 Logout", self.logout_user)
        menu_btn.setMenu(menu)
        top_bar.addWidget(menu_btn)

        scroll_layout.addLayout(top_bar)

        # Sidebar
        sidebar = QVBoxLayout()
        section_label = QLabel("📚 Modules")
        section_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        section_label.setStyleSheet("color: #800080;")
        sidebar.addWidget(section_label)

        def add_btn(text, func):
            btn = QPushButton(text)
            btn.setFixedHeight(40)
            btn.clicked.connect(func)
            sidebar.addWidget(btn)

        # Modules
        add_btn("Student Admission", self.parent.open_admission)
        add_btn("Attendance", self.parent.open_attendance)
        add_btn("Library", self.parent.open_library)
        add_btn("Fees", self.parent.open_fees)
        add_btn("Teachers", self.parent.open_teachers)
        add_btn("Timetable", self.parent.open_timetable)
        add_btn("Exam", self.parent.open_exam)
        add_btn("Holidays", self.parent.open_holidays)
        add_btn("Bus Services", self.parent.open_bus_services)
        add_btn("Reminders", lambda: self.parent.reminder_panel.show())
        add_btn("Leave Application", self.parent.open_leave_application)

        if "admin" in user_email.lower():
            add_btn("Leave Approval", self.open_leave_approval)
            add_btn("⚙️ Settings", self.open_settings_panel)

        # 🔹 New School API Buttons
        add_btn("📌 Register School (API)", self.register_school_via_api)
        add_btn("📌 School Details (API)", self.show_school_details_from_key)
        add_btn("📌 Load Ads (API)", self.show_school_ads)

        sidebar.addStretch()

        # Main Content Area
        self.container_layout = QVBoxLayout()
        chart_title = QLabel("📊 Stats Overview")
        chart_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        chart_title.setAlignment(Qt.AlignLeft)
        self.container_layout.addWidget(chart_title)

        admissions_by_class = self.get_admission_counts_by_class()
        labels, data = zip(*admissions_by_class.items()) if admissions_by_class else (["No Data"], [1])
        pie_canvas = self.create_pie_chart(labels, data)
        self.container_layout.addWidget(pie_canvas)

        reminder_title = QLabel("🔔 Reminders")
        reminder_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.reminder_list = QListWidget()
        self.container_layout.addWidget(reminder_title)
        self.container_layout.addWidget(self.reminder_list)

        # Combine sidebar and content
        content_area = QHBoxLayout()
        content_area.addLayout(sidebar, 1)
        content_area.addLayout(self.container_layout, 4)
        scroll_layout.addLayout(content_area)

    # ===========================
    # Functional Methods Below
    # ===========================

    def logout_user(self):
        confirm = QMessageBox.question(self, "Logout", "Are you sure you want to logout?",
                                    QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            self.parent.logout()

    def clear_container(self):
        for i in reversed(range(self.container_layout.count())):
            widget = self.container_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

    def load_page(self, page_widget):
        self.clear_container()
        self.container_layout.addWidget(page_widget)

    def open_settings_panel(self):
        self.load_page(SettingsPanel(app_ref=self.parent))

    def open_leave_approval(self):
        self.leave_approval_panel = LeaveApprovalPanel()
        self.leave_approval_panel.show()

    def create_pie_chart(self, labels, data):
        fig, ax = plt.subplots(figsize=(4, 3))
        ax.pie(data, labels=labels, autopct='%1.1f%%', startangle=140)
        ax.axis('equal')
        return FigureCanvas(fig)

    def get_admission_counts_by_class(self):
        dat_file = "admissions.dat"
        counts = {}
        if os.path.exists(dat_file):
            try:
                with open(dat_file, "rb") as f:
                    data = pickle.load(f)
                    for record in data:
                        cls = record.get("class", "Unknown")
                        counts[cls] = counts.get(cls, 0) + 1
            except Exception as e:
                print(f"Error loading admissions: {e}")
        return counts

    def update_reminders_from_data(self, reminders):
        self.reminder_list.clear()
        for r in reminders:
            status = "✅" if r["done"] else "🕑"
            item = QListWidgetItem(f"{status} {r['title']} — {r['datetime']}")
            self.reminder_list.addItem(item)

    # ===========================
    # 🔹 New School API Features
    # ===========================

    def register_school_via_api(self):
        data = {
            "name": "Ravi Sharma",
            "email": "ravi@example.com",
            "mobile": "9876543210",
            "address": "Main Street, Sector 12",
            "schoolname": "Green Valley Public School",
            "pincode": "123456",
            "state": "Uttar Pradesh",
            "district": "Lucknow"
        }
        result = SchoolAPI.generate_product_key(data)
        if "product_key" in result:
            QMessageBox.information(self, "Product Key", result["product_key"])
        else:
            QMessageBox.warning(self, "Error", result.get("error", "Unknown error"))

    def show_school_details_from_key(self):
        key, ok = QInputDialog.getText(self, "Enter Product Key", "Product Key:")
        if ok and key:
            result = SchoolAPI.get_user_details(key)
            if "name" in result:
                info = f"👤 {result['name']}\n🏫 {result['schoolname']}\n📍 {result['address']}, {result['district']}, {result['state']} - {result['pincode']}\n📧 {result['email']} | 📱 {result['mobile']}"
                QMessageBox.information(self, "School Details", info)
            else:
                QMessageBox.warning(self, "Error", result.get("error", "Invalid Key"))

    def show_school_ads(self):
        key, ok = QInputDialog.getText(self, "Enter Product Key", "Product Key:")
        if ok and key:
            result = SchoolAPI.get_ads(key)
            if "ads" in result:
                images = "\n".join(result["ads"].get("images", []))
                videos = "\n".join(result["ads"].get("videos", []))
                msg = f"🖼️ Images:\n{images}\n\n🎬 Videos:\n{videos}"
                QMessageBox.information(self, "Advertisements", msg)
            else:
                QMessageBox.warning(self, "Error", result.get("error", "Invalid Key"))

            
import requests

class SchoolAPI:
    BASE_URL = "https://webapi.codevocado.in/school-api"

    @staticmethod
    def generate_product_key(data):
        try:
            response = requests.post(
                f"{SchoolAPI.BASE_URL}/generate-key",
                json=data,
                headers={"Content-Type": "application/json"}
            )
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def get_user_details(key):
        try:
            response = requests.get(f"{SchoolAPI.BASE_URL}/get-details?key={key}")
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def get_ads(key):
        try:
            response = requests.get(f"{SchoolAPI.BASE_URL}/get-ads?key={key}")
            return response.json()
        except Exception as e:
            return {"error": str(e)}


# ✅ Use this in your PyQt functions
def register_school():
    data = {
        "name": "Ravi Sharma",
        "email": "ravi@example.com",
        "mobile": "9876543210",
        "address": "Main Street, Sector 12",
        "schoolname": "Green Valley Public School",
        "pincode": "123456",
        "state": "Uttar Pradesh",
        "district": "Lucknow"
    }

    result = SchoolAPI.generate_product_key(data)

    if "product_key" in result:
        QMessageBox.information(None, "Success", f"Product Key:\n{result['product_key']}")
    else:
        QMessageBox.warning(None, "Error", result.get("error", "Unknown error"))


def fetch_school_details(key):
    result = SchoolAPI.get_user_details(key)

    if "name" in result:
        print("School Name:", result["schoolname"])
        print("User:", result["name"])
    else:
        print("Error:", result.get("error", "Unknown error"))


def load_ads(key):
    result = SchoolAPI.get_ads(key)
    if "ads" in result:
        image_urls = result["ads"]["images"]
        video_urls = result["ads"]["videos"]
        print("Images:", image_urls)
        print("Videos:", video_urls)
        # Optional: Display in QLabel or QMediaPlayer
    else:
        print("Error:", result.get("error", "Unknown error"))


class StudentSetting(QWidget):
    def __init__(self, app_ref=None):
        super().__init__()
        self.app_ref = app_ref

        self.setStyleSheet("""
            QWidget {
                background-color: #f4f9ff;
                font-family: 'Segoe UI';
                font-size: 14px;
            }
            QLabel {
                font-weight: bold;
                font-size: 16px;
                color: #003366;
            }
            QPushButton {
                background-color: #3399ff;
                color: white;
                padding: 10px 15px;
                border: none;
                border-radius: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #007acc;
            }
            QGroupBox {
                border: 1px solid #aad4ff;
                border-radius: 6px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
                font-weight: bold;
                color: #005b99;
            }
        """)

        layout = QVBoxLayout(self)

        # 🔙 Back
        back_btn = QPushButton("⬅️ Back to Dashboard")
        back_btn.clicked.connect(self.go_back_to_dashboard)
        layout.addWidget(back_btn)

        # 🧑‍🎓 Title
        title = QLabel("🧑‍🎓 Student Settings & Help")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(20)

        # 🔧 Settings Section
        settings_group = QGroupBox("Account Actions")
        settings_layout = QVBoxLayout()

        change_pass_btn = QPushButton("🔐 Change Password")
        change_pass_btn.clicked.connect(self.change_password)
        settings_layout.addWidget(change_pass_btn)

        edit_profile_btn = QPushButton("📝 Edit Profile")
        edit_profile_btn.clicked.connect(self.edit_profile)
        settings_layout.addWidget(edit_profile_btn)

        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)

        # ❓ Help Section
        help_group = QGroupBox("Support")
        help_layout = QVBoxLayout()

        help_btn = QPushButton("❓ Contact Help Desk")
        help_btn.clicked.connect(self.open_help)
        help_layout.addWidget(help_btn)

        logout_btn = QPushButton("🚪 Logout")
        logout_btn.clicked.connect(self.confirm_logout)
        help_layout.addWidget(logout_btn)

        help_group.setLayout(help_layout)
        layout.addWidget(help_group)

        layout.addStretch()

    def go_back_to_dashboard(self):
        if self.app_ref:
            self.app_ref.goto_dashboard(self.app_ref.logged_in_user, self.app_ref.user_role)

    def confirm_logout(self):
        confirm = QMessageBox.question(
            self,
            "Logout",
            "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes and self.app_ref:
            self.app_ref.logout()

    def change_password(self):
        dialog = ChangePasswordDialog(self)
        dialog.exec_()

    def edit_profile(self):
        dialog = EditProfileDialog(self)
        dialog.exec_()

    def open_help(self):
        QMessageBox.information(
            self,
            "Help Desk",
            "📧 support@codevocado.edu.in\n📞 +91-9876543210"
        )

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
            except:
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

class SchoolApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Codevocado ERP")
        self.setGeometry(100, 100, 1200, 800)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # 🔔 Tray and reminders
        self.tray_icon = QSystemTrayIcon(QIcon("bell.png"), self)
        self.tray_icon.setToolTip("Codevocado ERP")
        self.tray_icon.show()

        self.reminder_mgr = ReminderManager()
        self.reminder_panel = ReminderPanel(self.reminder_mgr, self.tray_icon)

        self.dashboard = None
        self.theme = "light"

        # 👤 Login page as starting screen
        self.login_page = LoginPage(self)
        self.stack.addWidget(self.login_page)
        self.stack.setCurrentWidget(self.login_page)

        self.logged_in_user = None
        self.user_role = None

    # 🧭 Switch to Dashboard after login
    def goto_dashboard(self, email, role):
        self.logged_in_user = email
        self.user_role = role

        # Remove old dashboard if exists
        if self.dashboard:
            self.stack.removeWidget(self.dashboard)
            self.dashboard.deleteLater()
            self.dashboard = None

        self.dashboard = Dashboard(email, parent=self)
        self.stack.addWidget(self.dashboard)
        self.stack.setCurrentWidget(self.dashboard)

        # Update reminders on dashboard
        self.reminder_mgr.reminder_changed.connect(self.dashboard.update_reminders_from_data)

    # 🔙 Go back to Dashboard from sub-pages
    def back_to_dashboard(self):
        if self.dashboard:
            self.stack.setCurrentWidget(self.dashboard)

    # 🌗 Toggle light/dark theme
    def toggle_theme(self):
        if self.theme == "light":
            self.setStyleSheet("QWidget { background-color: #2c2c2c; color: white; }")
            self.theme = "dark"
        else:
            self.setStyleSheet("")
            self.theme = "light"

    # 🧭 Navigation methods to open pages inside dashboard
    def open_admission(self):
        self.dashboard.load_page(AdmissionForm(self))

    def open_attendance(self):
        self.dashboard.load_page(AttendanceForm(self))

    def open_library(self):
        self.dashboard.load_page(LibraryPage(self))

    def open_fees(self):
        self.dashboard.load_page(FeesPage(self))

    def open_teachers(self):
        self.dashboard.load_page(TeacherPage(self))

    def open_timetable(self):
        self.dashboard.load_page(TimetablePage(self))

    def open_exam(self):
        self.dashboard.load_page(ExamPage(self))

    def open_holidays(self):
        self.dashboard.load_page(HolidayPage(self))

    def open_bus_services(self):
        self.dashboard.load_page(BusServiceForm(self))

    def open_leave_application(self):
        self.dashboard.load_page(LeaveApplicationPanel(self))

    def open_settings_panel(self):
        settings_panel = SettingsPanel(app_ref=self)
        self.dashboard.load_page(settings_panel)

    def open_student_setting(self):
        student_setting_panel = StudentSetting(app_ref=self)
        self.dashboard.load_page(student_setting_panel)

    # 🔒 Logout and return to login page
    def logout(self):
        self.logged_in_user = None
        self.user_role = None

        # Remove dashboard if exists
        if self.dashboard:
            self.stack.removeWidget(self.dashboard)
            self.dashboard.deleteLater()
            self.dashboard = None

        # Clean up login page if re-creating
        self.stack.removeWidget(self.login_page)
        self.login_page.deleteLater()

        self.login_page = LoginPage(self)
        self.stack.addWidget(self.login_page)
        self.stack.setCurrentWidget(self.login_page)

    # 🔄 Run the application
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SchoolApp()
    window.show()
    sys.exit(app.exec_())
