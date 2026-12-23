"""Pydantic schemas for the Brightness Express storefront API."""

from datetime import datetime
import re
from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")
PINCODE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\s-]{2,10}[A-Za-z0-9]$")


class SlideOut(BaseModel):
    """Hero carousel slide returned by GET /api/slides."""

    id: int
    title: str
    text: str
    cta: str
    to: str
    image: str
    fullBanner: bool = False
    alt: str = ""


class CategoryOut(BaseModel):
    """Storefront category returned by GET /api/categories."""

    id: str
    name: str
    image: str


class SpecificationOut(BaseModel):
    """Single key-value specification entry on a product."""

    label: str
    value: str


class ProductOut(BaseModel):
    """Product record returned by GET /api/products and /api/products/{id}."""

    id: str
    productCode: Optional[str] = None
    name: str
    brand: str
    categoryId: str
    categoryPath: str
    productType: str
    packSize: Optional[str] = None
    variant: Optional[str] = None
    fragrance: Optional[str] = None
    flavour: Optional[str] = None
    colour: Optional[str] = None
    shade: Optional[str] = None
    image: str
    actualPrice: Optional[float] = None
    sellingPrice: Optional[float] = None
    price: float
    originalPrice: Optional[float] = None
    rating: Optional[float] = None
    offerActive: bool = False
    featured: bool = False
    description: str
    features: List[str] = Field(default_factory=list)
    fullDescription: List[str] = Field(default_factory=list)
    specifications: List[SpecificationOut] = Field(default_factory=list)
    keywords: str = ""


class NewsletterIn(BaseModel):
    """Request payload for POST /api/newsletter/subscribe."""

    email: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_PATTERN.match(cleaned):
            raise ValueError("Enter a valid email address, like name@example.com.")
        return cleaned


class NewsletterOut(BaseModel):
    """Response payload for POST /api/newsletter/subscribe."""

    ok: bool = True
    email: str
    message: str
    alreadySubscribed: bool = False


class CustomerCreate(BaseModel):
    """Request payload for creating a customer record."""

    full_name: str = Field(..., min_length=2, max_length=150)
    mobile: str = Field(..., min_length=7, max_length=20)
    email: str = Field(..., max_length=255)
    address: str = Field(..., min_length=5, max_length=500)
    pincode: str = Field(..., min_length=4, max_length=12)

    @field_validator("full_name", "address")
    @classmethod
    def validate_nonempty_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, value: str) -> str:
        cleaned = value.strip()
        digits = re.sub(r"\D", "", cleaned)
        if not (7 <= len(digits) <= 15):
            raise ValueError("Enter a valid mobile number with 7 to 15 digits.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_customer_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_PATTERN.match(cleaned):
            raise ValueError("Enter a valid email address, like name@example.com.")
        return cleaned

    @field_validator("pincode")
    @classmethod
    def validate_pincode(cls, value: str) -> str:
        cleaned = value.strip()
        if not PINCODE_PATTERN.match(cleaned):
            raise ValueError("Enter a valid postal/pincode.")
        return cleaned


class CustomerOut(BaseModel):
    """Customer profile returned by customer and order endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    mobile: str
    email: str
    address: str
    pincode: str
    created_at: datetime


class OrderItemIn(BaseModel):
    """Single item requested in POST /api/orders."""

    product_id: str = Field(..., min_length=1, max_length=120)
    quantity: int = Field(..., ge=1, le=99)

    @field_validator("product_id")
    @classmethod
    def validate_product_id(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("product_id cannot be blank.")
        return cleaned


class OrderCreate(BaseModel):
    """Request payload for POST /api/orders."""

    customer_id: Optional[int] = Field(default=None, gt=0)
    customer: Optional[CustomerCreate] = None
    items: List[OrderItemIn] = Field(..., min_length=1)
    payment_method: Literal["cash_on_delivery", "pay_on_delivery"] = "cash_on_delivery"

    @model_validator(mode="after")
    def validate_customer_source(self) -> "OrderCreate":
        if self.customer_id is None and self.customer is None:
            raise ValueError("Provide either customer_id or customer details.")
        if self.customer_id is not None and self.customer is not None:
            raise ValueError("Provide either customer_id or customer details, not both.")
        return self


class OrderItemOut(BaseModel):
    """Persisted order item returned in order responses."""

    id: int
    product_id: str
    product_code: Optional[str] = None
    product_name: str
    quantity: int
    unit_price: float
    subtotal: float


class PaymentOut(BaseModel):
    """Persisted payment record returned in order responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    payment_method: str
    payment_status: str
    amount: float
    transaction_reference: Optional[str] = None
    created_at: datetime


class OrderOut(BaseModel):
    """Complete order response with customer, items, and payment record."""

    id: int
    order_number: str
    customer_id: int
    customer: CustomerOut
    subtotal: float
    delivery_charge: float
    total_amount: float
    order_status: str
    created_at: datetime
    items: List[OrderItemOut]
    payment: PaymentOut
