from datetime import date
from fastapi import APIRouter, Depends, HTTPException

from dependencies import get_current_user_id
from models import SpendingCreate, SpendingGet, SpendingUpdate
from database import (
    create_spending,
    get_spendings,
    get_spending_by_id,
    update_spending,
    delete_spending,
    get_month_spendings,
)

router = APIRouter(prefix="/spendings")


@router.post("", response_model=SpendingGet, status_code=201)
def create_spending_route(spending: SpendingCreate, user_id: int = Depends(get_current_user_id)):

    spending_id = create_spending(
        user_id,
        spending.description,
        spending.category,
        str(spending.value),
        spending.date,
    )

    return SpendingGet(
        spending_id=spending_id,
        description=spending.description,
        category=spending.category,
        value=str(spending.value),
        date=spending.date,
    )


@router.get("", response_model=list[SpendingGet])
def get_spendings_route(
    start_date: date | None = None,
    end_date: date | None = None,
    category: str | None = None,
    user_id: int = Depends(get_current_user_id)
):
    
    rows = get_spendings(
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        category=category
    )

    spendings = [
        {
            "spending_id": row["spending_id"],
            "description": row["description"],
            "category": row["category"],
            "value": row["value"],
            "date": row["date"],
        }
        for row in rows
    ]

    return spendings


@router.get("/monthly_total")
def month_spendings_route(year: int, month: int, user_id: int = Depends(get_current_user_id)): 

    if month < 1 or month > 12:
        raise HTTPException(status_code=422, detail="Mês inválido")
    
    amounts = get_month_spendings(year, month, user_id)

    return {
        "year": year,
        "month": month,
        "total": amounts
    }


@router.get("/{spending_id}", response_model=SpendingGet)
def get_spending_by_id_route(spending_id: int, user_id: int = Depends(get_current_user_id)):

    row = get_spending_by_id(spending_id, user_id)
    if row:
        return {
            "spending_id": row["spending_id"],
            "description": row["description"],
            "category": row["category"],
            "value": row["value"],
            "date": row["date"],
        }

    else:
        raise HTTPException(status_code=404, detail="Gasto não encontrado")


@router.put("/{spending_id}", response_model=SpendingGet)
def update_spending_route(
    spending_id: int,
    spending_update: SpendingUpdate,
    user_id: int = Depends(get_current_user_id),
):

    spending = get_spending_by_id(spending_id, user_id)

    if spending is None:
        raise HTTPException(status_code=404, detail="Gasto não encontrado")

    new_date = spending_update.date or spending["date"]

    update_spending(
        spending_id=spending_id,
        user_id=user_id,
        description=spending_update.description,
        category=spending_update.category,
        value=str(spending_update.value),
        date=new_date,
    )

    return {
        "spending_id": spending_id,
        "description": spending_update.description,
        "category": spending_update.category,
        "value": spending_update.value,
        "date": new_date,
    }


@router.delete("/{spending_id}", status_code=204)
def delete_spending_route(spending_id: int, user_id: int = Depends(get_current_user_id)):

    rows_effected = delete_spending(spending_id, user_id)

    if rows_effected == 0:
        raise HTTPException(status_code=404, detail="Gasto não encontrado")