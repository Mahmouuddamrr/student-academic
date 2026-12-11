import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

DB_PATH = Path(__file__).with_name("student_academy.db")

root = tk.Tk()
root.title("Student Academy - Database Viewer")
root.geometry("1150x650")
root.configure(bg="#1b2430")

title = tk.Label(
    root,
    text="STUDENT ACADEMY DATABASE",
    font=("Arial", 20, "bold"),
    bg="#1b2430",
    fg="white"
)
title.pack(pady=15)

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=15, pady=10)


def create_table(tab_name, columns):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text=tab_name)

    tree = ttk.Treeview(
        frame,
        columns=columns,
        show="headings"
    )

    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=180, anchor="center")

    vertical_scroll = ttk.Scrollbar(
        frame,
        orient="vertical",
        command=tree.yview
    )

    horizontal_scroll = ttk.Scrollbar(
        frame,
        orient="horizontal",
        command=tree.xview
    )

    tree.configure(
        yscrollcommand=vertical_scroll.set,
        xscrollcommand=horizontal_scroll.set
    )

    tree.grid(row=0, column=0, sticky="nsew")
    vertical_scroll.grid(row=0, column=1, sticky="ns")
    horizontal_scroll.grid(row=1, column=0, sticky="ew")

    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    # Mouse wheel scrolling
    def mouse_scroll(event):
        tree.yview_scroll(
            int(-event.delta / 120),
            "units"
        )
        return "break"

    tree.bind("<MouseWheel>", mouse_scroll)

    return tree


students_tree = create_table(
    "Students",
    ("ID", "Student Code", "Full Name", "Email", "Phone")
)

courses_tree = create_table(
    "Courses",
    ("Course ID", "Course Name", "Credit Hours")
)

enrollments_tree = create_table(
    "Student Courses",
    (
        "ID", "Student ID", "Student Code",
        "Full Name", "Course ID", "Course Name",
        "Credit Hours", "Grade"
    )
)


def refresh_data(schedule_next=True):
    try:
        connection = sqlite3.connect(DB_PATH)
        cursor = connection.cursor()

        trees = (
            students_tree,
            courses_tree,
            enrollments_tree
        )

        # Save current scroll positions
        positions = {
            tree: tree.yview()[0]
            for tree in trees
        }

        for tree in trees:
            tree.delete(*tree.get_children())

        cursor.execute("""
            SELECT id, student_code, full_name, email, phone
            FROM students
            ORDER BY id
        """)

        for row in cursor.fetchall():
            students_tree.insert("", "end", values=row)

        cursor.execute("""
            SELECT id, course_name, credit_hours
            FROM courses
            ORDER BY id
        """)

        for row in cursor.fetchall():
            courses_tree.insert("", "end", values=row)

        cursor.execute("""
            SELECT
                sc.id,
                s.id,
                s.student_code,
                s.full_name,
                c.id,
                c.course_name,
                c.credit_hours,
                sc.grade
            FROM student_courses sc
            JOIN students s ON sc.student_id = s.id
            JOIN courses c ON sc.course_id = c.id
            ORDER BY sc.id
        """)

        for row in cursor.fetchall():
            enrollments_tree.insert("", "end", values=row)

        connection.close()

        # Restore previous scroll positions
        for tree in trees:
            tree.yview_moveto(positions[tree])

        status_label.config(
            text="Database Connected | Data Updated"
        )

    except Exception as error:
        status_label.config(text="Database Error")
        messagebox.showerror(
            "Database Error",
            str(error)
        )

    # Schedule only one automatic refresh
    if schedule_next:
        root.after(5000, refresh_data)


status_label = tk.Label(
    root,
    text="Connecting...",
    font=("Arial", 11),
    bg="#1b2430",
    fg="#00d68f"
)
status_label.pack(pady=10)

refresh_button = ttk.Button(
    root,
    text="Refresh Now",
    command=lambda: refresh_data(schedule_next=False)
)
refresh_button.pack(pady=5)

refresh_data()

root.mainloop()