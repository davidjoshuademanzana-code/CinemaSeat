from flask import Flask, render_template, session, redirect, url_for, flash, request
import sqlite3
import hashlib
import string
import random
from functools import wraps 

from datetime import datetime, date

def calculate_age(birthdate_str):
    birthdate = datetime.strptime(birthdate_str, "%Y-%m-%d").date()
    today = date.today()

    age = today.year - birthdate.year - (
        (today.month, today.day) < (birthdate.month, birthdate.day)
    )

    return age

app = Flask(__name__)
app.secret_key = "cinemaseat-secret-2026"

DATABASE = "cinemaseat.db"

ADMIN_EMAILS = ["admin@gmail.com"]

def is_admin():
    return session.get("role") == "admin"


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not is_admin():
            flash("Admin access only.", "error")
            return redirect(url_for("home"))
        return f(*args, **kwargs)
    return wrapper


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    return hashlib.sha256(password.encode()).hexdigest() == hashed

@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("home"))
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        email = request.form["email"].strip()
        password = request.form["password"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id, full_name, password_pass
            FROM users
            WHERE email = ?
        """, (email,))

        user = cursor.fetchone()
        conn.close()

        if user and password == user["password_pass"]:

            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            session["role"] = "user"

            return redirect(url_for("choose_format"))

        flash("Invalid email or password", "error")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form["full_name"]
        email = request.form["email"]
        password = request.form["password"]
        birthdate = request.form["birthdate"]

        age = calculate_age(birthdate)

        if age < 18:
            flash("You must be 18+ to register and use this site")
            return redirect(url_for("register"))

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users (full_name, email, password_pass, birthdate, age)
            VALUES (?, ?, ?, ?, ?)
        """, (full_name, email, password, birthdate, age))

        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/confirmation/<reference>")
def confirmation(reference):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT reference_code
        FROM booking_references
        WHERE reference_code = ?
    """, (reference,))

    booking = cursor.fetchone()

    if not booking:
        return "Invalid reference", 404

    return render_template("confirmation.html", booking=booking)

@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if email in ADMIN_EMAILS and password == "admin123":
            session.clear()
            session["user_id"] = 0
            session["role"] = "admin"
            session["full_name"] = "Admin"

            return redirect(url_for("admin_dashboard"))

        flash("Invalid admin login", "error")

    return render_template("admin_login.html")

@app.route("/admin")
@admin_required
def admin_dashboard():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT movie_id, title, genre, rating, duration_min
        FROM movies
        ORDER BY movie_id DESC
    """)
    movies = cursor.fetchall()

    conn.close()

    return render_template("admin_dashboard.html", movies=movies)

@app.route("/choose-format")
def choose_format():
    return render_template("choose_format.html")

@app.route("/set-format/<cinema_type>")
def set_format(cinema_type):

    if cinema_type not in ["standard", "imax"]:
        cinema_type = "standard"

    session["cinema_type"] = cinema_type
    return redirect(url_for("home"))

@app.route("/admin/transactions")
@admin_required
def admin_transactions():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            r.reservation_id,
            u.full_name,
            m.title,
            ms.show_date,
            ms.show_time,
            s.row_label,
            s.seat_number,
            rs.seat_price,
            r.status_st,
            t.payment_method,
            t.amount_paid,
            t.payment_status
        FROM reservations r

        JOIN users u ON r.user_id = u.user_id
        JOIN movie_schedules ms ON r.schedule_id = ms.schedule_id
        JOIN movies m ON ms.movie_id = m.movie_id
        JOIN reserved_seats rs ON r.reservation_id = rs.reservation_id
        JOIN seats s ON rs.seat_id = s.seat_id

        LEFT JOIN transactions t ON r.reservation_id = t.reservation_id

        ORDER BY r.reservation_id DESC
    """)

    transactions = cursor.fetchall()
    conn.close()

    return render_template("admin_transactions.html", transactions=transactions)

@app.route("/home")
def home():

    cinema_type = session.get("cinema_type", "standard")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM movies")
    movies = cursor.fetchall()

    cursor.execute("""
        SELECT upcoming_id, title, genre, expected_release
        FROM upcoming_movies
        ORDER BY expected_release ASC
    """)
    upcoming_movies = cursor.fetchall()

    cursor.execute("""
        SELECT 
            t.payment_method,
            t.amount_paid,
            t.payment_status,
            m.title
        FROM transactions t
        JOIN reservations r ON t.reservation_id = r.reservation_id
        JOIN movie_schedules ms ON r.schedule_id = ms.schedule_id
        JOIN movies m ON ms.movie_id = m.movie_id
        WHERE r.user_id = ?
        ORDER BY t.transaction_id DESC
    """, (session.get("user_id"),))

    transactions = cursor.fetchall()

    conn.close()

    return render_template(
        "home.html",
        movies=movies,
        upcoming_movies=upcoming_movies,
        cinema_type=cinema_type,
        transactions=transactions
    )
@app.route("/upcoming/<int:movie_id>")
def upcoming_details(movie_id):
    cursor.execute("""
        SELECT title, genre, synopsis, duration_min, expected_release
        FROM upcoming_movies
        WHERE upcoming_id = %s
    """, (movie_id,))

    movie = cursor.fetchone()

    db = get_db()
    cursor = db.cursor()

    return render_template("upcoming_details.html", movie=movie)

@app.route("/movie/<int:movie_id>")
def movie_details(movie_id):

    cinema_type = session.get("cinema_type", "standard")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM movies WHERE movie_id = ?
    """, (movie_id,))
    movie = cursor.fetchone()

    cursor.execute("""
        SELECT
            ms.schedule_id,
            ms.show_date,
            ms.show_time,
            ms.price_standard,
            ms.price_imax,
            ch.hall_type
        FROM movie_schedules ms
        JOIN cinema_halls ch ON ms.hall_id = ch.hall_id
        WHERE ms.movie_id = ?
    """, (movie_id,))

    schedules = cursor.fetchall()

    filtered = []
    for s in schedules:
        if s["hall_type"].lower() == cinema_type:
            filtered.append(s)

    conn.close()

    return render_template(
        "movie.html",
        movie=movie,
        schedules=filtered,
        cinema_type=cinema_type
    )

