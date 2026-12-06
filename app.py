from datetime import date, datetime
from pathlib import Path
import sqlite3
from flask import Flask, flash, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "movie_booking.db"
app = Flask(__name__)
app.secret_key = "change-this-development-secret"
TICKET_PRICE = 180.00

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, genre TEXT NOT NULL, language TEXT NOT NULL,
            duration TEXT NOT NULL, rating TEXT NOT NULL, description TEXT NOT NULL,
            poster TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS shows (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id INTEGER NOT NULL REFERENCES movies(id) ON DELETE CASCADE,
            theatre TEXT NOT NULL, show_date TEXT NOT NULL, show_time TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            show_id INTEGER NOT NULL REFERENCES shows(id),
            customer_name TEXT NOT NULL, email TEXT NOT NULL,
            seats TEXT NOT NULL, ticket_count INTEGER NOT NULL,
            total REAL NOT NULL, booked_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS booked_seats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            show_id INTEGER NOT NULL REFERENCES shows(id) ON DELETE CASCADE,
            seat_no TEXT NOT NULL,
            UNIQUE(show_id, seat_no)
        );
        """)
        if conn.execute("SELECT COUNT(*) FROM movies").fetchone()[0] == 0:
            movies = [
              ("Kalki 2898 AD","Sci-Fi / Action","Telugu","3h 1m","8.5","A team of heroes rises in a futuristic world to protect a new hope.","https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600"),
              ("Pushpa 2: The Rule","Action / Drama","Telugu","3h 20m","8.2","The story continues with power, ambition and a larger-than-life clash.","https://images.unsplash.com/photo-1440404653325-ab127d49abc1?w=600"),
              ("Devara","Action / Drama","Telugu","2h 58m","7.8","A coastal village faces a conflict shaped by fear and courage.","https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?w=600"),
              ("Sita Ramam","Romance / Drama","Telugu","2h 43m","8.6","A mysterious letter connects two hearts across time.","https://images.unsplash.com/photo-1485846234645-a62644f84728?w=600")
            ]
            conn.executemany("INSERT INTO movies(title,genre,language,duration,rating,description,poster) VALUES(?,?,?,?,?,?,?)", movies)
            today = date.today().isoformat()
            for movie_id in range(1,5):
                for theatre in ["PVR Cinemas - Guntur","INOX - Guntur"]:
                    for show_time in ["10:30 AM","02:15 PM","06:30 PM","09:45 PM"]:
                        conn.execute("INSERT INTO shows(movie_id,theatre,show_date,show_time) VALUES(?,?,?,?)",
                                     (movie_id,theatre,today,show_time))
init_db()
@app.route("/")
def index():
    with db() as conn:
        movies = conn.execute("SELECT * FROM movies ORDER BY id").fetchall()
        count = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    return render_template("index.html", movies=movies, booking_count=count)

@app.route("/movie/<int:movie_id>")
def movie_detail(movie_id):
    with db() as conn:
        movie = conn.execute("SELECT * FROM movies WHERE id=?", (movie_id,)).fetchone()
        if not movie:
            flash("Movie not found.", "error")
            return redirect(url_for("index"))
        shows = conn.execute("""
            SELECT s.*, (SELECT COUNT(*) FROM booked_seats b WHERE b.show_id=s.id) AS sold
            FROM shows s WHERE s.movie_id=? AND s.show_date>=? ORDER BY s.show_date,s.id
        """, (movie_id,date.today().isoformat())).fetchall()
    return render_template("movie_detail.html", movie=movie, shows=shows)

@app.route("/book/<int:show_id>", methods=["GET","POST"])
def book_ticket(show_id):
    with db() as conn:
        show = conn.execute("""SELECT s.*,m.title,m.poster,m.language FROM shows s
            JOIN movies m ON m.id=s.movie_id WHERE s.id=?""", (show_id,)).fetchone()
        if not show:
            flash("Show not found.", "error")
            return redirect(url_for("index"))
        booked = {r["seat_no"] for r in conn.execute("SELECT seat_no FROM booked_seats WHERE show_id=?", (show_id,))}
    if request.method == "POST":
        name=request.form.get("customer_name","").strip()
        email=request.form.get("email","").strip()
        seats=request.form.getlist("seats")
        if not name or not email or not seats:
            flash("Enter your name, email and select at least one seat.", "error")
        elif len(seats) > 10:
            flash("You can book a maximum of 10 seats at a time.", "error")
        else:
            try:
                with db() as conn:
                    conn.executemany("INSERT INTO booked_seats(show_id,seat_no) VALUES(?,?)",
                                     [(show_id,s) for s in seats])
                    total=round(len(seats)*TICKET_PRICE,2)
                    cur=conn.execute("""INSERT INTO bookings(show_id,customer_name,email,seats,ticket_count,total,booked_at)
                        VALUES(?,?,?,?,?,?,?)""",
                        (show_id,name,email,", ".join(seats),len(seats),total,datetime.now().isoformat(timespec="seconds")))
                    booking_id=cur.lastrowid
                return redirect(url_for("confirmation",booking_id=booking_id))
            except sqlite3.IntegrityError:
                flash("One or more selected seats have just been booked. Please select again.", "error")
                with db() as conn:
                    booked={r["seat_no"] for r in conn.execute("SELECT seat_no FROM booked_seats WHERE show_id=?",(show_id,))}
    return render_template("book.html", show=show, booked=booked, ticket_price=TICKET_PRICE,
                           seat_rows=["A","B","C","D","E","F"])

@app.route("/confirmation/<int:booking_id>")
def confirmation(booking_id):
    with db() as conn:
        booking=conn.execute("""SELECT b.*,s.theatre,s.show_date,s.show_time,m.title,m.language
            FROM bookings b JOIN shows s ON s.id=b.show_id JOIN movies m ON m.id=s.movie_id
            WHERE b.id=?""",(booking_id,)).fetchone()
    if not booking:
        flash("Booking not found.","error")
        return redirect(url_for("index"))
    return render_template("confirmation.html", booking=booking)

@app.route("/bookings")
def bookings():
    with db() as conn:
        rows=conn.execute("""SELECT b.*,s.theatre,s.show_date,s.show_time,m.title
            FROM bookings b JOIN shows s ON s.id=b.show_id JOIN movies m ON m.id=s.movie_id
            ORDER BY b.id DESC""").fetchall()
    return render_template("bookings.html", bookings=rows)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
