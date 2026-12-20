
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import Base, engine
from app.core.cache import delete_cache

client = TestClient(app)


def test_borrower_cache_and_invalidation():
    Base.metadata.create_all(bind=engine)

    payload = {
        "tenant_id": 91,
        "name": "Cache Test Borrower",
        "phone": "9876500091",
        "loan_balance": "25000.00"
    }

    create_response = client.post("/borrowers/", json=payload)
    assert create_response.status_code == 200

    borrower_id = create_response.json()["id"]
    cache_key = f"borrower:91:{borrower_id}"
    delete_cache(cache_key)

    # First GET should read from MySQL.
    first = client.get(f"/borrowers/91/{borrower_id}")
    assert first.status_code == 200
    assert first.json()["source"] == "database"

    # Second GET should read from Redis.
    second = client.get(f"/borrowers/91/{borrower_id}")
    assert second.status_code == 200
    assert second.json()["source"] == "cache"

    # Update the balance.
    update = client.put(
        f"/borrowers/91/{borrower_id}",
        json={"loan_balance": "18000.00"}
    )
    assert update.status_code == 200

    # Next GET must fetch fresh data from MySQL.
    fresh = client.get(f"/borrowers/91/{borrower_id}")
    assert fresh.status_code == 200
    assert fresh.json()["source"] == "database"
    assert fresh.json()["data"]["loan_balance"] == "18000.00"

    # Clean up the test borrower.
    client.delete(f"/borrowers/91/{borrower_id}")


def test_borrower_tenant_isolation():
    response = client.get("/borrowers/92/2")

    assert response.status_code == 404
    assert response.json()["detail"] == "Borrower not found"
