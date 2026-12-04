
import sqlite3

DB_NAME = "cinema_fixed.db"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def initialize_database():
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Movies table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                language TEXT,
                duration_mins INTEGER
            )
        """)

        # Shows table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS shows (
                show_id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                screen_no INTEGER NOT NULL,
                show_time TEXT NOT NULL,
                base_price REAL NOT NULL,
                FOREIGN KEY(movie_id) REFERENCES movies(movie_id)
            )
        """)

        # Tickets table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                show_id INTEGER NOT NULL,
                seat_no TEXT NOT NULL,
                seat_tier TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                booking_time TEXT DEFAULT CURRENT_TIMESTAMP,
                total_amount REAL NOT NULL,
                UNIQUE(show_id, seat_no),
                FOREIGN KEY(show_id) REFERENCES shows(show_id)
            )
        """)

        # Insert sample movies if empty
        cursor.execute("SELECT COUNT(*) FROM movies")

        if cursor.fetchone()[0] == 0:
            movies = [
                ("KGF Chapter 2", "Kannada", 168),
                ("Kantara", "Kannada", 148),
                ("Leo", "Tamil", 164),
                ("Pushpa 2", "Telugu", 200),
                ("Avengers Endgame", "English", 181)
            ]

            cursor.executemany("""
                INSERT INTO movies (title, language, duration_mins)
                VALUES (?, ?, ?)
            """, movies)

        # Insert sample shows if empty
        cursor.execute("SELECT COUNT(*) FROM shows")

        if cursor.fetchone()[0] == 0:
            shows = [
                (1, 1, "10:00 AM", 150),
                (1, 1, "02:00 PM", 150),
                (1, 2, "06:00 PM", 180),
                (2, 1, "11:00 AM", 180),
                (2, 2, "07:00 PM", 200),
                (3, 1, "03:00 PM", 200),
                (3, 2, "09:00 PM", 220),
                (4, 1, "12:00 PM", 160),
                (5, 2, "05:00 PM", 170)
            ]

            cursor.executemany("""
                INSERT INTO shows (movie_id, screen_no, show_time, base_price)
                VALUES (?, ?, ?, ?)
            """, shows)

        conn.commit()
        print("Database initialized successfully!")

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        print("Database initialization error:", e)
        raise

    finally:
        if conn:
            conn.close()


# ==========================================
# READ MOVIES
# ==========================================

def get_movies():
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT movie_id, title
            FROM movies
            ORDER BY movie_id
        """)

        return cursor.fetchall()

    except sqlite3.Error as e:
        print("Error fetching movies:", e)
        raise

    finally:
        if conn:
            conn.close()


# ==========================================
# READ SHOWS
# ==========================================

def get_shows(movie_id):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT show_id, screen_no, show_time, base_price
            FROM shows
            WHERE movie_id = ?
        """, (movie_id,))

        return cursor.fetchall()

    except sqlite3.Error as e:
        print("Error fetching shows:", e)
        raise

    finally:
        if conn:
            conn.close()


# ==========================================
# GET BOOKED SEATS
# ==========================================

def get_booked_seats(show_id):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT seat_no
            FROM tickets
            WHERE show_id = ?
        """, (show_id,))

        return [row[0] for row in cursor.fetchall()]

    except sqlite3.Error as e:
        print("Error fetching booked seats:", e)
        raise

    finally:
        if conn:
            conn.close()


# ==========================================
# CREATE / BOOK TICKET
# ==========================================

def book_seat(show_id, seat_no, tier, phone, amount):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO tickets
            (show_id, seat_no, seat_tier, customer_phone, total_amount)
            VALUES (?, ?, ?, ?, ?)
        """, (show_id, seat_no, tier, phone, amount))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        if conn:
            conn.rollback()
        raise

    except sqlite3.Error:
        if conn:
            conn.rollback()
        raise

    finally:
        if conn:
            conn.close()


# ==========================================
# READ / DISPLAY TICKET LEDGER
# ==========================================

def get_tickets():
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                t.ticket_id,
                m.title,
                s.show_time,
                s.screen_no,
                t.seat_no,
                t.seat_tier,
                t.customer_phone,
                t.total_amount
            FROM tickets t
            JOIN shows s ON t.show_id = s.show_id
            JOIN movies m ON s.movie_id = m.movie_id
            ORDER BY t.ticket_id DESC
        """)

        return cursor.fetchall()

    except sqlite3.Error as e:
        print("Error fetching tickets:", e)
        raise

    finally:
        if conn:
            conn.close()


# ==========================================
# UPDATE CUSTOMER PHONE
# ==========================================

def update_phone(ticket_id, phone):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE tickets
            SET customer_phone = ?
            WHERE ticket_id = ?
        """, (phone, ticket_id))

        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        if conn:
            conn.rollback()
        raise

    finally:
        if conn:
            conn.close()


# ==========================================
# DELETE / CANCEL TICKET
# ==========================================

def cancel_ticket(ticket_id):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM tickets
            WHERE ticket_id = ?
        """, (ticket_id,))

        conn.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        if conn:
            conn.rollback()
        raise

    finally:
        if conn:
            conn.close()


# ==========================================
# RUN DATABASE FILE DIRECTLY
# ==========================================

if __name__ == "__main__":
    try:
        initialize_database()

        print("CINEMA DATABASE READY!")
        print("Movies and shows are ready.")
        print("All tables are ready.")

    except sqlite3.Error as e:
        print("Database error:", e)
