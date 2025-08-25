from PyQt5.QtWidgets import QApplication, QWidget

app = QApplication([])
window = QWidget()
window.setWindowTitle("My First PyQt App")
window.resize(300, 200)
window.show()
app.exec_()
