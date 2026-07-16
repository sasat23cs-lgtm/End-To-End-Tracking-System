-- ============================================================
-- End-to-End Tracking System for Dual-Use Chemicals
-- Reference SQL schema (SQLite dialect)
--
-- NOTE: In the running application these tables are created
-- automatically by SQLAlchemy (see backend/models/*.py) when you run
-- `python seed.py`. This file is provided so the schema can be
-- reviewed, diagrammed, or imported into another SQLite tool without
-- starting the Flask app.
-- ============================================================

PRAGMA foreign_keys = ON;

CREATE TABLE roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) UNIQUE NOT NULL,
    description VARCHAR(255)
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    username VARCHAR(80) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    role_id INTEGER NOT NULL REFERENCES roles(id),
    is_active BOOLEAN DEFAULT 1 NOT NULL,
    created_at DATETIME,
    last_login_at DATETIME
);

CREATE TABLE factories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,
    license_number VARCHAR(100) UNIQUE NOT NULL,
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'India',
    contact_person VARCHAR(120),
    contact_phone VARCHAR(20),
    manager_id INTEGER REFERENCES users(id),
    created_at DATETIME
);

-- Regulatory/administrative metadata only: name, CAS number, schedule
-- category, handling class, unit of measure. No synthesis, formulation,
-- or production-process data is stored here or anywhere in this system.
CREATE TABLE chemicals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,
    cas_number VARCHAR(50),
    category VARCHAR(100),
    unit_of_measure VARCHAR(20) DEFAULT 'kg',
    handling_class VARCHAR(50),
    description TEXT,
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME
);

CREATE TABLE chemical_batches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_code VARCHAR(64) UNIQUE NOT NULL,
    chemical_id INTEGER NOT NULL REFERENCES chemicals(id),
    factory_id INTEGER NOT NULL REFERENCES factories(id),
    quantity FLOAT NOT NULL,
    unit VARCHAR(20) DEFAULT 'kg',
    status VARCHAR(30) DEFAULT 'created',
    qr_code_path VARCHAR(255),
    rfid_tag VARCHAR(100) UNIQUE,
    produced_at DATETIME,
    expiry_at DATETIME,
    created_by_id INTEGER REFERENCES users(id)
);

CREATE TABLE warehouses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,
    location VARCHAR(255),
    city VARCHAR(100),
    capacity FLOAT,
    manager_id INTEGER REFERENCES users(id),
    latitude FLOAT,
    longitude FLOAT,
    created_at DATETIME
);

CREATE TABLE inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    warehouse_id INTEGER NOT NULL REFERENCES warehouses(id),
    batch_id INTEGER NOT NULL REFERENCES chemical_batches(id),
    quantity FLOAT NOT NULL,
    movement_type VARCHAR(20) DEFAULT 'inbound',
    remarks VARCHAR(255),
    recorded_at DATETIME
);

CREATE TABLE vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    registration_number VARCHAR(50) UNIQUE NOT NULL,
    vehicle_type VARCHAR(50),
    capacity FLOAT,
    status VARCHAR(30) DEFAULT 'available',
    created_at DATETIME
);

CREATE TABLE drivers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name VARCHAR(120) NOT NULL,
    license_number VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    vehicle_id INTEGER REFERENCES vehicles(id),
    user_id INTEGER REFERENCES users(id)
);

CREATE TABLE shipments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tracking_code VARCHAR(64) UNIQUE NOT NULL,
    batch_id INTEGER NOT NULL REFERENCES chemical_batches(id),
    vehicle_id INTEGER REFERENCES vehicles(id),
    driver_id INTEGER REFERENCES drivers(id),
    origin VARCHAR(255),
    destination VARCHAR(255),
    status VARCHAR(30) DEFAULT 'scheduled',
    dispatched_at DATETIME,
    delivered_at DATETIME,
    created_at DATETIME
);

CREATE TABLE gps_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    shipment_id INTEGER NOT NULL REFERENCES shipments(id),
    latitude FLOAT NOT NULL,
    longitude FLOAT NOT NULL,
    speed_kmph FLOAT,
    recorded_at DATETIME
);

CREATE TABLE sensor_readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    warehouse_id INTEGER REFERENCES warehouses(id),
    shipment_id INTEGER REFERENCES shipments(id),
    sensor_type VARCHAR(30) NOT NULL,  -- temperature | humidity | gas_leakage | pressure | motion
    value FLOAT NOT NULL,
    unit VARCHAR(20),
    recorded_at DATETIME
);

CREATE TABLE alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(150) NOT NULL,
    message VARCHAR(500) NOT NULL,
    severity VARCHAR(20) DEFAULT 'info',  -- info | warning | critical
    source VARCHAR(50),
    sensor_reading_id INTEGER REFERENCES sensor_readings(id),
    warehouse_id INTEGER REFERENCES warehouses(id),
    shipment_id INTEGER REFERENCES shipments(id),
    is_resolved BOOLEAN DEFAULT 0,
    resolved_by_id INTEGER REFERENCES users(id),
    resolved_at DATETIME,
    email_sent BOOLEAN DEFAULT 0,
    sms_sent BOOLEAN DEFAULT 0,
    created_at DATETIME
);

CREATE TABLE customs_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id INTEGER NOT NULL REFERENCES chemical_batches(id),
    inspector_id INTEGER REFERENCES users(id),
    inspection_notes TEXT,
    status VARCHAR(30) DEFAULT 'pending',  -- pending | under_review | cleared | rejected
    clearance_number VARCHAR(100),
    inspected_at DATETIME,
    cleared_at DATETIME
);

CREATE TABLE export_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    export_code VARCHAR(64) UNIQUE NOT NULL,
    batch_id INTEGER NOT NULL REFERENCES chemical_batches(id),
    destination_country VARCHAR(100) NOT NULL,
    consignee_name VARCHAR(150),
    manifest_reference VARCHAR(150),
    requested_by_id INTEGER REFERENCES users(id),
    approved_by_id INTEGER REFERENCES users(id),
    status VARCHAR(30) DEFAULT 'requested',  -- requested | approved | rejected | shipped | delivered
    requested_at DATETIME,
    approved_at DATETIME,
    delivery_confirmed_at DATETIME
);

CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50),
    entity_id INTEGER,
    details TEXT,
    ip_address VARCHAR(64),
    created_at DATETIME
);

-- Helpful indexes beyond the implicit primary-key ones
CREATE INDEX idx_batches_status ON chemical_batches(status);
CREATE INDEX idx_shipments_status ON shipments(status);
CREATE INDEX idx_sensor_readings_type_time ON sensor_readings(sensor_type, recorded_at);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
