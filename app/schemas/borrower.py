
from pydantic import BaseModel, ConfigDict, Field
from decimal import Decimal


class BorrowerCreate(BaseModel):
    tenant_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=20)
    loan_balance: Decimal = Field(default=Decimal("0.00"), ge=0)


class BorrowerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, min_length=10, max_length=20)
    loan_balance: Decimal | None = Field(default=None, ge=0)


class BorrowerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tenant_id: int
    name: str
    phone: str
    loan_balance: Decimal

