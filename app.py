from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)

# ==========================
# LOGIN PAGE
# ==========================
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("library.db", timeout=30)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (username, password)
        )

        admin = cursor.fetchone()

        conn.close()

        if admin:
            return redirect("/dashboard")

        return render_template(
            "login.html",
            error="Invalid Username or Password"
        )

    return render_template("login.html")


# ==========================
# DASHBOARD
# ==========================
@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM books WHERE status='Available'")
    available_books = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM books WHERE status='Issued'")
    issued_books = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        total_books=total_books,
        available_books=available_books,
        issued_books=issued_books,
        total_students=total_students
    )


# ==========================
# BOOKS PAGE
# ==========================
@app.route("/books")
def books():

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    conn.close()

    return render_template("books.html", books=books)


# ==========================
# ADD BOOK
# ==========================
@app.route("/addbook", methods=["GET", "POST"])
def addbook():

    if request.method == "POST":

        book_id = request.form["book_id"]
        title = request.form["title"]
        author = request.form["author"]

        try:
            conn = sqlite3.connect("library.db", timeout=30)
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO books (book_id, title, author, status) VALUES (?, ?, ?, ?)",
                (book_id, title, author, "Available")
            )

            conn.commit()

        except sqlite3.Error as e:
            print("DATABASE ERROR:", e)

        finally:
            conn.close()

        return redirect("/books")

    return render_template("add_book.html")


# ==========================
# EDIT BOOK
# ==========================
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_book(id):

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    if request.method == "POST":

        book_id = request.form["book_id"]
        title = request.form["title"]
        author = request.form["author"]

        cursor.execute(
            "UPDATE books SET book_id=?, title=?, author=? WHERE id=?",
            (book_id, title, author, id)
        )

        conn.commit()
        conn.close()

        return redirect("/books")

    cursor.execute("SELECT * FROM books WHERE id=?", (id,))
    book = cursor.fetchone()

    conn.close()

    return render_template("edit_book.html", book=book)


# ==========================
# DELETE BOOK
# ==========================
@app.route("/delete/<int:id>")
def delete_book(id):

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM books WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/books")
    # ==========================
# STUDENTS PAGE
# ==========================
@app.route("/students")
def students():

    conn = sqlite3.connect("library.db",timeout=30)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()

    return render_template("students.html", students=students)


# ==========================
# ADD STUDENT
# ==========================
@app.route("/addstudent", methods=["GET", "POST"])
def addstudent():

    if request.method == "POST":

        student_id = request.form["student_id"]
        name = request.form["name"]
        department = request.form["department"]
        year = request.form["year"]

        conn = sqlite3.connect("library.db", timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students
            (student_id, name, department, year)
            VALUES (?, ?, ?, ?)
        """, (
            student_id,
            name,
            department,
            year
        ))

        conn.commit()
        conn.close()

        return redirect("/students")

    return render_template("add_student.html")


# ==========================
# EDIT STUDENT
# ==========================
@app.route("/editstudent/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    if request.method == "POST":

        student_id = request.form["student_id"]
        name = request.form["name"]
        department = request.form["department"]
        year = request.form["year"]

        cursor.execute("""
            UPDATE students
            SET student_id=?, name=?, department=?, year=?
            WHERE id=?
        """, (
            student_id,
            name,
            department,
            year,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/students")

    cursor.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cursor.fetchone()

    conn.close()

    return render_template("edit_student.html", student=student)


# ==========================
# DELETE STUDENT
# ==========================
@app.route("/deletestudent/<int:id>")
def delete_student(id):

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/students")


# ==========================
# ISSUE BOOK
# ==========================
@app.route("/issue", methods=["GET", "POST"])
def issue():

    if request.method == "POST":

        student_id = request.form["student_id"]
        book_id = request.form["book_id"]

        conn = sqlite3.connect("library.db", timeout=30)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM books WHERE book_id=?",
            (book_id,)
        )

        book = cursor.fetchone()

        if book is None:
            conn.close()
            return "Book not found."

        if book[4] == "Issued":
            conn.close()
            return "Book is already issued."

        cursor.execute(
            "UPDATE books SET status='Issued' WHERE book_id=?",
            (book_id,)
        )

        today = datetime.now()
        issue_date = today.strftime("%d-%m-%Y")
        due_date = (today + timedelta(days=15)).strftime("%d-%m-%Y")

        cursor.execute("""
            INSERT INTO issue_history
            (student_id, book_id, issue_date, due_date, return_date, fine)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            student_id,
            book_id,
            issue_date,
            due_date,
            "Not Returned",
            0
        ))

        conn.commit()
        conn.close()

        return redirect("/books")

    return render_template("issue_book.html")


