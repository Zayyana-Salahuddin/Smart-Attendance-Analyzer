import tkinter as tk
from tkinter import ttk, messagebox
import os

class StudentManagementGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎓 Smart Attendance Analyzer with Performance Insights")
        self.root.geometry("1200x650")
        self.root.configure(bg="#1e272e")

        # Dictionary to store student data
        # Key: Roll No
        self.students = {}

        # --- Top Header ---
        header_frame = tk.Frame(self.root, bg="#485460", pady=15)
        header_frame.pack(fill=tk.X)
        
        tk.Label(header_frame, text="🎓 Smart Attendance Analyzer with Performance Insights", 
                 font=("Segoe UI", 22, "bold"), bg="#485460", fg="#0fbcf9").pack()

        # --- Main Content Area ---
        main_frame = tk.Frame(self.root, bg="#1e272e")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Left Frame for Buttons
        left_frame = tk.Frame(main_frame, bg="#1e272e")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))

        # Right Frame for Output Display (Treeview)
        right_frame = tk.Frame(main_frame, bg="#d2dae2", bd=2, relief=tk.RIDGE)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Treeview for displaying records in a table format
        columns = ("Roll No", "Name", "Email", "English", "Math", "Physics", "Chemistry", "Computer", "Total", "Average", "Grade", "Attendance", "Status")
        self.tree = ttk.Treeview(right_frame, columns=columns, show="headings")
        
        # Define headings
        for col in columns:
            self.tree.heading(col, text=col if col != "Attendance" else "Att(%)")

        # Define columns
        self.tree.column("Roll No", width=80, anchor=tk.CENTER)
        self.tree.column("Name", width=110)
        self.tree.column("Email", width=140)
        self.tree.column("English", width=55, anchor=tk.CENTER)
        self.tree.column("Math", width=55, anchor=tk.CENTER)
        self.tree.column("Physics", width=55, anchor=tk.CENTER)
        self.tree.column("Chemistry", width=65, anchor=tk.CENTER)
        self.tree.column("Computer", width=65, anchor=tk.CENTER)
        self.tree.column("Total", width=50, anchor=tk.CENTER)
        self.tree.column("Average", width=55, anchor=tk.CENTER)
        self.tree.column("Grade", width=60, anchor=tk.CENTER)
        self.tree.column("Attendance", width=55, anchor=tk.CENTER)
        self.tree.column("Status", width=80, anchor=tk.CENTER)

        # Add scrollbar to Treeview
        scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # --- Style Treeview ---
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#f1f2f6", foreground="black", rowheight=25, fieldbackground="#f1f2f6")
        style.map("Treeview", background=[("selected", "#3742fa")])

        # --- Buttons ---
        btn_font = ("Segoe UI", 11, "bold")
        
        buttons = [
            ("➕ Add Student", "#05c46b", self.open_add_window),
            ("🔄 Update Student", "#ffa801", self.open_update_window),
            ("🗑️ Delete Student", "#ff3f34", self.delete_student),
            ("📋 View All", "#0fb9b1", self.show_students),
            ("📊 Perf. Graph", "#e056fd", self.show_graph),
            ("📈 Class Stats", "#f368e0", self.show_class_stats),
            ("💾 Save to File", "#3c40c6", self.save_to_file),
            ("📂 Load from File", "#575fcf", self.load_from_file),
            ("❌ Exit", "#808e9b", self.root.quit)
        ]

        for text, color, cmd in buttons:
            btn = tk.Button(left_frame, text=text, font=btn_font, bg=color, fg="white", 
                            width=18, pady=6, command=cmd, cursor="hand2", relief=tk.FLAT)
            btn.pack(pady=4)

        self.refresh_treeview()

    def check_grade(self, percentage):
        if percentage >= 80: return "A 🌟"
        elif percentage >= 70: return "B ⭐"
        elif percentage >= 60: return "C 📘"
        elif percentage >= 50: return "D 📙"
        else: return "Fail ❌"

    def refresh_treeview(self):
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Insert all students
        for roll_no, data in self.students.items():
            att = data.get('attendance', 0.0)
            status = data.get('status', 'Unsafe ⚠️')
            avg = data.get('average', data.get('total', 0) / 5)
            
            self.tree.insert("", tk.END, values=(
                roll_no,
                data['name'], 
                data['email'], 
                data['marks'][0], data['marks'][1], data['marks'][2], data['marks'][3], data['marks'][4], 
                data['total'], 
                f"{avg:.1f}",
                data['grade'],
                f"{att}%",
                status
            ))

    def open_add_window(self):
        self.open_student_form_window("Add Student", self.save_new_student)

    def open_update_window(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student from the list to update!")
            return
        
        item = self.tree.item(selected[0])
        roll_no = str(item['values'][0]) # Roll No is now the unique identifier (column 0)
        student_data = self.students.get(roll_no)
        
        if not student_data:
            messagebox.showerror("Error", "Student data not found!")
            return
            
        self.open_student_form_window("Update Student", self.save_updated_student, student_data)

    def open_student_form_window(self, title, command, existing_data=None):
        form_win = tk.Toplevel(self.root)
        form_win.title(title)
        form_win.geometry("450x600")
        form_win.configure(bg="#2C3E50")
        form_win.grab_set()

        tk.Label(form_win, text=title, font=("Segoe UI", 16, "bold"), bg="#2C3E50", fg="#f1c40f").pack(pady=10)

        frame = tk.Frame(form_win, bg="#2C3E50")
        frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        labels = ["Roll No:", "Name:", "Email:", "English:", "Math:", "Physics:", "Chemistry:", "Computer:", "Attendance (%):"]
        entries = []

        for i, text in enumerate(labels):
            tk.Label(frame, text=text, bg="#2C3E50", fg="white", font=("Segoe UI", 11)).grid(row=i, column=0, pady=6, sticky="e")
            entry = tk.Entry(frame, width=25, font=("Segoe UI", 11))
            entry.grid(row=i, column=1, pady=6, padx=10)
            entries.append(entry)

        # Pre-fill data if updating
        if existing_data:
            entries[0].insert(0, existing_data.get('roll_no', ''))
            entries[0].config(state="disabled") # Prevent roll_no modification once set
            entries[1].insert(0, existing_data['name'])
            entries[2].insert(0, existing_data['email'])
            for i in range(5):
                entries[3+i].insert(0, existing_data['marks'][i])
            entries[8].insert(0, existing_data.get('attendance', 0.0))

        def on_submit():
            roll_no = entries[0].get().strip()
            name = entries[1].get().strip()
            email = entries[2].get().strip()
            
            if not roll_no or not name or not email:
                messagebox.showerror("Error", "Roll No, Name, and Email are required!", parent=form_win)
                return
            
            marks = []
            try:
                for i in range(5):
                    m = int(entries[3+i].get().strip())
                    if m < 0 or m > 100:
                        raise ValueError("Marks must be between 0 and 100.")
                    marks.append(m)
            except ValueError:
                messagebox.showerror("Error", "Please enter valid integer marks (0-100) for all subjects!", parent=form_win)
                return

            try:
                attendance = float(entries[8].get().strip())
                if attendance < 0 or attendance > 100:
                    raise ValueError("Attendance must be between 0 and 100.")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid attendance percentage (0-100)!", parent=form_win)
                return

            command(roll_no, name, email, marks, attendance, form_win)

        submit_btn = tk.Button(form_win, text="Save Data", font=("Segoe UI", 12, "bold"), bg="#27ae60", fg="white", 
                               command=on_submit, width=15, cursor="hand2")
        submit_btn.pack(pady=10)

    def save_new_student(self, roll_no, name, email, marks, attendance, window):
        if roll_no in self.students:
            messagebox.showerror("Error", f"A student with Roll No '{roll_no}' already exists!", parent=window)
            return
            
        self.save_student_data(roll_no, name, email, marks, attendance)
        messagebox.showinfo("Success", f"Student '{name}' added successfully!", parent=window)
        window.destroy()
        self.refresh_treeview()

    def save_updated_student(self, roll_no, name, email, marks, attendance, window):
        self.save_student_data(roll_no, name, email, marks, attendance)
        messagebox.showinfo("Success", f"Student '{name}' updated successfully!", parent=window)
        window.destroy()
        self.refresh_treeview()

    def save_student_data(self, roll_no, name, email, marks, attendance):
        total = sum(marks)
        average = total / 5
        grade = self.check_grade(average)
        status = "Safe ✅" if attendance >= 85 else "Unsafe ⚠️"
        
        self.students[roll_no] = {
            "roll_no": roll_no,
            "name": name,
            "email": email,
            "marks": marks,
            "total": total,
            "average": average,
            "grade": grade,
            "attendance": attendance,
            "status": status
        }

    def delete_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student from the list to delete!")
            return
            
        item = self.tree.item(selected[0])
        roll_no = str(item['values'][0])
        name = item['values'][1]
        
        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete student '{name}' (Roll No: {roll_no})?")
        if confirm:
            if roll_no in self.students:
                del self.students[roll_no]
            self.refresh_treeview()
            messagebox.showinfo("Success", f"Student '{name}' deleted successfully!")

    def show_students(self):
        if not self.students:
            messagebox.showinfo("Info", "No students found. Please add a student first.")
            return
        self.refresh_treeview()

    def show_graph(self):
        if not self.students:
            messagebox.showwarning("Warning", "No students data available to show graph!")
            return
            
        student_names = [data['name'] for data in self.students.values()]
        total_marks = [data['total'] for data in self.students.values()]
        
        num_students = len(student_names)
        
        graph_win = tk.Toplevel(self.root)
        graph_win.title("Overall Class Performance Graph")
        
        bar_width = 50
        spacing = 30
        start_x = 50
        canvas_width = max(600, start_x * 2 + num_students * (bar_width + spacing))
        
        graph_win.geometry(f"{min(canvas_width + 40, 900)}x450")
        graph_win.configure(bg="#2C3E50")
        graph_win.grab_set() 
        
        tk.Label(graph_win, text="📊 Overall Class Performance (Total Marks)", font=("Segoe UI", 16, "bold"), bg="#2C3E50", fg="#f1c40f").pack(pady=10)
        
        frame = tk.Frame(graph_win, bg="#2C3E50")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(frame, width=canvas_width-40, height=300, bg="#ecf0f1", highlightthickness=0, scrollregion=(0,0,canvas_width,300))
        
        if canvas_width > 860:
            hbar = tk.Scrollbar(frame, orient=tk.HORIZONTAL, command=canvas.xview)
            hbar.pack(side=tk.BOTTOM, fill=tk.X)
            canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            canvas.config(xscrollcommand=hbar.set)
        else:
            canvas.pack(pady=10)
        
        # Draw axes
        canvas.create_line(50, 250, canvas_width-20, 250, width=2) # X axis
        canvas.create_line(50, 20, 50, 250, width=2)   # Y axis
        
        # Y-axis labels (0 to 500 marks)
        for i in range(0, 501, 100):
            y = 250 - (i * (200/500)) # Scale: 500 marks = 200 pixels -> 1 mark = 0.4 pixels
            canvas.create_text(30, y, text=str(i), font=("Segoe UI", 9))
            canvas.create_line(45, y, 50, y, width=1)
            
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f1c40f', '#9b59b6', '#e67e22', '#1abc9c', '#95a5a6']
        
        for i, (name, mark) in enumerate(zip(student_names, total_marks)):
            x0 = start_x + i * (bar_width + spacing) + 20
            y0 = 250 - (mark * 0.4)
            x1 = x0 + bar_width
            y1 = 250
            
            color = colors[i % len(colors)]
            canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="#2c3e50")
            
            # Name label
            display_name = name[:8] + ".." if len(name) > 10 else name
            canvas.create_text(x0 + bar_width/2, 265, text=display_name, font=("Segoe UI", 9, "bold"))
            
            # Mark label on top of bar
            canvas.create_text(x0 + bar_width/2, y0 - 10, text=str(mark), font=("Segoe UI", 10, "bold"), fill="#2c3e50")

    def show_class_stats(self):
        if not self.students:
            messagebox.showwarning("Warning", "No students data available to calculate statistics!")
            return
            
        total_marks_list = [data['total'] for data in self.students.values()]
        
        max_total = max(total_marks_list)
        min_total = min(total_marks_list)
        overall_avg = sum(total_marks_list) / len(total_marks_list)
        
        # Find students with max and min
        max_students = [data['name'] for data in self.students.values() if data['total'] == max_total]
        min_students = [data['name'] for data in self.students.values() if data['total'] == min_total]
        
        stats_msg = f"📊 --- OVERALL CLASS STATISTICS ---\n\n"
        stats_msg += f"Total Students: {len(self.students)}\n\n"
        stats_msg += f"🏆 Highest Total Marks: {max_total}/500\n"
        stats_msg += f"   Scored by: {', '.join(max_students)}\n\n"
        stats_msg += f"⚠️ Lowest Total Marks: {min_total}/500\n"
        stats_msg += f"   Scored by: {', '.join(min_students)}\n\n"
        stats_msg += f"📈 Class Average Total: {overall_avg:.2f}/500\n"
        stats_msg += f"🎯 Class Average Percentage: {(overall_avg/5):.2f}%"
        
        messagebox.showinfo("Class Statistics", stats_msg)

    def save_to_file(self):
        if not self.students:
            messagebox.showwarning("Warning", "No data to save!")
            return

        try:
            with open("students_data.txt", "w", encoding="utf-8") as f:
                for roll_no, data in self.students.items():
                    marks_str = ",".join(map(str, data['marks']))
                    f.write(f"{roll_no}|{data['name']}|{data['email']}|{marks_str}|{data['attendance']}\n")
            messagebox.showinfo("Success", "Data saved to 'students_data.txt' successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save file: {e}")

    def load_from_file(self):
        if not os.path.exists("students_data.txt"):
            messagebox.showerror("Error", "File 'students_data.txt' not found!")
            return

        try:
            with open("students_data.txt", "r", encoding="utf-8") as f:
                self.students.clear()
                for line in f:
                    if line.strip():
                        parts = line.strip().split("|")
                        # Handle backward compatibility: 
                        # New format: roll_no|name|email|marks_str|attendance
                        # Old format: name|email|marks_str|attendance
                        
                        if len(parts) >= 3:
                            if "," in parts[2]: # This means it's the old format (parts[2] is marks_str)
                                name = parts[0]
                                email = parts[1]
                                marks = list(map(int, parts[2].split(",")))
                                attendance = float(parts[3]) if len(parts) > 3 else 0.0
                                roll_no = f"TEMP-{len(self.students) + 1}"
                            else: # New format
                                roll_no = parts[0]
                                name = parts[1]
                                email = parts[2]
                                marks = list(map(int, parts[3].split(",")))
                                attendance = float(parts[4]) if len(parts) > 4 else 0.0
                                
                            self.save_student_data(roll_no, name, email, marks, attendance)
            
            self.refresh_treeview()
            messagebox.showinfo("Success", "Data loaded successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Error loading file: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementGUI(root)
    root.mainloop()
