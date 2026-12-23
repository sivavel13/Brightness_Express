"""Order creation and retrieval API routes with trusted backend pricing."""

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import secrets
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..db_models import Customer, Order, OrderItem, Payment, Product
from ..models import CustomerOut, OrderCreate, OrderItemOut, OrderOut, PaymentOut

router = APIRouter(prefix="/api/orders", tags=["orders"])

FREE_DELIVERY_THRESHOLD = Decimal("999.00")
STANDARD_DELIVERY_CHARGE = Decimal("49.00")
MAX_ITEM_QUANTITY = 99


def _money(value: float) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _trusted_unit_price(product: Product) -> Decimal:
    raw = product.selling_price if product.selling_price is not None else product.price
    if raw is None or raw < 0:
        raise HTTPException(
            status_code=400,
            detail=f"Product '{product.id}' does not have a valid price configured.",
        )
    return _money(raw)


def _generate_order_number(db: Session) -> str:
    """Generate a unique human-readable order number."""
    date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
    for _ in range(5):
        candidate = f"BE-{date_part}-{secrets.token_hex(3).upper()}"
        exists = db.scalar(select(Order.id).where(Order.order_number == candidate))
        if exists is None:
            return candidate
    raise HTTPException(status_code=500, detail="Could not generate unique order number.")


def _serialize_order(order: Order) -> OrderOut:
    if not order.payments:
        raise HTTPException(status_code=500, detail="Order payment record is missing.")
    payment = order.payments[0]
    return OrderOut(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        customer=CustomerOut.model_validate(order.customer),
        subtotal=float(order.subtotal),
        delivery_charge=float(order.delivery_charge),
        total_amount=float(order.total_amount),
        order_status=order.order_status,
        created_at=order.created_at,
        items=[
            OrderItemOut(
                id=item.id,
                product_id=item.product_id,
                product_code=item.product.product_code if item.product else None,
                product_name=item.product.name if item.product else item.product_id,
                quantity=item.quantity,
                unit_price=float(item.unit_price),
                subtotal=float(item.subtotal),
            )
            for item in order.items
        ],
        payment=PaymentOut.model_validate(payment),
    )


@router.post("", response_model=OrderOut, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)) -> OrderOut:
    """Create an order, order items, and pending payment record atomically."""
    with db.begin():
        if payload.customer_id is not None:
            customer = db.get(Customer, payload.customer_id)
            if customer is None:
                raise HTTPException(status_code=404, detail="Customer not found")
        else:
            c_in = payload.customer
            assert c_in is not None
            customer = Customer(
                full_name=c_in.full_name,
                mobile=c_in.mobile,
                email=c_in.email,
                address=c_in.address,
                pincode=c_in.pincode,
            )
            db.add(customer)
            db.flush()

        # Merge duplicate product references while enforcing per-product quantity bounds.
        merged_quantities: Dict[str, int] = {}
        resolved_products: Dict[str, Product] = {}

        for line in payload.items:
            product = db.scalar(
                select(Product).where(
                    (Product.id == line.product_id)
                    | (func.upper(Product.product_code) == line.product_id.upper())
                )
            )
            if product is None:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid product ID: {line.product_id}",
                )

            next_qty = merged_quantities.get(product.id, 0) + line.quantity
            if next_qty > MAX_ITEM_QUANTITY:
                raise HTTPException(
                    status_code=400,
                    detail=f"Quantity for product '{product.id}' cannot exceed {MAX_ITEM_QUANTITY}.",
                )
            merged_quantities[product.id] = next_qty
            resolved_products[product.id] = product

        order_items: List[OrderItem] = []
        subtotal = Decimal("0.00")

        for product_id, quantity in merged_quantities.items():
            product = resolved_products[product_id]
            unit_price = _trusted_unit_price(product)
            line_subtotal = (unit_price * quantity).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            subtotal += line_subtotal
            order_items.append(
                OrderItem(
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=unit_price,
                    subtotal=line_subtotal,
                )
            )

        delivery_charge = (
            Decimal("0.00")
            if subtotal >= FREE_DELIVERY_THRESHOLD
            else STANDARD_DELIVERY_CHARGE
        )
        total_amount = subtotal + delivery_charge

        order = Order(
            order_number=_generate_order_number(db),
            customer_id=customer.id,
            subtotal=subtotal,
            delivery_charge=delivery_charge,
            total_amount=total_amount,
            order_status="pending",
            items=order_items,
        )
        db.add(order)
        db.flush()

        payment = Payment(
            order_id=order.id,
            payment_method=payload.payment_method,
            payment_status="pending",
            amount=total_amount,
            transaction_reference=None,
        )
        db.add(payment)
        db.flush()
        order_id = order.id

    loaded = db.scalar(
        select(Order)
        .options(
            selectinload(Order.customer),
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.payments),
        )
        .where(Order.id == order_id)
    )
    assert loaded is not None
    return _serialize_order(loaded)


@router.get("", response_model=List[OrderOut])
def list_orders(
    customer_id: Optional[int] = Query(default=None, gt=0),
    db: Session = Depends(get_db),
) -> List[OrderOut]:
    """Return orders ordered from newest to oldest, optionally filtered by customer_id."""
    stmt = (
        select(Order)
        .options(
            selectinload(Order.customer),
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.payments),
        )
        .order_by(Order.id.desc())
    )
    if customer_id is not None:
        stmt = stmt.where(Order.customer_id == customer_id)

    orders = db.scalars(stmt).all()
    return [_serialize_order(o) for o in orders]


@router.get("/{order_ref}", response_model=OrderOut)
def get_order(order_ref: str, db: Session = Depends(get_db)) -> OrderOut:
    """Return an order by order_number (e.g. BE-20261223-A1B2C3) or numeric ID."""
    stmt = select(Order).options(
        selectinload(Order.customer),
        selectinload(Order.items).selectinload(OrderItem.product),
        selectinload(Order.payments),
    )
    if order_ref.isdigit():
        stmt = stmt.where((Order.id == int(order_ref)) | (func.upper(Order.order_number) == order_ref.upper()))
    else:
        stmt = stmt.where(func.upper(Order.order_number) == order_ref.upper())

    order = db.scalar(stmt)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return _serialize_order(order)
