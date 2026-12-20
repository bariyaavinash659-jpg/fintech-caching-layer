
import time
import statistics

from app.core.database import SessionLocal
from app.core.cache import get_cache, set_cache
from app.services.borrower import Borrower

TENANT_ID = 1
BORROWER_ID = 2
ITERATIONS = 500

CACHE_KEY = f"borrower:{TENANT_ID}:{BORROWER_ID}"


def read_from_database():
    db = SessionLocal()

    try:
        borrower = db.query(Borrower).filter(
            Borrower.id == BORROWER_ID,
            Borrower.tenant_id == TENANT_ID
        ).first()

        if borrower is None:
            raise ValueError("Benchmark borrower not found")

        return {
            "id": borrower.id,
            "name": borrower.name,
            "loan_balance": str(borrower.loan_balance)
        }
    finally:
        db.close()


def measure(function):
    timings = []

    for _ in range(ITERATIONS):
        start = time.perf_counter()
        function()
        elapsed = time.perf_counter() - start
        timings.append(elapsed * 1000)

    timings.sort()

    return {
        "average": statistics.mean(timings),
        "p50": statistics.median(timings),
        "p95": timings[int(0.95 * (len(timings) - 1))],
        "ops_per_second": 1000 / statistics.mean(timings)
    }


# Warm the Redis cache using the database record.
borrower_data = read_from_database()
set_cache(CACHE_KEY, borrower_data)

print("\nStarting benchmark...")
print(f"Iterations: {ITERATIONS}")

database_results = measure(read_from_database)
cache_results = measure(lambda: get_cache(CACHE_KEY))

print("\n========== PERFORMANCE RESULTS ==========")

for name, result in [
    ("MYSQL - WITHOUT CACHE", database_results),
    ("REDIS - WITH CACHE", cache_results)
]:
    print(f"\n{name}")
    print(f"Average latency: {result['average']:.4f} ms")
    print(f"P50 latency:     {result['p50']:.4f} ms")
    print(f"P95 latency:     {result['p95']:.4f} ms")
    print(f"Operations/sec:  {result['ops_per_second']:.2f}")

speedup = database_results["average"] / cache_results["average"]

print("\n=========================================")
print(f"Average latency speedup: {speedup:.2f}x")
