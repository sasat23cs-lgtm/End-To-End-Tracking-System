# End-to-End Tracking System for Dual-Use Chemicals

**Smart India Hackathon 2024** — a full-stack traceability platform that
tracks dual-use chemicals from manufacturing through to export, with
live sensor monitoring, role-based dashboards, analytics, and
automated alerting.

> This system tracks regulatory/administrative metadata only (batch
> IDs, quantities, locations, custody chain, sensor telemetry). It
> does not store or process chemical synthesis, formulation, or
> production-process information.

---

## 1. Project Overview

Dual-use chemicals require tight custody control from the moment
they're produced until they leave the country. This system gives every
stakeholder in that chain — manufacturer, warehouse, transporter,
customs, and export authority — a single, auditable source of truth:

- **Full traceability**: every batch gets a unique code + QR code, and
  every status change, stock movement, shipment, inspection, and
  export step is logged.
- **Live monitoring**: temperature, humidity, gas leakage, pressure,
  and motion sensors feed into an alert engine that flags breaches in
  real time (dashboard + email/SMS hooks).
- **Analytics**: inventory, shipment, export, and risk analytics
  surfaced as charts on every dashboard, plus ready-made Grafana
  dashboards for deeper monitoring.
- **RBAC**: six roles, each with a tailored dashboard and only the
  permissions relevant to their job.

## 2. Features

- JWT authentication with hashed passwords and role-based access control
- Chemical master data + batch management with QR code generation and RFID tag mapping
- Manufacturing, warehouse (with inventory + stock movement), transport (vehicles, drivers, GPS), customs, and export modules
- Sensor ingestion endpoint + threshold-based alert engine (dashboard, email, SMS stubs)
- Analytics endpoints powering Chart.js dashboards, plus 7 pre-built Grafana dashboards
- PDF and Excel report export
- Full audit log of every state-changing action
- Dark/light mode, responsive Bootstrap 5 UI, sidebar navigation per role

## 3. Architecture

```
Browser (Bootstrap5 + Chart.js + vanilla JS)
        │  fetch() → JSON
        ▼
Flask app (blueprints) ── JWT/RBAC ── SQLAlchemy ORM
        │                                   │
        ▼                                   ▼
  Jinja2 templates                     SQLite (tracker.db)
  (server-rendered dashboards)               │
                                              ▼
                                   Grafana (reads same SQLite file
                                   via the sqlite datasource plugin)
```

- **Backend**: Flask, organized as blueprints (one per module) registered from `backend/routes/__init__.py`.
- **Database**: SQLAlchemy models in `backend/models/`; see `database/schema.sql` for the equivalent raw SQL.
- **Frontend**: server-rendered Bootstrap 5 dashboards (`backend/templates/`) that call the JSON API with `fetch()`.
- **Sensors**: `sensors/simulator.py` posts synthetic readings to `/api/sensors` so the live-monitoring features can be demoed without real hardware.
- **Monitoring**: `grafana/` has provisioning configs + 7 dashboard JSON files pointed at the same SQLite database.

## 4. Folder Structure

```
End-To-End-Tracking-System/
├── backend/
│   ├── app.py                 # Flask app factory
│   ├── config.py               # env-driven configuration
│   ├── extensions.py           # db, jwt, cors, csrf singletons
│   ├── models/                 # 16 SQLAlchemy models (one file each)
│   ├── routes/                 # 11 API blueprints + views.py (pages)
│   ├── middleware/              # security headers, request guards
│   ├── utils/                   # RBAC decorators, audit log, QR/PDF/Excel, alert engine, notifier
│   ├── templates/               # Jinja2: base, login, dashboards/*, batches, track, alerts
│   └── static/                  # css/, js/, uploads/ (QR codes land here)
├── database/
│   └── schema.sql               # reference SQL schema
├── sensors/
│   └── simulator.py             # synthetic sensor data generator
├── grafana/
│   ├── dashboards/              # 7 dashboard JSON files
│   └── provisioning/            # datasource + dashboard provisioning yaml
├── docs/
│   └── API.md                   # full endpoint reference
├── requirements.txt
├── seed.py                      # creates tables + demo users/data
├── run.py                       # entry point
└── README.md
```

## 5. Installation

Requires Python 3.10+.

```bash
git clone <this-repo-url>
cd End-To-End-Tracking-System
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 6. Running the Project

```bash
# 1. Create the database and seed demo accounts/data (run once)
python seed.py

# 2. Start the Flask app
python run.py
```

The app is served at **http://localhost:5000**. Log in with any demo
account below (all share the password `ChangeMe@123`):

| Username | Role |
|---|---|
| `admin` | Admin |
| `manufacturer1` | Manufacturer |
| `warehouse1` | Warehouse Manager |
| `transport1` | Transport Operator |
| `customs1` | Customs Officer |
| `export1` | Export Officer |

### Optional: simulate live sensor data

```bash
python sensors/simulator.py --warehouse-id 1 --interval 5
```

### Optional: Grafana

```bash
grafana-cli plugins install frser-sqlite-datasource
# then point GF_PATHS_PROVISIONING at grafana/provisioning/
# (edit the `path` fields in grafana/provisioning/*/*.yaml to your
# absolute project path first)
```

## 7. Dependencies

See `requirements.txt`: Flask, Flask-SQLAlchemy, Flask-JWT-Extended,
Flask-CORS, Flask-WTF, qrcode, Pillow, reportlab, openpyxl, python-dotenv.

## 8. API Documentation

Full endpoint reference: [`docs/API.md`](docs/API.md).

## 9. Screenshots

_Add screenshots of the Admin, Manufacturer, Warehouse, Transport,
Customs, and Export dashboards here once the app is running._

- `docs/screenshots/admin-dashboard.png`
- `docs/screenshots/track-trace.png`
- `docs/screenshots/grafana-live-stats.png`

## 10. Security Notes

- Passwords hashed with Werkzeug's `generate_password_hash` (PBKDF2).
- JWT access + refresh tokens, delivered via both headers and httpOnly cookies.
- RBAC enforced per-endpoint via `@roles_required(...)`.
- CSRF double-submit protection on the JWT cookie flow; Flask-WTF CSRF protection available for any server-rendered forms.
- SQL injection protection via SQLAlchemy's parameterized queries (no raw string interpolation).
- Security headers (`X-Frame-Options`, `X-Content-Type-Options`, etc.) set on every response.
- Every create/update/delete/status-change action writes an `AuditLog` row with user, IP, and timestamp.

## 11. Future Enhancements

- Real SMTP/SMS provider integration (stubs are in `backend/utils/notifier.py`)
- Blockchain-anchored batch history for tamper-evident traceability
- Mobile app for on-the-ground QR/RFID scanning by field officers
- Predictive risk scoring using historical sensor + shipment data
- Multi-factor authentication for Admin and Export Officer roles

## 12. License

This project was built as a submission for Smart India Hackathon 2024
and is provided under the MIT License for educational and evaluation
purposes.
