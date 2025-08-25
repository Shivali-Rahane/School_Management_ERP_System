from PyQt5.QtWidgets import QApplication,QWidget,QPushButton,QMessageBox
def show_message():
    QMessageBox.information(window,"Hello","You clicked the button !")
app=QApplication([])
window=QWidget()
window.setWindowTitle("Button Action")
button=QPushButton("Click Me",window)
button.clicked.connect(show_message)
button.move(100,80)
window.resize(300,200)
window.show()
app.exec_()