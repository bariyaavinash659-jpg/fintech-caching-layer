
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal

from app.core.database import get_db
from app.core.cache import get_cache, set_cache, delete_cache
from app.services.borrower import Borrower
from app.schemas.borrower import (
    BorrowerCreate,
    BorrowerUpdate,
    BorrowerResponse
)

router = APIRouter(prefix="/borrowers", tags=["Borrowers"])


@router.post("/", response_model=BorrowerResponse)
def create_borrower(
    data: BorrowerCreate,
    db: Session = Depends(get_db)
):
    borrower = Borrower(
        tenant_id=data.tenant_id,
        name=data.name,
        phone=data.phone,
        loan_balance=data.loan_balance
    )

    db.add(borrower)
    db.commit()
    db.refresh(borrower)

    return borrower


@router.get("/{tenant_id}/{borrower_id}")
def get_borrower(
    tenant_id: int,
    borrower_id: int,
    db: Session = Depends(get_db)
):
    cache_key = f"borrower:{tenant_id}:{borrower_id}"

    cached_data = get_cache(cache_key)

    if cached_data is not None:
        return {"source": "cache", "data": cached_data}

    borrower = db.query(Borrower).filter(
        Borrower.id == borrower_id,
        Borrower.tenant_id == tenant_id
    ).first()

    if borrower is None:
        raise HTTPException(status_code=404, detail="Borrower not found")

    borrower_data = {
        "id": borrower.id,
        "tenant_id": borrower.tenant_id,
        "name": borrower.name,
        "phone": borrower.phone,
        "loan_balance": str(borrower.loan_balance)
    }

    set_cache(cache_key, borrower_data)

    return {"source": "database", "data": borrower_data}


@router.put("/{tenant_id}/{borrower_id}")
def update_borrower(
    tenant_id: int,
    borrower_id: int,
    data: BorrowerUpdate,
    db: Session = Depends(get_db)
):
    borrower = db.query(Borrower).filter(
        Borrower.id == borrower_id,
        Borrower.tenant_id == tenant_id
    ).first()

    if borrower is None:
        raise HTTPException(status_code=404, detail="Borrower not found")

    update_data = data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(borrower, key, value)

    db.commit()
    db.refresh(borrower)

    delete_cache(f"borrower:{tenant_id}:{borrower_id}")

    return {"message": "Borrower updated successfully"}


@router.delete("/{tenant_id}/{borrower_id}")
def delete_borrower(
    tenant_id: int,
    borrower_id: int,
    db: Session = Depends(get_db)
):
    borrower = db.query(Borrower).filter(
        Borrower.id == borrower_id,
        Borrower.tenant_id == tenant_id
    ).first()

    if borrower is None:
        raise HTTPException(status_code=404, detail="Borrower not found")

    db.delete(borrower)
    db.commit()

    delete_cache(f"borrower:{tenant_id}:{borrower_id}")

    return {"message": "Borrower deleted successfully"}
