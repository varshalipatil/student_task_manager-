from flask import Flask, request, render_template, redirect, session
from db_config import get_database_connection

app = Flask(__name__)
app.secret_key = "student-task-manager-secret-key"


# Dashboard (Home Page)
@app.route('/')
def home():
    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor()

    # Total Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total Tasks
    cursor.execute("SELECT COUNT(*) FROM tasks")
    total_tasks = cursor.fetchone()[0]

    # Total Attendance Records
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance = cursor.fetchone()[0]

    # Total Task Assignments
    cursor.execute("SELECT COUNT(*) FROM student_tasks")
    total_assignments = cursor.fetchone()[0]

    # Close database connection
    cursor.close()
    connection.close()

    # Load dashboard page
    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )


@app.route("/add_student", methods=["GET", "POST"], strict_slashes=False)
def add_student():
    if request.method == "POST":
        first_name = request.form["first_name"]
        last_name = request.form["last_name"]
        gender = request.form["gender"]
        mobile_number = request.form["mobile_number"]
        email = request.form["email"]
        course_name = request.form["course_name"]

        connection = get_database_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO students
                    (first_name, last_name, gender, mobile_number, email, course_name)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    first_name,
                    last_name,
                    gender,
                    mobile_number,
                    email,
                    course_name,
                ),
            )
            connection.commit()
        finally:
            cursor.close()
            connection.close()

        return redirect("/students")

    return render_template("add_student.html")


@app.route("/students", strict_slashes=False)
def all_students():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM students ORDER BY student_id")
        students = cursor.fetchall()
    finally:
        cursor.close()
        connection.close()

    return render_template("students.html", students=students)


@app.route("/edit_student", methods=["GET", "POST"])
def edit_student():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":
            student_id = request.form["student_id"]

            cursor.execute(
                """
                UPDATE students
                SET first_name = %s,
                    last_name = %s,
                    gender = %s,
                    mobile_number = %s,
                    email = %s,
                    course_name = %s
                WHERE student_id = %s
                """,
                (
                    request.form["first_name"],
                    request.form["last_name"],
                    request.form["gender"],
                    request.form["mobile_number"],
                    request.form["email"],
                    request.form["course_name"],
                    student_id,
                ),
            )
            connection.commit()
            return redirect("/students")

        student_id = request.args.get("student_id")
        selected_student = None

        if student_id:
            cursor.execute(
                "SELECT * FROM students WHERE student_id = %s",
                (student_id,),
            )
            selected_student = cursor.fetchone()

        cursor.execute("SELECT * FROM students ORDER BY student_id")
        students = cursor.fetchall()

        return render_template(
            "edit_student.html",
            students=students,
            student=selected_student,
        )
    finally:
        cursor.close()
        connection.close()


@app.route("/delete_student/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM students WHERE student_id = %s",
            (student_id,),
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()

    return redirect("/students")


@app.route("/attendance", methods=["GET", "POST"])
def mark_attendance():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":
            student_id = request.form["student_id"]
            attendance_date = request.form["attendance_date"]
            attendance_status = request.form["attendance_status"]
            remarks = request.form.get("remarks", "").strip()

            cursor.execute(
                """
                INSERT INTO attendance
                    (student_id, attendance_date, attendance_status, remarks)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    student_id,
                    attendance_date,
                    attendance_status,
                    remarks,
                ),
            )
            connection.commit()
            return redirect("/attendance")

        cursor.execute(
            "SELECT * FROM students ORDER BY first_name ASC"
        )
        student_list = cursor.fetchall()

        return render_template("attendance.html", students=student_list)
    finally:
        cursor.close()
        connection.close()


@app.route("/attendance_report")
def attendance_report():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                attendance.attendance_id,
                attendance.attendance_date,
                attendance.attendance_status,
                attendance.remarks,
                students.first_name,
                students.last_name,
                students.course_name
            FROM attendance
            INNER JOIN students
                ON attendance.student_id = students.student_id
            ORDER BY attendance.attendance_id DESC
            """
        )
        attendance_list = cursor.fetchall()

        return render_template(
            "attendance_report.html",
            attendance_records=attendance_list,
        )
    finally:
        cursor.close()
        connection.close()


@app.route("/add_task", methods=["GET", "POST"])
def add_task():
    if request.method == "POST":
        task_name = request.form["task_name"]
        task_description = request.form["task_description"]
        due_date = request.form["due_date"]
        maximum_marks = request.form["maximum_marks"]

        connection = get_database_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO tasks
                    (task_name, task_description, due_date, maximum_marks)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    task_name,
                    task_description,
                    due_date,
                    maximum_marks,
                ),
            )
            connection.commit()
        finally:
            cursor.close()
            connection.close()

        return redirect("/tasks")

    return render_template("add_task.html")


