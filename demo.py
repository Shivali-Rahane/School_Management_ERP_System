# demo.py

import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout

class DemoApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt5 Demo")
        self.setGeometry(100, 100, 300, 200)
        self.initUI()

    def initUI(self):
        # Create a label
        self.label = QLabel("Hello, welcome to PyQt5!", self)

        # Create a button
        self.button = QPushButton("Click Me", self)
        self.button.clicked.connect(self.on_button_click)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.button)
        self.setLayout(layout)

    def on_button_click(self):
        self.label.setText("You clicked the button!")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DemoApp()
    window.show()
    sys.exit(app.exec_())
