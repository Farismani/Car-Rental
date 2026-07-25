import sqlite3
from datetime import datetime
from pathlib import Path

import streamlit as st

DB_PATH = Path(__file__).with_name("car_rental.db")
SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    if not DB_PATH.exists():
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        with connect() as conn:
            conn.executescript(schema)


def query_list(query: str, params=()):
    with connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def query_value(query: str, params=()):
    with connect() as conn:
        row = conn.execute(query, params).fetchone()
    return row[0] if row else None


def run_write(query: str, params=()):
    with connect() as conn:
        conn.execute(query, params)
        conn.commit()


def parse_int(value, label):
    try:
        return int(value)
    except Exception:
        raise ValueError(f"{label} must be an integer.")


def parse_float(value, label):
    try:
        result = float(value)
    except Exception:
        raise ValueError(f"{label} must be a number.")
    if result < 0:
        raise ValueError(f"{label} must be non-negative.")
    return result


def page_style():
    st.set_page_config(page_title="Crazy Rental", page_icon="🚗", layout="wide")
    st.markdown(
        """
        <style>
        :root { --bg: #f5f7fa; --surface: #ffffff; --text: #0f172a; --muted: #64748b; --accent: #0f766e; --radius: 20px; }
        html, body, #root, .stApp { min-height: 100%; background: var(--bg) !important; color: var(--text) !important; font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
        .content { max-width: 1120px; margin: 20px auto 40px; padding: 0 20px; }
        .section-title { font-size: 26px; font-weight: 800; margin-bottom: 8px; }
        .section-subtitle { color: var(--muted); margin-bottom: 24px; }
        .hero-grid, .grid { display: grid; gap: 16px; margin-bottom: 24px; }
        .hero-grid { grid-template-columns: repeat(auto-fit,minmax(180px,1fr)); }
        .card, .hero-card { border-radius: var(--radius); padding: 20px; background: #ffffff; border: 1px solid rgba(15,23,42,0.08); box-shadow: 0 16px 40px rgba(15,23,42,0.06); }
        .hero-label { font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted); margin-bottom: 8px; }
        .hero-value { font-size: 32px; font-weight: 800; margin-bottom: 6px; }
        .hero-note { color: var(--muted); font-size: 13px; }
        .status-pill { display: inline-flex; align-items: center; justify-content: center; padding: 8px 12px; border-radius: 999px; font-size: 12px; font-weight: 700; }
        .available { background: rgba(16,185,129,0.14); color: #047857; }
        .rented { background: rgba(59,130,246,0.14); color: #1d4ed8; }
        .maintenance { background: rgba(245,158,11,0.14); color: #92400e; }
        .section-divider { height: 1px; border: none; background: rgba(15,23,42,0.08); margin: 32px 0; }
        .form-row { display: grid; grid-template-columns: repeat(auto-fit,minmax(220px,1fr)); gap: 16px; margin-bottom: 16px; }
        @media (max-width: 900px) { .nav-inner { padding: 0 16px; } .hero-grid, .grid, .form-row { grid-template-columns: 1fr; } }
        </style>
        """,
        unsafe_allow_html=True,
    )