@app.route("/schedule/<int:schedule_id>")
def seat_selection(schedule_id):

    if not session.get("user_id"):
        flash("Please log in to reserve a seat.", "error")
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ms.hall_id, m.title, ms.show_date, ms.show_time,
               ms.price_standard, ms.price_imax
        FROM movie_schedules ms
        JOIN movies m ON ms.movie_id = m.movie_id
        WHERE ms.schedule_id = ?
    """, (schedule_id,))
    result = cursor.fetchone()

    if not result:
        conn.close()
        return "Schedule not found."

    cursor.execute("""
        SELECT seat_id, row_label, seat_number
        FROM seats
        WHERE hall_id = ?
        ORDER BY row_label, seat_number
    """, (result["hall_id"],))
    seats = cursor.fetchall()

    cursor.execute("""
        SELECT seat_id FROM reserved_seats WHERE schedule_id = ?
    """, (schedule_id,))
    reserved = {row["seat_id"] for row in cursor.fetchall()}

    conn.close()

    cinema_type = request.args.get("type", "standard")

    return render_template(
        "seats.html",
        seats=seats,
        reserved=reserved,
        schedule_id=schedule_id,
        schedule=result,
        cinema_type=cinema_type
    )

@app.route("/reserve/<int:schedule_id>/<int:seat_id>")
def reserve(schedule_id, seat_id):

    if not session.get("user_id"):
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ms.price_standard, ms.price_imax, ch.hall_type
        FROM movie_schedules ms
        JOIN cinema_halls ch ON ms.hall_id = ch.hall_id
        WHERE ms.schedule_id = ?
    """, (schedule_id,))

    data = cursor.fetchone()

    price = data["price_imax"] if data["hall_type"].lower() == "imax" else data["price_standard"]

    cursor.execute("""
        SELECT 1 FROM reserved_seats
        WHERE seat_id = ? AND schedule_id = ?
    """, (seat_id, schedule_id))

    if cursor.fetchone():
        conn.close()
        flash("Seat already reserved!", "error")
        return redirect(url_for("seat_selection", schedule_id=schedule_id))

    cursor.execute("""
        INSERT INTO reservations(user_id, schedule_id, total_tickets, total_amount, status_st)
        VALUES (?,?,?,?,?)
    """, (session["user_id"], schedule_id, 1, price, "confirmed"))

    reservation_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO reserved_seats(reservation_id, seat_id, schedule_id, seat_price)
        VALUES (?,?,?,?)
    """, (reservation_id, seat_id, schedule_id, price))

    conn.commit()
    conn.close()

    return redirect(url_for("payment_page", reservation_id=reservation_id))

@app.route("/transactions")
def transactions():

    if not session.get("user_id"):
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            r.reservation_id,
            m.title,
            ms.show_date,
            ms.show_time,
            s.row_label,
            s.seat_number,
            rs.seat_price,
            r.status_st,
            br.reference_code
        FROM reservations r
        JOIN movie_schedules ms ON r.schedule_id = ms.schedule_id
        JOIN movies m ON ms.movie_id = m.movie_id
        JOIN reserved_seats rs ON r.reservation_id = rs.reservation_id
        JOIN seats s ON rs.seat_id = s.seat_id
        LEFT JOIN booking_references br
            ON r.reservation_id = br.reservation_id
        WHERE r.user_id = ?
        ORDER BY r.reservation_id DESC
    """, (session["user_id"],))

    transactions = cursor.fetchall()
    conn.close()

    return render_template("transactions.html", transactions=transactions)

