# API Documentation

Base URL (local dev): `http://localhost:5000/api`

All endpoints except `/auth/login` require a JWT, sent either as an
`Authorization: Bearer <token>` header or via the httpOnly cookie set
at login. Endpoints that create/update/delete data additionally
enforce role-based access control (RBAC) — see the **Roles** column.

## Auth (`/api/auth`)

| Method | Path | Roles | Description |
|---|---|---|---|
| POST | `/login` | any | Log in with `username`/`email` + `password`. Returns access + refresh tokens. |
| POST | `/register` | admin | Create a new user account. |
| POST | `/refresh` | any (refresh token) | Exchange a refresh token for a new access token. |
| POST | `/logout` | authenticated | Clears JWT cookies, writes an audit log entry. |
| GET | `/me` | authenticated | Returns the current user's profile. |

## Chemicals (`/api/chemicals`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET | `` | any | List/search chemicals (`?q=`). |
| GET | `/<id>` | any | Get one chemical. |
| POST | `` | admin, manufacturer | Register a new chemical. |
| PUT | `/<id>` | admin, manufacturer | Update chemical info. |
| DELETE | `/<id>` | admin | Delete a chemical. |

## Batches (`/api/batches`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET | `` | any | List batches (`?status=`). |
| GET | `/<id>` | any | Get one batch. |
| GET | `/track/<batch_code>` | any | Full traceability lookup (inventory history, shipments, export records) — powers the QR/Track & Trace page. |
| POST | `` | admin, manufacturer | Create a batch; auto-generates a QR code. |
| PUT | `/<id>/status` | admin, manufacturer, warehouse_manager, transport_operator, customs_officer, export_officer | Update batch status along the supply chain. |
| DELETE | `/<id>` | admin | Delete a batch. |

## Warehouse (`/api/warehouse`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET | `` | any | List warehouses. |
| POST | `` | admin, warehouse_manager | Register a warehouse. |
| PUT | `/<id>` | admin, warehouse_manager | Update a warehouse. |
| GET | `/inventory` | any | List inventory/stock movements (`?warehouse_id=`). |
| POST | `/inventory` | admin, warehouse_manager | Record a stock movement (inbound/outbound/adjustment). |

## Transport (`/api/transport`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET/POST | `/vehicles` | any / admin, transport_operator | List / register vehicles. |
| GET/POST | `/drivers` | any / admin, transport_operator | List / register drivers. |
| GET/POST | `/shipments` | any / admin, transport_operator, warehouse_manager | List / create shipments. |
| PUT | `/shipments/<id>/status` | admin, transport_operator | Update shipment status. |
| GET/POST | `/shipments/<id>/gps` | any / admin, transport_operator | Read / append GPS log points. |

## Customs (`/api/customs`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET | `` | any | List customs reports (`?status=`). |
| POST | `` | admin, customs_officer | File an inspection report. |
| PUT | `/<id>/status` | admin, customs_officer | Move a report through pending → under_review → cleared/rejected. |

## Export (`/api/export`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET | `` | any | List export records (`?status=`). |
| POST | `` | admin, export_officer | Create an export request. |
| PUT | `/<id>/status` | admin, export_officer, customs_officer | Approve/reject/ship/deliver. |

## Sensors (`/api/sensors`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET | `` | any | List readings (`?type=`, `?warehouse_id=`, `?shipment_id=`, `?limit=`). |
| POST | `` | admin, warehouse_manager, transport_operator | Ingest a reading; automatically evaluated by the alert engine. |

## Alerts (`/api/alerts`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET | `` | any | List alerts (`?severity=`, `?resolved=`). |
| POST | `` | admin, warehouse_manager, transport_operator, customs_officer | Raise a manual alert. |
| PUT | `/<id>/resolve` | admin, warehouse_manager, transport_operator, customs_officer | Mark an alert resolved. |

## Dashboard analytics (`/api/dashboard`)

| Method | Path | Description |
|---|---|---|
| GET | `/summary` | KPI counters for the cards on every dashboard. |
| GET | `/batch-status-breakdown` | Batch counts grouped by status. |
| GET | `/inventory-by-warehouse` | Quantity totals per warehouse. |
| GET | `/shipment-status-breakdown` | Shipment counts grouped by status. |
| GET | `/export-by-country` | Export counts grouped by destination country. |
| GET | `/alert-trend` | Alert counts grouped by severity. |

## Reports (`/api/reports`)

| Method | Path | Roles | Description |
|---|---|---|---|
| GET | `/audit-logs` | admin | Last 500 audit log entries. |
| GET | `/export/pdf/<source>` | any | Download a PDF report. `source` ∈ `batches`, `shipments`, `exports`, `audit`. |
| GET | `/export/excel/<source>` | any | Download an Excel (.xlsx) report. Same `source` values. |

---

### Example: login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "ChangeMe@123"}'
```

### Example: create a batch (as manufacturer1)

```bash
curl -X POST http://localhost:5000/api/batches \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"chemical_id": 1, "factory_id": 1, "quantity": 500, "unit": "kg"}'
```
