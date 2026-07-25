#!/usr/bin/env python3
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path(__file__).with_name("car_rental.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with connect() as conn:
        conn.executescript(schema)
    print("✅ Database initialized (tables ready).")


def load_seed_data():
    seed = Path(__file__).with_name(
        "seed_data.sql").read_text(encoding="utf-8")
    with connect() as conn:
        conn.executescript(seed)
    print("✅ Sample data loaded.")

# ---------- Utility ----------


def input_date(prompt):
    while True:
        s = input(prompt).strip()
        try:
            datetime.strptime(s, "%Y-%m-%d")
            return s
        except ValueError:
            print("❌ Invalid date. Use YYYY-MM-DD.")


def days_between(start, end):
    d1 = datetime.strptime(start, "%Y-%m-%d")
    d2 = datetime.strptime(end, "%Y-%m-%d")
    diff = (d2 - d1).days
    if diff < 0:
        raise ValueError("End date must be on or after start date.")
    return max(1, diff)  # At least 1 day


def show_rows(rows, headers):
    if not rows:
        print("(no rows)")
        return
    widths = [len(h) for h in headers]
    for r in rows:
        for i, v in enumerate(r):
            widths[i] = max(widths[i], len(str(v)))

    def fmt(row):
        return " | ".join(str(v).ljust(widths[i]) for i, v in enumerate(row))
    print("-" * (sum(widths) + 3*(len(widths)-1)))
    print(fmt(headers))
    print("-" * (sum(widths) + 3*(len(widths)-1)))
    for r in rows:
        print(fmt(r))
    print("-" * (sum(widths) + 3*(len(widths)-1)))

# ---------- CRUD: Cars ----------


def add_car():
    make = input("Make: ").strip()
    model = input("Model: ").strip()
    year = int(input("Year (e.g., 2022): ").strip())
    rate = float(input("Daily rate (₹): ").strip())
    with connect() as conn:
        conn.execute(
            "INSERT INTO cars (make, model, year, daily_rate) VALUES (?, ?, ?, ?)", (make, model, year, rate))
        conn.commit()
    print("✅ Car added.")


def list_cars(only_available=False):
    with connect() as conn:
        if only_available:
            rows = conn.execute(
                "SELECT car_id, make, model, year, daily_rate, status FROM cars WHERE status='available' ORDER BY car_id").fetchall()
        else:
            rows = conn.execute(
                "SELECT car_id, make, model, year, daily_rate, status FROM cars ORDER BY car_id").fetchall()
    show_rows(rows, ["car_id", "make", "model",
              "year", "daily_rate", "status"])


def update_car_rate():
    car_id = int(input("Car ID to update: ").strip())
    new_rate = float(input("New daily rate (₹): ").strip())
    with connect() as conn:
        cur = conn.execute(
            "UPDATE cars SET daily_rate=? WHERE car_id=?", (new_rate, car_id))
        if cur.rowcount == 0:
            print("❌ Car not found.")
        else:
            print("✅ Rate updated.")


def update_car_status():
    car_id = int(input("Car ID to update: ").strip())
    status = input(
        "New status [available/rented/maintenance]: ").strip().lower()
    if status not in ("available", "rented", "maintenance"):
        print("❌ Invalid status.")
        return
    with connect() as conn:
        cur = conn.execute(
            "UPDATE cars SET status=? WHERE car_id=?", (status, car_id))
        if cur.rowcount == 0:
            print("❌ Car not found.")
        else:
            print("✅ Status updated.")


def delete_car():
    car_id = int(input("Car ID to delete: ").strip())
    with connect() as conn:
        # ensure no active rentals
        active = conn.execute(
            "SELECT COUNT(*) FROM rentals WHERE car_id=? AND status='active'", (car_id,)).fetchone()[0]
        if active > 0:
            print("❌ Cannot delete: car has active rentals.")
            return
        cur = conn.execute("DELETE FROM cars WHERE car_id=?", (car_id,))
        if cur.rowcount == 0:
            print("❌ Car not found.")
        else:
            print("✅ Car deleted.")

# ---------- CRUD: Customers ----------


def add_customer():
    name = input("Customer name: ").strip()
    phone = input("Phone (unique): ").strip()
    license_no = input("License no (unique): ").strip()
    with connect() as conn:
        try:
            conn.execute(
                "INSERT INTO customers (name, phone, license_no) VALUES (?, ?, ?)", (name, phone, license_no))
            conn.commit()
            print("✅ Customer added.")
        except sqlite3.IntegrityError as e:
            print(f"❌ Integrity error: {e}")


def list_customers():
    with connect() as conn:
        rows = conn.execute(
            "SELECT customer_id, name, phone, license_no FROM customers ORDER BY customer_id").fetchall()
    show_rows(rows, ["customer_id", "name", "phone", "license_no"])


def update_customer_phone():
    cid = int(input("Customer ID to update: ").strip())
    new_phone = input("New phone: ").strip()
    with connect() as conn:
        try:
            cur = conn.execute(
                "UPDATE customers SET phone=? WHERE customer_id=?", (new_phone, cid))
            if cur.rowcount == 0:
                print("❌ Customer not found.")
            else:
                print("✅ Phone updated.")
        except sqlite3.IntegrityError as e:
            print(f"❌ Integrity error: {e}")


def delete_customer():
    cid = int(input("Customer ID to delete: ").strip())
    with connect() as conn:
        active = conn.execute(
            "SELECT COUNT(*) FROM rentals WHERE customer_id=? AND status='active'", (cid,)).fetchone()[0]
        if active > 0:
            print("❌ Cannot delete: customer has active rentals.")
            return
        cur = conn.execute("DELETE FROM customers WHERE customer_id=?", (cid,))
        if cur.rowcount == 0:
            print("❌ Customer not found.")
        else:
            print("✅ Customer deleted.")

# ---------- Rentals ----------


def create_rental():
    list_cars(only_available=True)
    car_id = int(input("Choose Car ID: ").strip())
    list_customers()
    cid = int(input("Choose Customer ID: ").strip())
    start = input_date("Start date (YYYY-MM-DD): ")
    end = input_date("End date (YYYY-MM-DD): ")

    with connect() as conn:
        # Check car availability & rate
        car = conn.execute(
            "SELECT daily_rate, status FROM cars WHERE car_id=?", (car_id,)).fetchone()
        if not car:
            print("❌ Car not found.")
            return
        rate, status = car
        if status != "available":
            print("❌ Car is not available.")
            return
        n_days = days_between(start, end)
        total = round(n_days * float(rate), 2)
        conn.execute("""
            INSERT INTO rentals (car_id, customer_id, start_date, end_date, total_cost, status)
            VALUES (?, ?, ?, ?, ?, 'active')
        """, (car_id, cid, start, end, total))
        conn.execute(
            "UPDATE cars SET status='rented' WHERE car_id=?", (car_id,))
        conn.commit()
        print(f"✅ Rental created. Total cost = ₹{total} for {n_days} day(s).")


def list_rentals(active_only=False):
    with connect() as conn:
        if active_only:
            rows = conn.execute("""
            SELECT r.rental_id, c.make||' '||c.model, cu.name, r.start_date, r.end_date, r.total_cost, r.status
            FROM rentals r
            JOIN cars c ON r.car_id = c.car_id
            JOIN customers cu ON r.customer_id = cu.customer_id
            WHERE r.status='active'
            ORDER BY r.rental_id
            """).fetchall()
        else:
            rows = conn.execute("""
            SELECT r.rental_id, c.make||' '||c.model, cu.name, r.start_date, r.end_date, r.total_cost, r.status
            FROM rentals r
            JOIN cars c ON r.car_id = c.car_id
            JOIN customers cu ON r.customer_id = cu.customer_id
            ORDER BY r.rental_id
            """).fetchall()
    show_rows(rows, ["rental_id", "car", "customer",
              "start", "end", "total_cost", "status"])


def return_car():
    list_rentals(active_only=True)
    rid = int(input("Rental ID to close/return: ").strip())
    with connect() as conn:
        row = conn.execute(
            "SELECT car_id FROM rentals WHERE rental_id=? AND status='active'", (rid,)).fetchone()
        if not row:
            print("❌ Active rental not found.")
            return
        car_id = row[0]
        conn.execute(
            "UPDATE rentals SET status='returned' WHERE rental_id=?", (rid,))
        conn.execute(
            "UPDATE cars SET status='available' WHERE car_id=?", (car_id,))
        conn.commit()
        print("✅ Car returned. Rental closed.")


def cancel_rental():
    list_rentals(active_only=True)
    rid = int(input("Rental ID to cancel: ").strip())
    with connect() as conn:
        row = conn.execute(
            "SELECT car_id FROM rentals WHERE rental_id=? AND status='active'", (rid,)).fetchone()
        if not row:
            print("❌ Active rental not found.")
            return
        car_id = row[0]
        conn.execute(
            "UPDATE rentals SET status='cancelled' WHERE rental_id=?", (rid,))
        conn.execute(
            "UPDATE cars SET status='available' WHERE car_id=?", (car_id,))
        conn.commit()
        print("✅ Rental cancelled.")

# ---------- Menu ----------


def menu():
    actions = {
        "1": ("List available cars", lambda: list_cars(True)),
        "2": ("List all cars", list_cars),
        "3": ("Add car", add_car),
        "4": ("Update car rate", update_car_rate),
        "5": ("Update car status", update_car_status),
        "6": ("Delete car", delete_car),
        "7": ("List customers", list_customers),
        "8": ("Add customer", add_customer),
        "9": ("Load sample data", load_seed_data),
        "10": ("Create rental", create_rental),
        "11": ("List rentals (all)", list_rentals),
        "12": ("List rentals (active only)", lambda: list_rentals(True)),
        "13": ("Return car (close rental)", return_car),
        "14": ("Cancel rental", cancel_rental),
        "15": ("Update customer phone", update_customer_phone),
        "16": ("Delete customer", delete_customer),
        "0": ("Exit", None)
    }
    print("\n=== Car Rental ===")
    for k in sorted(actions, key=lambda x: (x == "0", int(x) if x.isdigit() else 999)):
        print(f"[{k}] {actions[k][0]}")
    return actions


def main():
    if not DB_PATH.exists():
        init_db()
    while True:
        actions = menu()
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Bye!")
            break
        action = actions.get(choice)
        if not action:
            print("❌ Invalid choice.")
            continue
        try:
            action[1]()  # call the function
        except Exception as e:
            print(f"💥 Error: {e}")


if __name__ == "__main__":
    main()
