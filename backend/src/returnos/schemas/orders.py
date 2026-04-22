from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from returnos.models.enums import OrderStatus


class OrderItemCreate(BaseModel):
    sku: str
    product_name: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0)
    metadata: dict = Field(default_factory=dict)


class OrderCreate(BaseModel):
    external_order_id: str
    customer_name: str
    customer_email: EmailStr
    currency: str = "USD"
    total_amount: float = Field(gt=0)
    items: list[OrderItemCreate]
    metadata: dict = Field(default_factory=dict)


class OrderItemRead(BaseModel):
    id: str
    sku: str
    product_name: str
    quantity: int
    unit_price: float
    metadata: dict = Field(alias="metadata_json")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class OrderRead(BaseModel):
    id: str
    external_order_id: str
    customer_name: str
    customer_email: EmailStr
    currency: str
    total_amount: float
    status: OrderStatus
    metadata: dict = Field(alias="metadata_json")
    created_at: datetime
    items: list[OrderItemRead]

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
