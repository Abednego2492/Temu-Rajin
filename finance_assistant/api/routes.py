"""API routes for the Personal Finance Assistant."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List

from finance_assistant.database import get_session
from finance_assistant.models.finance import (
    User,
    Transaction,
    Category,
    Budget,
    Goal,
    Receipt,
)

router = APIRouter()


# User endpoints
@router.post("/users/", response_model=User)
def create_user(user: User, session: Session = Depends(get_session)):
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.get("/users/{user_id}", response_model=User)
def get_user(user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/users/", response_model=List[User])
def get_users(session: Session = Depends(get_session)):
    users = session.exec(select(User)).all()
    return users


# Category endpoints
@router.post("/categories/", response_model=Category)
def create_category(category: Category, session: Session = Depends(get_session)):
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


@router.get("/categories/{category_id}", response_model=Category)
def get_category(category_id: int, session: Session = Depends(get_session)):
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.get("/users/{user_id}/categories/", response_model=List[Category])
def get_user_categories(user_id: int, session: Session = Depends(get_session)):
    categories = session.exec(select(Category).where(Category.user_id == user_id)).all()
    return categories


# Transaction endpoints
@router.post("/transactions/", response_model=Transaction)
def create_transaction(transaction: Transaction, session: Session = Depends(get_session)):
    session.add(transaction)
    session.commit()
    session.refresh(transaction)
    return transaction


@router.get("/transactions/{transaction_id}", response_model=Transaction)
def get_transaction(transaction_id: int, session: Session = Depends(get_session)):
    transaction = session.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction


@router.get("/users/{user_id}/transactions/", response_model=List[Transaction])
def get_user_transactions(user_id: int, session: Session = Depends(get_session)):
    transactions = session.exec(select(Transaction).where(Transaction.user_id == user_id)).all()
    return transactions


# Budget endpoints
@router.post("/budgets/", response_model=Budget)
def create_budget(budget: Budget, session: Session = Depends(get_session)):
    session.add(budget)
    session.commit()
    session.refresh(budget)
    return budget


@router.get("/budgets/{budget_id}", response_model=Budget)
def get_budget(budget_id: int, session: Session = Depends(get_session)):
    budget = session.get(Budget, budget_id)
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return budget


@router.get("/users/{user_id}/budgets/", response_model=List[Budget])
def get_user_budgets(user_id: int, session: Session = Depends(get_session)):
    budgets = session.exec(select(Budget).where(Budget.user_id == user_id)).all()
    return budgets


# Goal endpoints
@router.post("/goals/", response_model=Goal)
def create_goal(goal: Goal, session: Session = Depends(get_session)):
    session.add(goal)
    session.commit()
    session.refresh(goal)
    return goal


@router.get("/goals/{goal_id}", response_model=Goal)
def get_goal(goal_id: int, session: Session = Depends(get_session)):
    goal = session.get(Goal, goal_id)
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    return goal


@router.get("/users/{user_id}/goals/", response_model=List[Goal])
def get_user_goals(user_id: int, session: Session = Depends(get_session)):
    goals = session.exec(select(Goal).where(Goal.user_id == user_id)).all()
    return goals


# Receipt endpoints
@router.post("/receipts/", response_model=Receipt)
def create_receipt(receipt: Receipt, session: Session = Depends(get_session)):
    session.add(receipt)
    session.commit()
    session.refresh(receipt)
    return receipt


@router.get("/receipts/{receipt_id}", response_model=Receipt)
def get_receipt(receipt_id: int, session: Session = Depends(get_session)):
    receipt = session.get(Receipt, receipt_id)
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    return receipt


@router.get("/users/{user_id}/receipts/", response_model=List[Receipt])
def get_user_receipts(user_id: int, session: Session = Depends(get_session)):
    receipts = session.exec(select(Receipt).where(Receipt.user_id == user_id)).all()
    return receipts


# Dashboard/summary endpoints
@router.get("/users/{user_id}/summary")
def get_user_summary(user_id: int, session: Session = Depends(get_session)):
    # Get user
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get transactions
    transactions = session.exec(select(Transaction).where(Transaction.user_id == user_id)).all()
    
    # Calculate totals
    total_income = sum(t.amount for t in transactions if t.txn_type == "income")
    total_expenses = sum(t.amount for t in transactions if t.txn_type == "expense")
    net_savings = total_income - total_expenses
    
    # Get budgets
    budgets = session.exec(select(Budget).where(Budget.user_id == user_id)).all()
    
    # Get goals
    goals = session.exec(select(Goal).where(Goal.user_id == user_id)).all()
    
    return {
        "user": user,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_savings": net_savings,
        "transaction_count": len(transactions),
        "budget_count": len(budgets),
        "goal_count": len(goals),
        "recent_transactions": sorted(transactions, key=lambda t: t.transaction_date, reverse=True)[:5]
    }


@router.get("/users/{user_id}/expenses-by-category")
def get_expenses_by_category(user_id: int, session: Session = Depends(get_session)):
    # Get expense transactions with their categories
    expenses = session.exec(
        select(Transaction, Category)
        .join(Category, Transaction.category_id == Category.id)
        .where(Transaction.user_id == user_id)
        .where(Transaction.txn_type == "expense")
    ).all()
    
    # Group by category
    category_totals = {}
    for transaction, category in expenses:
        category_name = category.name if category else "Uncategorized"
        category_totals[category_name] = category_totals.get(category_name, 0) + transaction.amount
    
    return category_totals


@router.get("/users/{user_id}/monthly-trends")
def get_monthly_trends(user_id: int, session: Session = Depends(get_session)):
    # Get transactions from the last 6 months
    from datetime import date, timedelta
    six_months_ago = date.today() - timedelta(days=180)
    
    transactions = session.exec(
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .where(Transaction.transaction_date >= six_months_ago)
    ).all()
    
    # Group by month
    monthly_data = {}
    for transaction in transactions:
        month_key = transaction.transaction_date.strftime("%Y-%m")
        if month_key not in monthly_data:
            monthly_data[month_key] = {"income": 0, "expenses": 0}
        
        if transaction.txn_type == "income":
            monthly_data[month_key]["income"] += transaction.amount
        else:
            monthly_data[month_key]["expenses"] += transaction.amount
    
    # Sort by month
    sorted_months = sorted(monthly_data.items())
    
    return {
        "months": [month for month, _ in sorted_months],
        "income": [data["income"] for _, data in sorted_months],
        "expenses": [data["expenses"] for _, data in sorted_months]
    }