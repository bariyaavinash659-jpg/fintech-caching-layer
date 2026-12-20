
from app.core.cache import (
    set_cache,
    get_cache,
    delete_cache,
)


def test_cache_set_and_get():
    key = "test:borrower:1"

    data = {
        "id": 1,
        "name": "Rahul Patel",
        "loan_balance": "18000.00"
    }

    set_cache(key, data)

    assert get_cache(key) == data

    delete_cache(key)


def test_cache_invalidation():
    key = "test:borrower:2"

    set_cache(key, {"loan_balance": "25000.00"})

    assert get_cache(key)["loan_balance"] == "25000.00"

    delete_cache(key)

    assert get_cache(key) is None


def test_tenant_specific_cache_keys():
    tenant_1_key = "borrower:1:2"
    tenant_2_key = "borrower:2:2"

    set_cache(tenant_1_key, {"tenant_id": 1})
    set_cache(tenant_2_key, {"tenant_id": 2})

    assert get_cache(tenant_1_key)["tenant_id"] == 1
    assert get_cache(tenant_2_key)["tenant_id"] == 2

    delete_cache(tenant_1_key)
    delete_cache(tenant_2_key)
