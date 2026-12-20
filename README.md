# FinTech Caching Layer

A high-performance caching layer for a micro-lending application, built using **Python, FastAPI, Redis-compatible Memurai, and MySQL**.

## 1. Project Overview

This project demonstrates how Redis caching can reduce database read latency in a FinTech application serving small shop owners.

It uses the **Cache-Aside Pattern**:
- Check Redis before querying MySQL.
- Return cached data when available.
- Fetch from MySQL on a cache miss.
- Store fetched data in Redis with a 300-second TTL.
- Invalidate the cache after borrower updates or deletion.

## 2. Technology Stack

- Python 3.14
- FastAPI
- Redis-compatible Memurai
- MySQL 8.0
- SQLAlchemy
- Pytest
- k6

## 3. Project Structure

```text
fintech-caching-layer/
├── app/
│   ├── api/
│   ├── core/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── docs/
│   └── design.md
├── load_tests/
│   ├── benchmark.py
│   ├── http_load_test.js
│   ├── k6-results-final.json
│   └── k6-results.json
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

## 4. Setup Instructions

### Clone the repository

```bash
git clone https://github.com/bariyaavinash659-jpg/fintech-caching-layer.git
cd fintech-caching-layer
```

### Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=mysql+pymysql://fintech_app:YOUR_PASSWORD@localhost:3306/fintech_cache_db
REDIS_URL=redis://127.0.0.1:6379/0
CACHE_TTL=300
APP_NAME=FinTech Caching Layer
```

Replace `YOUR_PASSWORD` with your local MySQL application-user password. Never commit `.env` to GitHub.

Ensure MySQL and Memurai/Redis are running.

## 5. Run the Application

```powershell
python -m uvicorn app.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

## 6. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/borrowers/` | Create borrower |
| GET | `/borrowers/{tenant_id}/{borrower_id}` | Retrieve borrower |
| PUT | `/borrowers/{tenant_id}/{borrower_id}` | Update borrower |
| DELETE | `/borrowers/{tenant_id}/{borrower_id}` | Delete borrower |
| GET | `/health` | Health check |

## 7. Run Automated Tests

```powershell
python -m pytest -v
```

Current result: **5 passed, 0 failed**.

Tests cover cache operations, tenant-specific cache keys, borrower retrieval, and cache invalidation after updates.

## 8. Performance Results

### MySQL vs Redis data-access benchmark

| Metric | MySQL | Redis |
|---|---:|---:|
| Average latency | 0.9104 ms | 0.0686 ms |
| P50 latency | 0.8890 ms | 0.0616 ms |
| P95 latency | 1.3343 ms | 0.0849 ms |
| Operations/sec | 1,098.44 | 14,585.47 |

**Average latency improvement: 13.28×**

This is a local data-access microbenchmark, not a full HTTP endpoint comparison.

### k6 HTTP load test

| Metric | Result |
|---|---:|
| Virtual users (maximum) | 20 |
| HTTP requests | 1,339 |
| Completed iterations | 1,337 |
| Average response time | 3.16 ms |
| P95 response time | 6.66 ms |
| HTTP failures | 0 |
| Failed checks | 0 |
| Throughput | 11.11 requests/sec |

Run the load test:

```powershell
& "C:\Program Files\k6\k6.exe" run --summary-export=load_tests/k6-results-final.json load_tests/http_load_test.js
```

## 9. Design Documentation

Detailed architecture, cache strategy, invalidation, trade-offs, performance analysis, and 10× capacity planning are available in:

`docs/design.md`

## 10. Limitations and Future Improvements

- Add authenticated tenant identity and stronger tenant isolation.
- Add cache fail-open behavior when Redis is unavailable.
- Introduce Redis monitoring and metrics.
- Test with higher concurrency and production-like infrastructure.
- Consider distributed invalidation and cache stampede protection.

## 11. Author

**Avinash Bariya**

GitHub: https://github.com/bariyaavinash659-jpg

---

*Educational project: FinTech Caching Layer — System Design and Performance.*