@app.route("/tasks")
def tasks():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM tasks
            ORDER BY task_id DESC
            """
        )
        task_list = cursor.fetchall()

        return render_template("tasks.html", tasks=task_list)
    finally:
        cursor.close()
        connection.close()


@app.route("/assign_task", methods=["GET", "POST"])
def assign_task():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == "POST":
            student_id = request.form["student_id"]
            task_id = request.form["task_id"]
            submission_status = request.form["submission_status"]
            marks_obtained = request.form.get("marks_obtained") or None
            remarks = request.form.get("remarks", "").strip()

            cursor.execute(
                """
                INSERT INTO student_tasks
                    (
                        student_id,
                        task_id,
                        submission_status,
                        marks_obtained,
                        submission_date,
                        remarks
                    )
                VALUES (%s, %s, %s, %s, CURDATE(), %s)
                """,
                (
                    student_id,
                    task_id,
                    submission_status,
                    marks_obtained,
                    remarks,
                ),
            )
            connection.commit()
            return redirect("/student_tasks")

        cursor.execute(
            """
            SELECT student_id, first_name, last_name
            FROM students
            ORDER BY first_name ASC
            """
        )
        student_list = cursor.fetchall()

        cursor.execute(
            """
            SELECT task_id, task_name
            FROM tasks
            ORDER BY task_name ASC
            """
        )
        task_list = cursor.fetchall()

        return render_template(
            "assign_task.html",
            students=student_list,
            tasks=task_list,
        )
    finally:
        cursor.close()
        connection.close()


@app.route("/student_tasks")
def student_tasks():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                student_tasks.student_task_id,
                student_tasks.submission_status,
                student_tasks.marks_obtained,
                student_tasks.submission_date,
                student_tasks.remarks,
                students.first_name,
                students.last_name,
                tasks.task_name,
                tasks.maximum_marks
            FROM student_tasks
            INNER JOIN students
                ON student_tasks.student_id = students.student_id
            INNER JOIN tasks
                ON student_tasks.task_id = tasks.task_id
            ORDER BY student_tasks.student_task_id DESC
            """
        )
        task_records = cursor.fetchall()

        return render_template(
            "student_tasks.html",
            task_records=task_records,
        )
    finally:
        cursor.close()
        connection.close()


@app.route("/attendance_summary")
def attendance_summary():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                attendance.attendance_date,
                COUNT(attendance.attendance_id) AS total_records,
                SUM(
                    CASE
                        WHEN attendance.attendance_status = 'Present' THEN 1
                        ELSE 0
                    END
                ) AS total_present,
                SUM(
                    CASE
                        WHEN attendance.attendance_status = 'Absent' THEN 1
                        ELSE 0
                    END
                ) AS total_absent,
                SUM(
                    CASE
                        WHEN attendance.attendance_status = 'Leave' THEN 1
                        ELSE 0
                    END
                ) AS total_leave
            FROM attendance
            GROUP BY attendance.attendance_date
            ORDER BY attendance.attendance_date DESC
            """
        )
        attendance_summary_records = cursor.fetchall()

        return render_template(
            "attendance_summary.html",
            summary_records=attendance_summary_records,
        )
    finally:
        cursor.close()
        connection.close()


#Studennt Performance Report
@app.route("/performance_report")
def performance_report():
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                students.student_id,
                students.first_name,
                students.last_name,
                students.course_name,
                COUNT(student_tasks.student_task_id) AS total_tasks,
                COALESCE(SUM(student_tasks.marks_obtained), 0) AS total_marks,
                AVG(student_tasks.marks_obtained) AS average_marks,
                SUM(
                    CASE
                        WHEN student_tasks.submission_status = 'Submitted' THEN 1
                        ELSE 0
                    END
                ) AS submitted_tasks
            FROM students
            LEFT JOIN student_tasks
                ON students.student_id = student_tasks.student_id
            GROUP BY
                students.student_id,
                students.first_name,
                students.last_name,
                students.course_name
            ORDER BY students.student_id
        """

        cursor.execute(query)
        performance_records = cursor.fetchall()

        return render_template(
            "performance_report.html",
            performance_records=performance_records,
        )
    finally:
        cursor.close()
        connection.close()


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        connection = get_database_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                SELECT *
                FROM users
                WHERE username = %s AND password = %s
            """
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
        finally:
            cursor.close()
            connection.close()

        if user:
            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            return redirect("/")

        return render_template(
            "login.html",
            error="Invalid Username or Password",
        )

    return render_template("login.html", error=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)