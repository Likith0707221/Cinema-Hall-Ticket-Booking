import tkinter as tk
from tkinter import ttk, messagebox
import re
import sqlite3


from database import (
    get_movies,
    get_shows,
    get_booked_seats,
    book_seat,
    get_tickets,
    update_phone,
    cancel_ticket
)

# =========================================================
# 1. MAIN WINDOW
# =========================================================

root = tk.Tk()
root.title("Cinema Hall Ticket Booking & Screen Seat Manager")
root.geometry("1400x950")

try:
    root.state("zoomed")
except Exception:
    pass

BG = "#101827"
PANEL = "#182438"
GOLD = "#D4AF37"
WHITE = "#FFFFFF"
GREEN = "#2ECC71"
RED = "#E74C3C"
BLUE = "#3498DB"
PLATINUM_COLOR = "#D4AF37"
GOLD_CLASS_COLOR = "#60A5FA"
SILVER_COLOR = "#C0C0C0"

root.configure(bg=BG)

current_show_id = None
current_base_price = 0
selected_seats = set()
seat_buttons = {}

# =========================================================
# 2. STYLING
# =========================================================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="#243247",
    foreground="white",
    rowheight=28,
    fieldbackground="#243247",
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background=GOLD,
    foreground="black",
    font=("Arial", 10, "bold")
)

style.map(
    "Treeview",
    background=[("selected", GOLD)],
    foreground=[("selected", "black")]
)

# =========================================================
# 3. HEADER
# =========================================================

header = tk.Frame(root, bg=BG)
header.pack(fill="x", pady=12)

tk.Label(
    header,
    text="🎬 CINEMA HALL",
    font=("Arial", 28, "bold"),
    bg=BG,
    fg=GOLD
).pack()

tk.Label(
    header,
    text="TICKET BOOKING & SCREEN SEAT MANAGER",
    font=("Arial", 13, "bold"),
    bg=BG,
    fg=WHITE
).pack(pady=5)

# =========================================================
# 4. MAIN LAYOUT
# =========================================================

main_frame = tk.Frame(root, bg=BG)
main_frame.pack(fill="both", expand=True, padx=15, pady=10)

left_frame = tk.Frame(main_frame, bg=PANEL)
left_frame.pack(side="left", fill="both", expand=True, padx=8)

right_frame = tk.Frame(main_frame, bg=PANEL)
right_frame.pack(side="right", fill="both", expand=True, padx=8)

# =========================================================
# 5. MOVIE, SHOW AND MOBILE SELECTION
# =========================================================

tk.Label(
    left_frame,
    text="BOOK YOUR TICKETS",
    font=("Arial", 18, "bold"),
    bg=PANEL,
    fg=GOLD
).pack(pady=12)

selection_frame = tk.Frame(left_frame, bg=PANEL)
selection_frame.pack(fill="x", padx=15)

tk.Label(
    selection_frame,
    text="Select Movie:",
    font=("Arial", 11, "bold"),
    bg=PANEL,
    fg=WHITE
).grid(row=0, column=0, padx=8, pady=8, sticky="w")

movie_box = ttk.Combobox(
    selection_frame,
    width=32,
    state="readonly"
)
movie_box.grid(row=0, column=1, padx=8, pady=8)

tk.Label(
    selection_frame,
    text="Select Show:",
    font=("Arial", 11, "bold"),
    bg=PANEL,
    fg=WHITE
).grid(row=1, column=0, padx=8, pady=8, sticky="w")

show_box = ttk.Combobox(
    selection_frame,
    width=32,
    state="readonly"
)
show_box.grid(row=1, column=1, padx=8, pady=8)

tk.Label(
    selection_frame,
    text="Mobile Number:",
    font=("Arial", 11, "bold"),
    bg=PANEL,
    fg=WHITE
).grid(row=2, column=0, padx=8, pady=8, sticky="w")

phone_entry = tk.Entry(
    selection_frame,
    width=35,
    font=("Arial", 12)
)
phone_entry.grid(row=2, column=1, padx=8, pady=8)

# =========================================================
# 6. SCREEN DISPLAY
# =========================================================

screen_frame = tk.Frame(left_frame, bg=PANEL)
screen_frame.pack(fill="x", padx=15, pady=10)

tk.Label(
    screen_frame,
    text="━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    font=("Arial", 12, "bold"),
    bg=PANEL,
    fg=GOLD
).pack()

tk.Label(
    screen_frame,
    text="🎥 SCREEN",
    font=("Arial", 15, "bold"),
    bg=PANEL,
    fg=GOLD
).pack(pady=3)

