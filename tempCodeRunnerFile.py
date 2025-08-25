self.graph_canvas = self.show_attendance_graph()
        layout.addWidget(self.graph_canvas)

        self.add_back_button(layout)
        self.attendance.setLayout(layout)
        self.stack.addWidget(self.attendance)

    def show_attendance_graph(self):
        present = sum(1 for entry in self.attendance_data if entry[1] == "Present")
        absent = sum(1 for entry in self.attendance_data if entry[1] == "Absent")

        fig, ax = plt.subplots()
        ax.bar(["Present", "Absent"], [present, absent], color=["green", "red"])
        ax.set_title("Attendance Overview")
        ax.set_ylabel("Number of Students")

        canvas = FigureCanvas(fig)
        canvas.setFixedHeight(300)