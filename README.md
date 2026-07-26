# Car Rental System — DBMS Mini Project (SQLite + Python, CLI + Streamlit GUI)

A lightweight car rental demo with both a terminal menu and a browser-based Streamlit dashboard.

## What you get
- `schema.sql` – database schema with tables and constraints.
- `seed_data.sql` – optional sample data.
- `main.py` – menu-driven CLI CRUD app.
- `car_rental_ui.py` – Streamlit GUI for fleet, customers, and rentals.
- `requirements.txt` – runtime dependencies.
- `Procfile` – deployment startup command for Heroku/Railway/Render.
- `.gitignore` – local files to exclude from version control.

---

## 0) Folder structure
```
car_rental_mini/
├─ .gitignore
├─ Procfile
├─ README.md
├─ car_rental.db
├─ car_rental_ui.py
├─ main.py
├─ requirements.txt
├─ schema.sql
└─ seed_data.sql
```

## 1) Open in VS Code (Windows/Mac/Linux)
1. Download or clone the project.
2. Open VS Code → **File → Open Folder…** → select `car_rental_mini`.
3. Make sure Python 3.8+ is installed: open a terminal in VS Code and run:
   ```bash
   python --version
   ```

> Recommended: create and activate a virtual environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

## 2) Initialize the database
You do not need to run `schema.sql` manually — both `main.py` and `car_rental_ui.py` create `car_rental.db` automatically on first run.
If you want sample records, use the CLI load-sample-data option or add rows through the Streamlit UI.

## 3) Run the app
### CLI
```bash
python main.py
```
Use the terminal menu to add cars, customers, rentals, returns, and manage database records.

### Streamlit GUI
```bash
pip install -r requirements.txt
streamlit run car_rental_ui.py
```
Open the browser page shown by Streamlit to manage fleet, customers, and rentals in a modern UI.

### Deploy to Streamlit Community Cloud (free)
1. Push your repo to GitHub.
2. Go to `https://share.streamlit.io` and sign in with GitHub.
3. Create a new app and connect to your repository.
4. Set the branch to `main` (or your current branch).
5. Set the main file path to:
   ```text
   car_rental_ui.py
   ```

> Streamlit Community Cloud is free for public apps and is the easiest way to deploy this Streamlit dashboard.

### Local SQLite note
- This app uses local SQLite storage (`car_rental.db`).
- The database file is created on the instance, so data may not persist across redeploys or different instances.
- For production or shared use, migrate to a managed database later.

## 4) What to demo (quick script)
1. **List available cars** (initially blank).
2. **Add 2 cars**.
3. **Add a customer**.
4. **Create a rental** (choose a car, dates).
5. **List current rentals**.
6. **Return a car**.
7. **Update car rate** or **customer phone**.
8. **Delete a car/customer** (allowed when no active rentals reference them).
9. **Load sample data** to quickly populate.

## 5) SQL-only quick reference
- **INSERT**:
  ```sql
  INSERT INTO cars (make, model, year, daily_rate) VALUES ('Toyota','Etios',2017,1800.00);
  ```
- **UPDATE**:
  ```sql
  UPDATE cars SET daily_rate = 2000 WHERE car_id = 1;
  ```
- **DELETE**:
  ```sql
  DELETE FROM customers WHERE customer_id = 3;
  ```
- **SELECT (available cars)**:
  ```sql
  SELECT * FROM cars WHERE status = 'available';
  ```

## 6) Notes
- Database file: `car_rental.db` (created next to `main.py`).
- SQLite foreign keys are enabled via `PRAGMA foreign_keys = ON`.
- Dates are ISO strings `YYYY-MM-DD`. Cost is computed from days × daily_rate.

Enjoy hacking!

Deployed Link: https://car-rental-nxcw6wtgz2agbbbij9dun8.streamlit.app/