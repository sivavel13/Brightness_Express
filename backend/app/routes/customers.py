"""Customer creation and lookup API routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..db_models import Customer
from ..models import CustomerCreate, CustomerOut

router = APIRouter(prefix="/api/customers", tags=["customers"])


@router.post("", response_model=CustomerOut, status_code=201)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)) -> CustomerOut:
    """Create a new customer profile in a database transaction."""
    with db.begin():
        customer = Customer(
            full_name=payload.full_name,
            mobile=payload.mobile,
            email=payload.email,
            address=payload.address,
            pincode=payload.pincode,
        )
        db.add(customer)
        db.flush()
    db.refresh(customer)
    return CustomerOut.model_validate(customer)


@router.get("", response_model=List[CustomerOut])
def list_customers(db: Session = Depends(get_db)) -> List[CustomerOut]:
    """Return all customers ordered from newest to oldest."""
    customers = db.scalars(select(Customer).order_by(Customer.id.desc())).all()
    return [CustomerOut.model_validate(c) for c in customers]


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, db: Session = Depends(get_db)) -> CustomerOut:
    """Return a customer by ID or 404 if not found."""
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerOut.model_validate(customer)