tk.Label(
    screen_frame,
    text="━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    font=("Arial", 12, "bold"),
    bg=PANEL,
    fg=GOLD
).pack()

# =========================================================
# 7. SEAT LAYOUT - PLATINUM, GOLD, SILVER
# =========================================================

seat_frame = tk.Frame(left_frame, bg=PANEL)
seat_frame.pack(pady=5)

seat_buttons = {}

# ---------------------------------------------------------
# HELPER TO CREATE SEAT ROWS
# ---------------------------------------------------------

def create_seat_row(row_letter, class_color):

    row_frame = tk.Frame(seat_frame, bg=PANEL)
    row_frame.pack(pady=3)

    tk.Label(
        row_frame,
        text=row_letter,
        bg=PANEL,
        fg=class_color,
        width=3,
        font=("Arial", 11, "bold")
    ).pack(side="left", padx=3)

    for number in range(1, 9):

        seat_name = f"{row_letter}{number}"

        btn = tk.Button(
            row_frame,
            text=seat_name,
            width=5,
            height=1,
            font=("Arial", 9, "bold"),
            bg=GREEN,
            fg=WHITE,
            activebackground=GOLD,
            command=lambda s=seat_name: toggle_seat(s)
        )

        btn.pack(side="left", padx=3)

        seat_buttons[seat_name] = btn


# ---------------------------------------------------------
# PLATINUM CLASS
# ---------------------------------------------------------

tk.Label(
    seat_frame,
    text="★ PLATINUM CLASS ★",
    font=("Arial", 13, "bold"),
    bg=PANEL,
    fg=PLATINUM_COLOR
).pack(pady=6)

create_seat_row("A", PLATINUM_COLOR)
create_seat_row("B", PLATINUM_COLOR)

# ---------------------------------------------------------
# GOLD CLASS
# ---------------------------------------------------------

tk.Label(
    seat_frame,
    text="★ GOLD CLASS ★",
    font=("Arial", 13, "bold"),
    bg=PANEL,
    fg=GOLD_CLASS_COLOR
).pack(pady=6)

create_seat_row("C", GOLD_CLASS_COLOR)
create_seat_row("D", GOLD_CLASS_COLOR)

# ---------------------------------------------------------
# SILVER CLASS
# ---------------------------------------------------------

tk.Label(
    seat_frame,
    text="★ SILVER CLASS ★",
    font=("Arial", 13, "bold"),
    bg=PANEL,
    fg=SILVER_COLOR
).pack(pady=6)

create_seat_row("E", SILVER_COLOR)

# =========================================================
# 8. SEAT LEGEND
# =========================================================

legend_frame = tk.Frame(left_frame, bg=PANEL)
legend_frame.pack(pady=8)

for color, text_value in [
    (GREEN, "Available"),
    (GOLD, "Selected"),
    (RED, "Booked")
]:

    tk.Label(
        legend_frame,
        text=text_value,
        bg=color,
        fg="white",
        font=("Arial", 9, "bold"),
        padx=10,
        pady=4
    ).pack(side="left", padx=5)

# =========================================================
# 9. TOTAL PRICE
# =========================================================

total_label = tk.Label(
    left_frame,
    text="TOTAL: ₹0",
    font=("Arial", 18, "bold"),
    bg=PANEL,
    fg=GOLD
)
total_label.pack(pady=10)

# =========================================================
# 10. CLASS PRICE CALCULATION
# =========================================================

def get_seat_price(seat):

    row = seat[0]

    if row in ["A", "B"]:
        return current_base_price + 100

    elif row in ["C", "D"]:
        return current_base_price + 50

    else:
        return current_base_price


def get_seat_tier(seat):

    row = seat[0]

    if row in ["A", "B"]:
        return "Platinum"

    elif row in ["C", "D"]:
        return "Gold"

    else:
        return "Silver"


def calculate_total():

    return sum(
        get_seat_price(seat)
        for seat in selected_seats
    )


def update_total():

    total = calculate_total()

    total_label.config(
        text=f"TOTAL: ₹{total}"
    )

# =========================================================
# 11. SELECT AND DESELECT SEATS
# =========================================================

def toggle_seat(seat):

    if current_show_id is None:

        messagebox.showwarning(
            "Show Required",
            "Please select a movie and show first."
        )
        return

    booked = get_booked_seats(current_show_id)

    if seat in booked:

        messagebox.showwarning(
            "Seat Booked",
            f"{seat} is already booked."
        )
        return

    if seat in selected_seats:

        selected_seats.remove(seat)

    else:

        selected_seats.add(seat)

    refresh_seats()
    update_total()


# =========================================================
# 12. REFRESH SEAT DISPLAY
# =========================================================

