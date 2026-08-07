from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud, schemas, services
from ..dependencies import get_db, get_current_user

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.post("", response_model=schemas.ExpenseOut, status_code=status.HTTP_201_CREATED)
def create_expense(
    expense: schemas.ExpenseCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.create_expense(db, expense, current_user.id)


@router.get("", response_model=list[schemas.ExpenseOut])
def list_expenses(
    category: str | None = None,
    start_date=None,
    end_date=None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return crud.get_expenses(db, current_user.id, category, start_date, end_date)


@router.put("/{expense_id}", response_model=schemas.ExpenseOut)
def update_expense(
    expense_id: int,
    expense_update: schemas.ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    updated = crud.update_expense(db, expense_id, current_user.id, expense_update)
    if not updated:
        raise HTTPException(status_code=404, detail="Expense not found")
    return updated


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    deleted = crud.delete_expense(db, expense_id, current_user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Expense not found")
    return None


@router.get("/summary", response_model=schemas.SummaryOut)
def summary(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = crud.get_summary(db, current_user.id)
    data["insight"] = services.build_insight(data)
    return data