@app.route("/payment/<int:reservation_id>", methods=["GET"])
def payment_page(reservation_id):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT r.reservation_id, r.total_amount, m.title
        FROM reservations r
        JOIN movie_schedules ms ON r.schedule_id = ms.schedule_id
        JOIN movies m ON ms.movie_id = m.movie_id
        WHERE r.reservation_id = ?
    """, (reservation_id,))

    data = cursor.fetchone()
    conn.close()

    if not data:
        return "Reservation not found"

    return render_template("payment.html", data=data)


@app.route("/payment/process/<int:reservation_id>", methods=["POST"])
def process_payment(reservation_id):

    if not session.get("user_id"):
        return redirect(url_for("login"))

    payment_method = request.form.get("payment_method", "card")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT schedule_id, total_amount
        FROM reservations
        WHERE reservation_id = ?
    """, (reservation_id,))

    reservation = cursor.fetchone()

    if not reservation:
        conn.close()
        return "Reservation not found", 404

    schedule_id = reservation["schedule_id"]
    amount = reservation["total_amount"]

    cursor.execute("""
        SELECT s.row_label, s.seat_number
        FROM reserved_seats rs
        JOIN seats s ON rs.seat_id = s.seat_id
        WHERE rs.reservation_id = ?
    """, (reservation_id,))

    seat = cursor.fetchone()

    if not seat:
        conn.close()
        return "Seat not found", 404

    cursor.execute("""
        INSERT INTO transactions (
            reservation_id,
            payment_method,
            amount_paid,
            payment_status,
            paid_at
        )
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (
        reservation_id,
        payment_method,
        amount,
        "paid"
    ))

    import random, string

    reference_code = "BK-" + ''.join(random.choices(string.digits, k=6))

    cursor.execute("""
        INSERT INTO booking_references (
            reservation_id,
            reference_code
        )
        VALUES (?, ?)
    """, (
        reservation_id,
        reference_code
    ))

    conn.commit()
    conn.close()

    return render_template(
        "confirmation.html",
        reference_code=reference_code,
        seat_label=f"{seat['row_label']}{seat['seat_number']}",
        amount=amount
    )

@app.route("/admin/add_movie", methods=["GET", "POST"])
@admin_required
def add_movie():

    if request.method == "POST":

        title = request.form["title"]
        genre = request.form["genre"]
        duration = request.form["duration"]
        rating = request.form["rating"]
        synopsis = request.form["synopsis"]

        standard_hall = request.form["standard_hall"]
        standard_date = request.form["standard_date"]
        standard_time = request.form["standard_time"]
        price_standard = request.form["price_standard"]

        imax_hall = request.form["imax_hall"]
        imax_date = request.form["imax_date"]
        imax_time = request.form["imax_time"]
        price_imax = request.form["price_imax"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO movies (
                title, genre, duration_min, rating, synopsis,
                price_standard, price_imax
            )
            VALUES (?,?,?,?,?,?,?)
        """, (
            title, genre, duration, rating, synopsis,
            price_standard, price_imax
        ))

        movie_id = cursor.lastrowid

        cursor.execute("""
            SELECT hall_id FROM cinema_halls WHERE hall_type = ?
        """, (standard_hall,))
        std_hall = cursor.fetchone()

        # Insert STANDARD schedule
        cursor.execute("""
            INSERT INTO movie_schedules (
                movie_id, hall_id, show_date, show_time, price_standard, price_imax
            )
            VALUES (?,?,?,?,?,?)
        """, (
            movie_id,
            std_hall["hall_id"],
            standard_date,
            standard_time,
            price_standard,
            0
        ))

        cursor.execute("""
            SELECT hall_id FROM cinema_halls WHERE hall_type = ?
        """, (imax_hall,))
        imax_hall_row = cursor.fetchone()

        cursor.execute("""
            INSERT INTO movie_schedules (
                movie_id, hall_id, show_date, show_time, price_standard, price_imax
            )
            VALUES (?,?,?,?,?,?)
        """, (
            movie_id,
            imax_hall_row["hall_id"],
            imax_date,
            imax_time,
            0,
            price_imax
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("admin_dashboard"))

    return render_template("add_movie.html")

@app.route("/admin/delete_movie/<int:movie_id>")
@admin_required
def delete_movie(movie_id):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM movie_schedules WHERE movie_id = ?", (movie_id,))

    cursor.execute("DELETE FROM movies WHERE movie_id = ?", (movie_id,))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)