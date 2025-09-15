# models.py - Shared Pydantic models
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class BillBase(BaseModel):
    seller_pan: str
    buyer_pan: str
    fiscal_year: str
    buyer_name: Optional[str] = ""
    invoice_number: str
    invoice_date: str  # Format like "2074.07.06"
    total_sales: float
    taxable_sales_vat: float
    vat: float
    excisable_amount: float = 0.0
    excise: float = 0.0
    taxable_sales_hst: float = 0.0
    hst: float = 0.0
    amount_for_esf: float = 0.0
    esf: float = 0.0
    export_sales: float = 0.0
    tax_exempted_sales: float = 0.0

class BillCreate(BillBase):
    pass

class Bill(BillBase):
    id: int
    synced_with_ird: bool = False
    sync_response: Optional[str] = None
    datetime_client: datetime = datetime.now()

    class Config:
        from_attributes = True