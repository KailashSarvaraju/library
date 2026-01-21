import tkinter as tk
from tkinter import messagebox
import csv
import mysql.connector
from PIL import Image, ImageTk

# ---------------- COLORS ----------------
COLOR_1 = "#FFF0DC"
COLOR_2 = "#000000"
COLOR_3 = "#543A14"
COLOR_4 = "#F0BB78"

# ---------------- DATABASE CONFIG ----------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "tiger",
    "database": "school"
}

# ---------------- STUDENT CSV INIT ----------------
def initialize_student_csv():
    try:
        with open("students.csv", "r"):
            pass
    except FileNotFoundError:
        with open("students.csv", "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Admission No", "Name", "Age", "DOB", "Class", "Section"])

# ---------------- TEACHER DB INIT ----------------
def initialize_teacher_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS teachers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                employee_id INT UNIQUE,
                experience INT,
                subject VARCHAR(100),
                salary FLOAT
            )
        """)
        conn.commit()
        conn.close()
    except mysql.connector.Error as err:
        print("Database Error:", err)

# ---------------- ADD STUDENT ----------------
def add_student_data(adm, name, age, dob, cls, sec):
    if not adm or not name:
        messagebox.showerror("Error", "Admission No and Name are required")
        return
    with open("students.csv", "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([adm, name, age, dob, cls, sec])
    messagebox.showinfo("Success", "Student added successfully")

# ---------------- ADD TEACHER ----------------
def add_teacher_data(name, emp_id, exp, subject, salary):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO teachers (name, employee_id, experience, subject, salary) VALUES (%s,%s,%s,%s,%s)",
            (name, emp_id, exp, subject, salary)
        )
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Teacher added successfully")
    except mysql.connector.Error as err:
        messagebox.showerror("Error", err)

# ---------------- SEARCH STUDENT ----------------
def search_student(adm):
    with open("students.csv", "r") as file:
        reader = csv.reader(file)
        next(reader)
        for row in reader:
            if row[0] == adm:
                return row
    return None

# ---------------- SEARCH TEACHER ----------------
def search_teacher(emp_id):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM teachers WHERE employee_id=%s", (emp_id,))
        result = cursor.fetchone()
        conn.close()
        return result
    except mysql.connector.Error as err:
        messagebox.showerror("Error", err)
        return None

# ---------------- STUDENT FORM ----------------
def student_form(root):
    root.title("Student Entry")
    for w in root.winfo_children():
        w.destroy()
    root.config(bg=COLOR_1)

    frame = tk.Frame(root, bg=COLOR_1)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    labels = ["Admission No", "Name", "Age", "DOB", "Class", "Section"]
    entries = []

    for i, text in enumerate(labels):
        tk.Label(frame, text=text, bg=COLOR_1, font=("Arial", 14)).grid(row=i, column=0, pady=8)
        e = tk.Entry(frame, font=("Arial", 14))
        e.grid(row=i, column=1)
        entries.append(e)

    def save():
        add_student_data(*[e.get() for e in entries])
        main_menu(root)

    tk.Button(frame, text="Save", command=save, bg="green", fg="white", width=20).grid(row=6, columnspan=2, pady=10)
    tk.Button(frame, text="Back", command=lambda: main_menu(root), bg="red", fg="white").grid(row=7, columnspan=2)

# ---------------- TEACHER FORM ----------------
def teacher_form(root):
    root.title("Teacher Entry")
    for w in root.winfo_children():
        w.destroy()
    root.config(bg=COLOR_1)

    frame = tk.Frame(root, bg=COLOR_1)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    labels = ["Name", "Employee ID", "Experience", "Subject", "Salary"]
    entries = []

    for i, text in enumerate(labels):
        tk.Label(frame, text=text, bg=COLOR_1, font=("Arial", 14)).grid(row=i, column=0, pady=8)
        e = tk.Entry(frame, font=("Arial", 14))
        e.grid(row=i, column=1)
        entries.append(e)

    def save():
        try:
            emp_id = int(entries[1].get())
            exp = int(entries[2].get())
            salary = float(entries[4].get())
        except ValueError:
            messagebox.showerror("Error", "Invalid numeric values")
            return

        add_teacher_data(entries[0].get(), emp_id, exp, entries[3].get(), salary)
        main_menu(root)

    tk.Button(frame, text="Save", command=save, bg="green", fg="white", width=20).grid(row=5, columnspan=2, pady=10)
    tk.Button(frame, text="Back", command=lambda: main_menu(root), bg="red", fg="white").grid(row=6, columnspan=2)

# ---------------- SEARCH STUDENT FORM ----------------
def search_student_form(root):
    for w in root.winfo_children():
        w.destroy()

    frame = tk.Frame(root, bg=COLOR_1)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame, text="Admission No", bg=COLOR_1).grid(row=0, column=0)
    entry = tk.Entry(frame)
    entry.grid(row=0, column=1)

    def search():
        s = search_student(entry.get())
        if s:
            messagebox.showinfo("Found", f"{s}")
        else:
            messagebox.showerror("Not Found", "Student not found")

    tk.Button(frame, text="Search", command=search).grid(row=1, columnspan=2)
    tk.Button(frame, text="Back", command=lambda: main_menu(root)).grid(row=2, columnspan=2)

# ---------------- SEARCH TEACHER FORM ----------------
def search_teacher_form(root):
    for w in root.winfo_children():
        w.destroy()

    frame = tk.Frame(root, bg=COLOR_1)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame, text="Employee ID", bg=COLOR_1).grid(row=0, column=0)
    entry = tk.Entry(frame)
    entry.grid(row=0, column=1)

    def search():
        t = search_teacher(entry.get())
        if t:
            messagebox.showinfo("Found",
                f"Name: {t[1]}\nEmployee ID: {t[2]}\nExperience: {t[3]} years\nSubject: {t[4]}\nSalary: {t[5]}"
            )
        else:
            messagebox.showerror("Not Found", "Teacher not found")

    tk.Button(frame, text="Search", command=search).grid(row=1, columnspan=2)
    tk.Button(frame, text="Back", command=lambda: main_menu(root)).grid(row=2, columnspan=2)

# ---------------- MAIN MENU ----------------
def main_menu(root=None):
    if not root:
        root = tk.Tk()

    for w in root.winfo_children():
        w.destroy()

    root.state("zoomed")
    root.config(bg=COLOR_1)
    root.title("School Management System")

    frame = tk.Frame(root, bg=COLOR_1)
    frame.pack(pady=40)

    tk.Label(frame, text="School Management System", font=("Arial", 24, "bold"), bg=COLOR_1).pack(pady=20)

    tk.Button(frame, text="Add Student", width=30, command=lambda: student_form(root)).pack(pady=5)
    tk.Button(frame, text="Add Teacher", width=30, command=lambda: teacher_form(root)).pack(pady=5)
    tk.Button(frame, text="Search Student", width=30, command=lambda: search_student_form(root)).pack(pady=5)
    tk.Button(frame, text="Search Teacher", width=30, command=lambda: search_teacher_form(root)).pack(pady=5)

    root.mainloop()

# ---------------- RUN APP ----------------
initialize_student_csv()
initialize_teacher_db()
main_menu()