def refresh_seats():

    if current_show_id is None:
        return

    booked = get_booked_seats(current_show_id)

    for seat, btn in seat_buttons.items():

        if seat in booked:

            btn.config(
                bg=RED,
                fg=WHITE,
                state="disabled"
            )

        elif seat in selected_seats:

            btn.config(
                bg=GOLD,
                fg="black",
                state="normal"
            )

        else:

            btn.config(
                bg=GREEN,
                fg=WHITE,
                state="normal"
            )

# =========================================================
# 13. CLEAR SELECTION
# =========================================================

def clear_selection():

    selected_seats.clear()

    refresh_seats()
    update_total()

# =========================================================
# 14. LOAD MOVIES
# =========================================================

def load_movies():

    movies = get_movies()

    movie_box["values"] = [
        movie[1] for movie in movies
    ]

    if movies:

        movie_box.current(0)
        load_shows()


# =========================================================
# 15. LOAD SHOWS
# =========================================================

def load_shows(event=None):

    global current_show_id
    global current_base_price

    selected_movie = movie_box.get()

    if not selected_movie:
        return

    movies = get_movies()

    movie_id = None

    for movie in movies:

        if movie[1] == selected_movie:
            movie_id = movie[0]
            break

    if movie_id is None:
        return

    shows = get_shows(movie_id)

    show_box["values"] = [
        f"Screen {show[1]} - {show[2]} - ₹{show[3]}"
        for show in shows
    ]

    selected_seats.clear()

    if shows:

        show_box.current(0)
        load_selected_show()

    else:

        current_show_id = None
        current_base_price = 0
        update_total()


# =========================================================
# 16. LOAD SELECTED SHOW
# =========================================================

def load_selected_show(event=None):

    global current_show_id
    global current_base_price

    selected_movie = movie_box.get()

    if not selected_movie:
        return

    movies = get_movies()

    movie_id = None

    for movie in movies:

        if movie[1] == selected_movie:
            movie_id = movie[0]
            break

    if movie_id is None:
        return

    shows = get_shows(movie_id)

    index = show_box.current()

    if index < 0 or index >= len(shows):
        return

    show = shows[index]

    current_show_id = show[0]
    current_base_price = show[3]

    selected_seats.clear()

    refresh_seats()
    update_total()


# =========================================================
# 17. BOOK TICKETS
# =========================================================

def book_ticket():

    phone = phone_entry.get().strip()

    # MOBILE VALIDATION

    if not re.fullmatch(r"[6-9]\d{9}", phone):

        messagebox.showerror(
            "Invalid Mobile",
            "Enter a valid 10-digit Indian mobile number."
        )
        return

    # SHOW VALIDATION

    if current_show_id is None:

        messagebox.showerror(
            "Show Required",
            "Please select a movie and show."
        )
        return

    # SEAT VALIDATION

    if not selected_seats:

        messagebox.showerror(
            "Seat Required",
            "Please select at least one seat."
        )
        return

    seats_to_book = list(selected_seats)
    total = calculate_total()

    try:

        # BOOK EACH SEAT

        for seat in seats_to_book:

            tier = get_seat_tier(seat)
            amount = get_seat_price(seat)

            book_seat(
                current_show_id,
                seat,
                tier,
                phone,
                amount
            )

        # CLEAR SELECTION

        selected_seats.clear()

        refresh_seats()
        update_total()
        refresh_ledger()

        root.update_idletasks()

        # SUCCESS POPUP

        messagebox.showinfo(
            "TICKETS CONFIRMED",
            "BOOKING SUCCESSFUL!\n\n"
            f"Movie: {movie_box.get()}\n"
            f"Show: {show_box.get()}\n"
            f"Seats: {', '.join(seats_to_book)}\n"
            f"Mobile: {phone}\n"
            f"Total: ₹{total}\n\n"
            "Enjoy your movie!"
        )

    except Exception as e:

        refresh_seats()
        refresh_ledger()

        messagebox.showerror(
            "Booking Error",
            f"Booking failed:\n{e}"
        )


# =========================================================
# 18. TICKET LEDGER
# =========================================================

tk.Label(
    right_frame,
    text="TICKET BOOKING LEDGER",
    font=("Arial", 18, "bold"),
    bg=PANEL,
    fg=GOLD
).pack(pady=15)

ledger_frame = tk.Frame(right_frame, bg=PANEL)
ledger_frame.pack(fill="both", expand=True, padx=10, pady=10)

columns = (
    "ID",
    "Movie",
    "Show",
    "Screen",
    "Seat",
    "Tier",
    "Phone",
    "Amount"
)

ledger = ttk.Treeview(
    ledger_frame,
    columns=columns,
    show="headings"
)

