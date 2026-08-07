from sqlalchemy import func
from sqlalchemy.orm import Session

from . import models, schemas
from .auth import hash_password


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(
        email=user.email,
        hashed_password=hash_password(user.password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def create_expense(db: Session, expense: schemas.ExpenseCreate, owner_id: int):
    db_expense = models.Expense(
        **expense.model_dump(),
        owner_id=owner_id,
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense


def get_expenses(
    db: Session,
    owner_id: int,
    category: str | None = None,
    start_date=None,
    end_date=None,
):
    query = db.query(models.Expense).filter(models.Expense.owner_id == owner_id)

    if category:
        query = query.filter(models.Expense.category == category)

    if start_date:
        query = query.filter(models.Expense.date >= start_date)

    if end_date:
        query = query.filter(models.Expense.date <= end_date)

    return query.order_by(models.Expense.date.desc(), models.Expense.id.desc()).all()


def get_expense_by_id(db: Session, expense_id: int, owner_id: int):
    return (
        db.query(models.Expense)
        .filter(models.Expense.id == expense_id, models.Expense.owner_id == owner_id)
        .first()
    )


def update_expense(
    db: Session,
    expense_id: int,
    owner_id: int,
    expense_update: schemas.ExpenseUpdate,
):
    db_expense = get_expense_by_id(db, expense_id, owner_id)
    if not db_expense:
        return None

    updates = expense_update.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(db_expense, field, value)

    db.commit()
    db.refresh(db_expense)
    return db_expense


def delete_expense(db: Session, expense_id: int, owner_id: int):
    db_expense = get_expense_by_id(db, expense_id, owner_id)
    if not db_expense:
        return None

    db.delete(db_expense)
    db.commit()
    return db_expense


def get_summary(db: Session, owner_id: int):
    total_spent = (
        db.query(func.coalesce(func.sum(models.Expense.amount), 0.0))
        .filter(models.Expense.owner_id == owner_id)
        .scalar()
    )

    by_category_rows = (
        db.query(
            models.Expense.category,
            func.coalesce(func.sum(models.Expense.amount), 0.0),
        )
        .filter(models.Expense.owner_id == owner_id)
        .group_by(models.Expense.category)
        .all()
    )

    month_expr = func.date_trunc("month", models.Expense.date)
    monthly_rows = (
        db.query(
            month_expr.label("month"),
            func.coalesce(func.sum(models.Expense.amount), 0.0),
        )
        .filter(models.Expense.owner_id == owner_id)
        .group_by(month_expr)
        .order_by(month_expr)
        .all()
    )

    top_category_row = (
        db.query(
            models.Expense.category,
            func.coalesce(func.sum(models.Expense.amount), 0.0).label("total"),
        )
        .filter(models.Expense.owner_id == owner_id)
        .group_by(models.Expense.category)
        .order_by(func.sum(models.Expense.amount).desc())
        .first()
    )

    by_category = {category: float(total) for category, total in by_category_rows}
    monthly_totals = {
        month.strftime("%Y-%m"): float(total) for month, total in monthly_rows
    }
    top_category = top_category_row[0] if top_category_row else None

    return {
        "total_spent": float(total_spent or 0.0),
        "by_category": by_category,
        "monthly_totals": monthly_totals,
        "top_category": top_category,
    }