def stat_card(label, value, note):
    st.markdown(
        f"""
        <div class="hero-card">
          <div class="hero-label">{label}</div>
          <div class="hero-value">{value}</div>
          <div class="hero-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_class(status):
    if status == 'available':
        return 'available'
    if status == 'rented':
        return 'rented'
    return 'maintenance'


def rental_card(rental):
    st.markdown(
        f"""
        <div class="card">
          <div style='display:flex;justify-content:space-between;align-items:center;gap:14px;'>
            <div>
              <div style='font-size:16px;font-weight:700;'>{rental['car']}</div>
              <div style='color:var(--muted);font-size:13px;'>Driver: {rental['customer']}</div>
            </div>
            <span class="status-pill {status_class(rental['status'])}">{rental['status'].title()}</span>
          </div>
          <div style='display:flex;justify-content:space-between;gap:14px;color:var(--muted);font-size:13px;margin-top:14px;'>
            <div>{rental['start_date']} → {rental['end_date']}</div>
            <div>₹{rental['total_cost']:,.2f}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def car_card(car):
    st.markdown(
        f"""
        <div class="card">
          <div style='display:flex;justify-content:space-between;align-items:center;gap:14px;'>
            <div>
              <div style='font-size:16px;font-weight:700;'>{car['make']} {car['model']}</div>
              <div style='color:var(--muted);font-size:13px;'>Year {car['year']} · ₹{car['daily_rate']:,.0f}/day</div>
            </div>
            <span class="status-pill {status_class(car['status'])}">{car['status'].title()}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def customer_card(customer):
    st.markdown(
        f"""
        <div class="card">
          <div style='display:flex;justify-content:space-between;align-items:center;gap:14px;'>
            <div>
              <div style='font-size:16px;font-weight:700;'>{customer['name']}</div>
              <div style='color:var(--muted);font-size:13px;'>Phone: {customer['phone'] or '—'}</div>
            </div>
            <div style='color:var(--muted);font-size:12px;'>ID #{customer['customer_id']}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_dashboard():
    st.markdown("<div class='content'>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style='display:flex;align-items:flex-end;justify-content:space-between;gap:18px;margin-bottom:18px;'>
          <div>
            <div class='section-title'>Dashboard</div>
            <div class='section-subtitle'>A calm, minimal view of your fleet and rentals.</div>
          </div>
          <div style='color:var(--muted);font-weight:700;'>Live</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_cars = query_value("SELECT COUNT(*) FROM cars") or 0
    available_cars = query_value("SELECT COUNT(*) FROM cars WHERE status = 'available'") or 0
    total_customers = query_value("SELECT COUNT(*) FROM customers") or 0
    total_rentals = query_value("SELECT COUNT(*) FROM rentals") or 0
    revenue = query_value("SELECT COALESCE(SUM(total_cost),0) FROM rentals WHERE status IN ('active','returned')") or 0

    st.markdown("<div class='hero-grid'>", unsafe_allow_html=True)
    stat_card("Cars", total_cars, f"{available_cars} available")
    stat_card("Customers", total_customers, "Contacts")
    stat_card("Rentals", total_rentals, "Bookings")
    stat_card("Revenue", f"₹{revenue:,.2f}", "Collected")
    st.markdown("</div>", unsafe_allow_html=True)

    history = query_list("SELECT start_date, COALESCE(SUM(total_cost),0) AS value FROM rentals GROUP BY start_date ORDER BY start_date DESC LIMIT 20")
    if history:
        chart_data = {entry['start_date']: entry['value'] for entry in reversed(history)}
        st.area_chart(chart_data)
    else:
        st.info("No revenue history yet.")

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>Recent rentals</div>", unsafe_allow_html=True)
    recent = query_list(
        "SELECT r.rental_id, c.make || ' ' || c.model AS car, cu.name AS customer, r.start_date, r.end_date, r.total_cost, r.status FROM rentals r JOIN cars c ON r.car_id=c.car_id JOIN customers cu ON r.customer_id=cu.customer_id ORDER BY r.rental_id DESC LIMIT 6"
    )
    if recent:
        for rental in recent:
            rental_card(rental)
    else:
        st.info("No rentals yet.")
    st.markdown("</div>", unsafe_allow_html=True)


def show_cars():
    st.markdown("<div class='content'>", unsafe_allow_html=True)
    st.markdown("""
    <div class='section-title'>Cars</div>
    <div class='section-subtitle'>Manage vehicles with clean controls.</div>
    """, unsafe_allow_html=True)

    cars = query_list("SELECT * FROM cars ORDER BY car_id")
    if cars:
        for car in cars:
            car_card(car)
    else:
        st.info("No cars in the fleet.")

    with st.form("car_form", clear_on_submit=True):
        st.markdown("<div class='form-row'>", unsafe_allow_html=True)
        make = st.text_input("Make", key="car_make")
        model = st.text_input("Model", key="car_model")
        year = st.text_input("Year", value=str(datetime.now().year), key="car_year")
        rate = st.text_input("Daily rate", value="1800", key="car_rate")
        st.markdown("</div>", unsafe_allow_html=True)
        status = st.selectbox("Status", ["available", "rented", "maintenance"], key="car_status")
        if st.form_submit_button("Add car"):
            try:
                if not make.strip() or not model.strip():
                    raise ValueError("Make and model are required.")
                run_write(
                    "INSERT INTO cars (make, model, year, daily_rate, status) VALUES (?, ?, ?, ?, ?)",
                    (make.strip(), model.strip(), parse_int(year, "Year"), parse_float(rate, "Daily rate"), status),
                )
                st.success("Car added.")
                st.experimental_rerun()
            except Exception as exc:
                st.error(str(exc))
    st.markdown("</div>", unsafe_allow_html=True)


def show_customers():
    st.markdown("<div class='content'>", unsafe_allow_html=True)
    st.markdown("""
    <div class='section-title'>Customers</div>
    <div class='section-subtitle'>Clean contact management for drivers.</div>
    """, unsafe_allow_html=True)

    customers = query_list("SELECT * FROM customers ORDER BY customer_id")
    if customers:
        for customer in customers:
            customer_card(customer)
    else:
        st.info("No customers yet.")

    with st.form("customer_form", clear_on_submit=True):
        name = st.text_input("Name", key="customer_name")
        phone = st.text_input("Phone", key="customer_phone")
        license_no = st.text_input("License number", key="customer_license")
        if st.form_submit_button("Add customer"):
            try:
                if not name.strip():
                    raise ValueError("Name is required.")
                run_write(
                    "INSERT INTO customers (name, phone, license_no) VALUES (?, ?, ?)",
                    (name.strip(), phone.strip(), license_no.strip()),
                )
                st.success("Customer added.")
                st.experimental_rerun()
            except sqlite3.IntegrityError:
                st.error("Phone or license number already exists.")
            except Exception as exc:
                st.error(str(exc))

    with st.expander("Remove customer", expanded=False):
        if customers:
            choice = st.selectbox("Customer", [f"{c['customer_id']} — {c['name']}" for c in customers], key="delete_customer")
            if st.button("Delete customer"):
                customer_id = int(choice.split(" — ")[0])
                active = query_value("SELECT COUNT(*) FROM rentals WHERE customer_id = ? AND status = 'active'", (customer_id,)) or 0
                if active:
                    st.warning("Cannot delete a customer with an active rental.")
                else:
                    run_write("DELETE FROM customers WHERE customer_id = ?", (customer_id,))
                    st.success("Customer removed.")
                    st.experimental_rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def show_rentals():
    st.markdown("<div class='content'>", unsafe_allow_html=True)
    st.markdown("""
    <div class='section-title'>Rentals</div>
    <div class='section-subtitle'>Create and manage bookings with minimal steps.</div>
    """, unsafe_allow_html=True)

    rentals = query_list(
        "SELECT r.rental_id, c.make || ' ' || c.model AS car, cu.name AS customer, r.start_date, r.end_date, r.total_cost, r.status FROM rentals r JOIN cars c ON r.car_id=c.car_id JOIN customers cu ON r.customer_id=cu.customer_id ORDER BY r.rental_id DESC"
    )
    if rentals:
        for rental in rentals:
            rental_card(rental)
    else:
        st.info("No rentals recorded.")

    cars = query_list("SELECT car_id, make || ' ' || model AS label FROM cars WHERE status = 'available' ORDER BY car_id")
    customers = query_list("SELECT customer_id, name FROM customers ORDER BY customer_id")

    with st.form("rental_form", clear_on_submit=True):
        if not cars:
            st.warning("No available cars.")
        elif not customers:
            st.warning("Add customers before creating rentals.")
        else:
            car_choice = st.selectbox("Car", [f"{c['car_id']} — {c['label']}" for c in cars], key="rental_car")
            customer_choice = st.selectbox("Customer", [f"{c['customer_id']} — {c['name']}" for c in customers], key="rental_customer")
            start_date = st.date_input("Start date", value=datetime.now(), key="rental_start")
            end_date = st.date_input("End date", value=datetime.now(), key="rental_end")
            if st.form_submit_button("Create rental"):
                try:
                    if end_date < start_date:
                        raise ValueError("End date must be on or after start date.")
                    car_id = int(car_choice.split(" — ")[0])
                    customer_id = int(customer_choice.split(" — ")[0])
                    rate = query_value("SELECT daily_rate FROM cars WHERE car_id = ?", (car_id,))
                    total_cost = round(max(1, (end_date - start_date).days) * float(rate), 2)
                    run_write(
                        "INSERT INTO rentals (car_id, customer_id, start_date, end_date, total_cost, status) VALUES (?, ?, ?, ?, ?, 'active')",
                        (car_id, customer_id, start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"), total_cost),
                    )
                    run_write("UPDATE cars SET status='rented' WHERE car_id = ?", (car_id,))
                    st.success(f"Rental created for ₹{total_cost:,.2f}.")
                    st.experimental_rerun()
                except Exception as exc:
                    st.error(str(exc))

    with st.expander("Return car", expanded=False):
        active = query_list(
            "SELECT r.rental_id, c.make || ' ' || c.model AS car, cu.name AS customer FROM rentals r JOIN cars c ON r.car_id=c.car_id JOIN customers cu ON r.customer_id=cu.customer_id WHERE r.status = 'active' ORDER BY r.rental_id"
        )
        if not active:
            st.info("No active rentals.")
        else:
            choice = st.selectbox("Active rental", [f"{r['rental_id']} — {r['car']} — {r['customer']}" for r in active], key="return_choice")
            if st.button("Return selected car"):
                rental_id = int(choice.split(" — ")[0])
                car_id = query_value("SELECT car_id FROM rentals WHERE rental_id = ? AND status = 'active'", (rental_id,))
                if car_id is None:
                    st.warning("Rental is already returned.")
                else:
                    run_write("UPDATE rentals SET status='returned' WHERE rental_id = ?", (rental_id,))
                    run_write("UPDATE cars SET status='available' WHERE car_id = ?", (car_id,))
                    st.success("Car returned.")
                    st.experimental_rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def main():
    page_style()
    init_db()

    pages = ["Dashboard", "Cars", "Customers", "Rentals"]
    if hasattr(st, "experimental_get_query_params"):
        params = st.experimental_get_query_params()
        current = params.get('page', ['Dashboard'])[0]
    else:
        current = "Dashboard"

    menu = st.sidebar.radio("Navigation", pages, index=pages.index(current) if current in pages else 0)
    st.sidebar.markdown("---")
    st.sidebar.caption("Fleet management in one place")

    if menu == 'Cars':
        show_cars()
    elif menu == 'Customers':
        show_customers()
    elif menu == 'Rentals':
        show_rentals()
    else:
        show_dashboard()


if __name__ == '__main__':
    main()
