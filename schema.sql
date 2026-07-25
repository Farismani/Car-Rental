PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS cars (
  car_id     INTEGER PRIMARY KEY AUTOINCREMENT,
  make       TEXT NOT NULL,
  model      TEXT NOT NULL,
  year       INTEGER CHECK(year >= 1980 AND year <= 2100),
  daily_rate REAL NOT NULL CHECK(daily_rate >= 0),
  status     TEXT NOT NULL DEFAULT 'available' CHECK(status IN ('available','rented','maintenance'))
);

CREATE TABLE IF NOT EXISTS customers (
  customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
  name        TEXT NOT NULL,
  phone       TEXT UNIQUE,
  license_no  TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS rentals (
  rental_id   INTEGER PRIMARY KEY AUTOINCREMENT,
  car_id      INTEGER NOT NULL,
  customer_id INTEGER NOT NULL,
  start_date  TEXT NOT NULL, -- YYYY-MM-DD
  end_date    TEXT NOT NULL, -- YYYY-MM-DD
  total_cost  REAL NOT NULL DEFAULT 0,
  status      TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','returned','cancelled')),
  FOREIGN KEY (car_id) REFERENCES cars(car_id) ON DELETE RESTRICT,
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_rentals_car ON rentals(car_id);
CREATE INDEX IF NOT EXISTS idx_rentals_customer ON rentals(customer_id);
