from pydantic import BaseModel, Field
from datetime import date
from typing import Literal
from decimal import Decimal


class Debt(BaseModel):
    person_name: str
    debt_type: Literal["borrowed", "lent"]
    amount: Decimal = Field(gt=0, decimal_places=2)
    debt_date: date
    due_date: date | None = None
    note: str | None = None  
    
class DebtUpdate(BaseModel):
    person_name: str | None = None
    debt_type: Literal["borrowed", "lent"] | None = None
    amount: Decimal | None = Field(
        default=None, gt=0, decimal_places=2
    )
    debt_date: date | None = None
    due_date: date | None = None
    note: str | None = None
    
    
class Repayment(BaseModel):
    amount: Decimal = Field(gt=0, decimal_places=2)
    payment_date: date
    


    