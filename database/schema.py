import sqlite3
from database.connection import get_connection
from database.connection import get_connection

SCHEMA = """


--1. SETTINGS
-- system configuration and admin credentials

CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY CHECK (id=1),
    business_name TEXT NOT NULL DEFAULT 'BarberShop',
    admin_password_hash TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

--2. BARBERS
-- Owner and additional barbers

CREATE TABLE IF NOT EXISTS barbers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    phone TEXT,
    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0,1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

--3. CLIENTS
-- Customer information

CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    phone TEXT UNIQUE,
    email TEXT,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

--4. SERVICES
-- Available barber services

CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    default_price REAL NOT NULL CHECK (default_price >=0),
    duration_minutes INTEGER NOT NULL
        CHECK (duration_minutes > 0),
    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1))
);

-- 5. APPOINTMENTS
-- APPOINTMENT INFORMATION


CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    
    client_id INTEGER,
    barber_id INTEGER NOT NULL,
    
    appointment_date TEXT NOT NULL,
    appointment_time TEXT NOT NULL,
    
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'confirmed',
                'completed',
                'cancelled',
                'no_show'
            )
        ),
    
    notes TEXT,
    
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (client_id)
        REFERENCES clients(id)
        ON DELETE SET NULL,
        
    FOREIGN KEY (barber_id)
        REFERENCES barbers (id)
        ON DELETE RESTRICT
);

-- 6. APPOINTMENT_SERVICES
-- Services associated with each appointment

CREATE TABLE IF NOT EXISTS appointment_services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    appointment_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,

    quantity INTEGER NOT NULL DEFAULT 1
        CHECK (quantity > 0),

    unit_price REAL NOT NULL
        CHECK (unit_price >= 0),

    estimated_duration_minutes INTEGER NOT NULL
        CHECK (estimated_duration_minutes > 0),

    actual_duration_minutes INTEGER
        CHECK (
            actual_duration_minutes IS NULL
            OR actual_duration_minutes >= 0
        ),

    started_at TEXT,
    completed_at TEXT,

    FOREIGN KEY (appointment_id)
        REFERENCES appointments(id)
        ON DELETE CASCADE,

    FOREIGN KEY (service_id)
        REFERENCES services(id)
        ON DELETE RESTRICT
);

-- 7. TOOLS
-- Barber tools and maintenance information
-- ==========================================

CREATE TABLE IF NOT EXISTS tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,
    category TEXT,

    purchase_date TEXT,

    maintenance_interval_days INTEGER
        CHECK (
            maintenance_interval_days IS NULL
            OR maintenance_interval_days > 0
        ),

    last_maintenance_date TEXT,
    next_maintenance_date TEXT,

    maintenance_notes TEXT,

    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 8. TRANSACTIONS
-- Business income and expenses
-- ==========================================

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    barber_id INTEGER,
    appointment_id INTEGER,

    transaction_type TEXT NOT NULL
        CHECK (transaction_type IN ('income', 'expense')),

    category TEXT NOT NULL,

    amount REAL NOT NULL
        CHECK (amount > 0),

    payment_method TEXT
        CHECK (
            payment_method IS NULL
            OR payment_method IN (
                'cash',
                'card',
                'transfer',
                'other'
            )
        ),

    description TEXT,

    transaction_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (barber_id)
        REFERENCES barbers(id)
        ON DELETE SET NULL,

    FOREIGN KEY (appointment_id)
        REFERENCES appointments(id)
        ON DELETE SET NULL
);

-- INDEXES
-- Improve query performance
-- ==========================================

CREATE INDEX IF NOT EXISTS idx_appointments_date
ON appointments(appointment_date);

CREATE INDEX IF NOT EXISTS idx_appointments_barber
ON appointments(barber_id);

CREATE INDEX IF NOT EXISTS idx_appointments_client
ON appointments(client_id);

CREATE INDEX IF NOT EXISTS idx_appointments_status
ON appointments(status);

CREATE INDEX IF NOT EXISTS idx_appointment_services_appointment
ON appointment_services(appointment_id);

CREATE INDEX IF NOT EXISTS idx_transactions_date
ON transactions(transaction_date);

CREATE INDEX IF NOT EXISTS idx_transactions_type
ON transactions(transaction_type);

CREATE INDEX IF NOT EXISTS idx_tools_maintenance
ON tools(next_maintenance_date);

"""
def initialize_database():
    """Create database tables and initialize settings."""

    connection = get_connection()

    try:
        connection.executescript(SCHEMA)

        # Create the single configuration record
        connection.execute("""
            INSERT OR IGNORE INTO settings (id)
            VALUES (1)
        """)

        connection.commit()

        print("Database initialized successfully.")

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
