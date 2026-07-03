# InventoryHub — Backend

Flask REST API with JWT authentication and MySQL.

---

## Setup & Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env`:

```env
DB_NAME=inventoryhub_db
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
JWT_SECRET_KEY=your_secret_key
JWT_TIMEOUT=15
```

```bash
python run.py
```

Server runs at `http://localhost:5000`

---

## Auth

All protected routes require:

```
Authorization: Bearer <access_token>
```

---

## API Reference

### Auth

#### POST `/api/auth/register`
```json
// Request
{ "email": "user@example.com", "password": "Pass@123" }

// 201
{ "message": "User registered successfully.", "user": { "id": 1, "email": "user@example.com", "role": "staff" } }

// 400
{ "errors": ["email is required."] }
```

#### POST `/api/auth/login`
```json
// Request
{ "email": "user@example.com", "password": "Pass@123" }

// 200
{ "message": "Login successful.", "access_token": "<jwt>", "user": { "id": 1, "email": "user@example.com", "role": "staff" } }

// 401
{ "error": "Invalid email or password." }
```

---

### Products `🔒 JWT required (write)`

#### GET `/api/products/`
```json
// 200
{ "products": [ { "id": 1, "name": "Widget", "sku": "WG-001", "price": 9.99, "quantity": 50, "category": "Tools", "manufacturer": "Acme", "low_stock_threshold": 10, "is_low_stock": false } ] }
```

#### GET `/api/products/<id>`
```json
// 200
{ "product": { "id": 1, "name": "Widget", ... } }

// 404
{ "error": "Product not found." }
```

#### POST `/api/products/` 🔒
```json
// Request
{ "name": "Widget", "sku": "WG-001", "price": 9.99, "quantity": 50, "category": "Tools", "manufacturer": "Acme", "low_stock_threshold": 10 }

// 201
{ "message": "Product created successfully.", "product": { ... } }

// 409
{ "error": "A product with this SKU already exists." }
```

#### PUT `/api/products/<id>` 🔒
```json
// Request (send only fields to update)
{ "price": 12.99, "quantity": 80 }

// 200
{ "message": "Product updated successfully.", "product": { ... } }
```

#### DELETE `/api/products/<id>` 🔒
```json
// 200
{ "message": "Product deleted successfully." }
```

#### POST `/api/products/<id>/restock` 🔒
```json
// Request
{ "quantity": 25 }

// 200
{ "message": "Product restocked successfully.", "product": { ... } }
```

---

### Sales `🔒 JWT required`

#### POST `/api/sales/`
```json
// Request
{ "items": [ { "product_id": 1, "quantity": 3 }, { "product_id": 2, "quantity": 1 } ] }

// 201
{ "message": "Sale recorded successfully.", "sale": { "id": 1, "staff_id": 1, "total_amount": 34.96, "created_at": "...", "items": [ ... ] } }

// 400
{ "error": "Insufficient stock for 'Widget'. Available: 2." }
```

#### GET `/api/sales/`
```json
// Optional query params: ?start_date=2025-01-01&end_date=2025-12-31

// 200
{ "sales": [ { "id": 1, "total_amount": 34.96, "created_at": "...", "items": [ { "product_name": "Widget", "quantity": 3, "unit_price": 9.99, "subtotal": 29.97 } ] } ] }
```

#### GET `/api/sales/<id>`
```json
// 200
{ "sale": { "id": 1, "total_amount": 34.96, "items": [ ... ] } }
```

---

### Dashboard `🔒 JWT required`

#### GET `/api/dashboard/`
```json
// 200
{
  "total_revenue": 1284.50,
  "units_sold": 312,
  "total_sales": 47,
  "low_stock_count": 3,
  "low_stock_items": [ { "id": 2, "name": "Bolt", "quantity": 4, "low_stock_threshold": 10, "is_low_stock": true } ]
}
```

---

## Error Responses

| Status | Shape |
|--------|-------|
| 400 | `{ "error": "..." }` or `{ "errors": ["...", "..."] }` |
| 401 | `{ "error": "Invalid email or password." }` |
| 403 | `{ "error": "Access forbidden: insufficient permissions." }` |
| 404 | `{ "error": "... not found." }` |
| 409 | `{ "error": "... already exists." }` |
| 500 | `{ "error": "An internal server error occurred." }` |
| 503 | `{ "error": "MySQL server is not running or not reachable." }` |