for col in columns:

    ledger.heading(
        col,
        text=col
    )

    ledger.column(
        col,
        width=100,
        anchor="center"
    )

ledger.column("ID", width=45)
ledger.column("Movie", width=150)
ledger.column("Phone", width=120)

scrollbar = ttk.Scrollbar(
    ledger_frame,
    orient="vertical",
    command=ledger.yview
)

ledger.configure(
    yscrollcommand=scrollbar.set
)

ledger.pack(
    side="left",
    fill="both",
    expand=True
)

scrollbar.pack(
    side="right",
    fill="y"
)

# =========================================================
# 19. REFRESH LEDGER
# =========================================================

def refresh_ledger():

    for item in ledger.get_children():

        ledger.delete(item)

    try:

        tickets = get_tickets()

        for ticket in tickets:

            ledger.insert(
                "",
                "end",
                values=(
                    ticket[0],
                    ticket[1],
                    ticket[2],
                    ticket[3],
                    ticket[4],
                    ticket[5],
                    ticket[6],
                    f"₹{ticket[7]}"
                )
            )

    except Exception as e:

        messagebox.showerror(
            "Ledger Error",
            str(e)
        )


# =========================================================
# 20. GET SELECTED TICKET
# =========================================================

def get_selected_ticket():

    selected = ledger.selection()

    if not selected:

        messagebox.showwarning(
            "Select Ticket",
            "Please select a ticket from the ledger."
        )
        return None

    return ledger.item(selected[0])["values"]


# =========================================================
# 21. UPDATE MOBILE NUMBER
# =========================================================

def change_phone():

    ticket = get_selected_ticket()

    if ticket is None:
        return

    ticket_id = ticket[0]

    new_phone = phone_entry.get().strip()

    if not re.fullmatch(r"[6-9]\d{9}", new_phone):

        messagebox.showerror(
            "Invalid Mobile",
            "Enter a valid 10-digit Indian mobile number."
        )
        return

    try:

        update_phone(
            ticket_id,
            new_phone
        )

        refresh_ledger()

        messagebox.showinfo(
            "Updated",
            "Mobile number updated successfully!"
        )

    except Exception as e:

        messagebox.showerror(
            "Update Error",
            str(e)
        )


# =========================================================
# 22. CANCEL TICKET
# =========================================================

def cancel_selected_ticket():

    ticket = get_selected_ticket()

    if ticket is None:
        return

    ticket_id = ticket[0]
    seat = ticket[4]

    confirm = messagebox.askyesno(
        "Cancel Ticket",
        f"Cancel ticket ID {ticket_id} for seat {seat}?"
    )

    if not confirm:
        return

    try:

        cancel_ticket(ticket_id)

        refresh_ledger()
        refresh_seats()
        update_total()

        messagebox.showinfo(
            "Ticket Cancelled",
            "Ticket cancelled successfully!"
        )

    except Exception as e:

        messagebox.showerror(
            "Cancellation Error",
            str(e)
        )


# =========================================================
# 23. BUTTON PANEL
# =========================================================

button_frame = tk.Frame(right_frame, bg=PANEL)
button_frame.pack(fill="x", padx=10, pady=15)

tk.Button(
    button_frame,
    text="BOOK TICKETS",
    font=("Arial", 12, "bold"),
    bg=GOLD,
    fg="black",
    height=2,
    command=book_ticket
).pack(fill="x", pady=5)

tk.Button(
    button_frame,
    text="CLEAR SELECTION",
    font=("Arial", 11, "bold"),
    bg=BLUE,
    fg=WHITE,
    command=clear_selection
).pack(fill="x", pady=5)

tk.Button(
    button_frame,
    text="REFRESH LEDGER",
    font=("Arial", 11, "bold"),
    bg=GREEN,
    fg=WHITE,
    command=refresh_ledger
).pack(fill="x", pady=5)

tk.Button(
    button_frame,
    text="UPDATE PHONE",
    font=("Arial", 11, "bold"),
    bg="#8E44AD",
    fg=WHITE,
    command=change_phone
).pack(fill="x", pady=5)

tk.Button(
    button_frame,
    text="CANCEL TICKET",
    font=("Arial", 11, "bold"),
    bg=RED,
    fg=WHITE,
    command=cancel_selected_ticket
).pack(fill="x", pady=5)

# =========================================================
# 24. EVENTS
# =========================================================

movie_box.bind(
    "<<ComboboxSelected>>",
    load_shows
)

show_box.bind(
    "<<ComboboxSelected>>",
    load_selected_show
)

# =========================================================
# 25. START APPLICATION
# =========================================================

load_movies()
refresh_ledger()

root.mainloop()