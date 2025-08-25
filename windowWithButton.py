from PyQt5.QtWidgets import QApplication,QWidget,QPushButton
app=QApplication([])
window=QWidget()
window.setWindowTitle("Button Example")
button=QPushButton("Click Me",window)
button.move(100,80)
window.resize(300,200)
window.show()
app.exec_()