# ==========================
# RETURN BOOK
# ==========================
@app.route("/return", methods=["GET", "POST"])
def return_book():

    if request.method == "POST":

        book_id = request.form["book_id"]

        conn = sqlite3.connect("library.db", timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT due_date
            FROM issue_history
            WHERE book_id=? AND return_date='Not Returned'
        """, (book_id,))

        data = cursor.fetchone()

        if data is None:
            conn.close()
            return "Book record not found."

        due_date = datetime.strptime(data[0], "%d-%m-%Y")
        today = datetime.now()

        late_days = (today - due_date).days

        if late_days > 0:
            fine = late_days * 5
        else:
            fine = 0

        return_date = today.strftime("%d-%m-%Y")

        cursor.execute("""
            UPDATE issue_history
            SET return_date=?, fine=?
            WHERE book_id=? AND return_date='Not Returned'
        """, (
            return_date,
            fine,
            book_id
        ))

        cursor.execute("""
            UPDATE books
            SET status='Available'
            WHERE book_id=?
        """, (book_id,))

        conn.commit()
        conn.close()

        return redirect("/history")

    return render_template("return_book.html")
    # ==========================
# SEARCH BOOKS
# ==========================
@app.route("/search", methods=["GET", "POST"])
def search():

    books = []

    if request.method == "POST":

        keyword = request.form["keyword"]

        conn = sqlite3.connect("library.db", timeout=30)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM books
            WHERE book_id LIKE ?
               OR title LIKE ?
               OR author LIKE ?
        """, (
            "%" + keyword + "%",
            "%" + keyword + "%",
            "%" + keyword + "%"
        ))

        books = cursor.fetchall()

        conn.close()

    return render_template("search.html", books=books)


# ==========================
# ISSUE HISTORY
# ==========================
@app.route("/history")
def history():

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM issue_history
        ORDER BY id DESC
    """)

    history = cursor.fetchall()

    conn.close()

    return render_template("history.html", history=history)


# ==========================
# FINE MANAGEMENT
# ==========================
@app.route("/fine")
def fine():

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id,
               student_id,
               book_id,
               issue_date,
               due_date,
               return_date,
               fine,
               paid_status
        FROM issue_history
        ORDER BY id DESC
    """)

    fines = cursor.fetchall()

    conn.close()

    return render_template("fine.html", fines=fines)


# ==========================
# PAY FINE
# ==========================
@app.route("/payfine/<int:id>")
def payfine(id):

    conn = sqlite3.connect("library.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE issue_history
        SET paid_status='Paid'
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/fine")
    # ==========================
# FORGOT PASSWORD
# ==========================
@app.route("/forgot", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        username = request.form["username"]
        new_password = request.form["new_password"]

        conn = sqlite3.connect("library.db", timeout=30)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admin WHERE username=?",
            (username,)
        )

        user = cursor.fetchone()

        if user:

            cursor.execute(
                "UPDATE admin SET password=? WHERE username=?",
                (new_password, username)
            )

            conn.commit()
            conn.close()

            return render_template(
                "forgot_password.html",
                success="Password updated successfully!"
            )

        conn.close()

        return render_template(
            "forgot_password.html",
            error="Username not found!"
        )

    return render_template("forgot_password.html")


# ==========================
# SIGN UP
# ==========================
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return render_template(
                "signup.html",
                error="Passwords do not match!"
            )

        conn = sqlite3.connect("library.db", timeout=30)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admin WHERE username=?",
            (username,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            return render_template(
                "signup.html",
                error="Username already exists!"
            )

        cursor.execute(
            "INSERT INTO admin(username, password) VALUES (?, ?)",
            (username, password)
        )

        conn.commit()
        conn.close()

        return render_template(
            "signup.html",
            success="Account created successfully! Please login."
        )

    return render_template("signup.html")


# ==========================
# LOGOUT
# ==========================
@app.route("/logout")
def logout():

    return redirect("/")


# ==========================
# RUN APPLICATION
# ==========================
if __name__ == "__main__":
    app.run(debug=True)