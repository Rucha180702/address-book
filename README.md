# Address Book API

A RESTful address book API built with **FastAPI**, **SQLAlchemy**, and **SQLite**.
Supports creating, reading, updating, and deleting addresses, plus proximity-based search using geodesic distance.

---

## Features

- Full CRUD for addresses (name, street, city, state, country, postal code, coordinates)
- Coordinate validation (latitude: −90 to 90, longitude: −180 to 180)
- Search addresses within a given radius (in km) using accurate geodesic distance ([geopy](https://geopy.readthedocs.io/))
- SQLite persistence via SQLAlchemy ORM
- Structured logging throughout the application
- Auto-generated interactive API docs (Swagger UI at `/docs`)
- Paginated list endpoint
- Partial updates (PATCH-style via PUT)
- Environment-variable-based configuration
- Test suite with pytest + HTTPX

---

## Requirements

- Python 3.11+

---

## Setup & Running

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd address-book
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
# Edit .env if you want to change defaults (optional)
```

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

The API will be available at: `http://127.0.0.1:8000`

**To interact with the API, open the Swagger UI in your browser:**
```
http://127.0.0.1:8000/docs
```
Swagger UI lets you create, read, update, and delete addresses directly from the browser — no extra tools needed. Click any endpoint → "Try it out" → fill in the fields → "Execute".

---

## Running Tests

```bash
pytest tests/ -v
```

---

## API Endpoints

All routes are prefixed with `/api/v1`.

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/addresses/` | Create a new address |
| `GET` | `/api/v1/addresses/` | List all addresses (paginated) |
| `GET` | `/api/v1/addresses/{id}` | Get a single address by ID |
| `PUT` | `/api/v1/addresses/{id}` | Partially update an address |
| `DELETE` | `/api/v1/addresses/{id}` | Delete an address |
| `GET` | `/api/v1/addresses/nearby` | Find addresses within a given distance |

### Nearby search query parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `latitude` | float | Yes | Origin latitude (−90 to 90) |
| `longitude` | float | Yes | Origin longitude (−180 to 180) |
| `distance_km` | float | Yes | Search radius in kilometres (> 0) |

---

## Example Request

```bash
# Create an address
curl -X POST http://127.0.0.1:8000/api/v1/addresses/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Eastvantage HQ",
    "street": "3rd Avenue cor. 31st Street",
    "city": "Taguig",
    "state": "Metro Manila",
    "country": "Philippines",
    "postal_code": "1634",
    "latitude": 14.5547,
    "longitude": 121.0244
  }'

# Find all addresses within 10 km of BGC
curl "http://127.0.0.1:8000/api/v1/addresses/nearby?latitude=14.5547&longitude=121.0244&distance_km=10"
```

---

## Project Structure

```
address-book/
├── app/
│   ├── main.py          # FastAPI app, logging config, lifespan
│   ├── config.py        # Settings loaded from environment variables
│   ├── database.py      # SQLAlchemy engine, session, Base
│   ├── models.py        # ORM models
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── crud.py          # Database operations
│   └── routers/
│       └── addresses.py # Route handlers
├── tests/
│   └── test_addresses.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```
