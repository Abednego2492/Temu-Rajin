"""Financial planning engine for Personal Finance Assistant."""
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Any, Optional, Tuple
from sqlmodel import Session, select, func
from collections import defaultdict

from finance_assistant.models.finance import (
    User,
    Transaction,
    Category,
    Budget,
    Goal,
    Receipt,
)

class FinancialEngine:
    def __init__(self, session: Session):
        self.session = session
    
    def get_user_expenses_by_category(self, user_id: int, 
                                    start_date: Optional[date] = None,
                                    end_date: Optional[date] = None) -> Dict[str, float]:
        """Get total expenses per category for a user within a date range."""
        if not start_date:
            start_date = date.today() - timedelta(days=30)  # Last 30 days
        if not end_date:
            end_date = date.today()
        
        statement = (
            select(Category.name, func.sum(Transaction.amount))
            .join(Transaction, Transaction.category_id == Category.id)
            .where(
                Transaction.user_id == user_id,
                Transaction.txn_type == "expense",
                Transaction.transaction_date >= start_date,
                Transaction.transaction_date <= end_date
            )
            .group_by(Category.name)
        )
        
        results = self.session.exec(statement).all()
        return {category: float(amount) for category, amount in results}
    
    def get_user_income_expenses_trend(self, user_id: int, 
                                     months: int = 6) -> Dict[str, List[float]]:
        """Get monthly income and expenses trend for the last N months."""
        end_date = date.today()
        start_date = end_date - timedelta(days=30*months)
        
        statement = (
            select(
                func.strftime('%Y-%m', Transaction.transaction_date).label('month'),
                Transaction.txn_type,
                func.sum(Transaction.amount)
            )
            .where(
                Transaction.user_id == user_id,
                Transaction.transaction_date >= start_date,
                Transaction.transaction_date <= end_date
            )
            .group_by('month', Transaction.txn_type)
            .order_by('month')
        )
        
        results = self.session.exec(statement).all()
        
        # Organize by month
        monthly_data = defaultdict(lambda: {'income': 0.0, 'expenses': 0.0})
        for month, txn_type, amount in results:
            monthly_data[month][txn_type + 's' if txn_type == 'income' else 'expenses'] = float(amount)
        
        # Sort months and prepare lists
        sorted_months = sorted(monthly_data.keys())
        income_list = [monthly_data[m]['income'] for m in sorted_months]
        expenses_list = [monthly_data[m]['expenses'] for m in sorted_months]
        
        return {
            'months': sorted_months,
            'income': income_list,
            'expenses': expenses_list
        }
    
    def check_budget_adherence(self, user_id: int, 
                              start_date: Optional[date] = None,
                              end_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """Check how well the user is adhering to their budgets."""
        if not start_date:
            start_date = date.today().replace(day=1)  # Start of current month
        if not end_date:
            end_date = date.today()
        
        # Get budgets for the user
        budgets = self.session.exec(
            select(Budget).where(Budget.user_id == user_id)
        ).all()
        
        adherence_report = []
        for budget in budgets:
            # Get actual spending for this budget's category in the period
            statement = (
                select(func.sum(Transaction.amount))
                .where(
                    Transaction.user_id == user_id,
                    Transaction.category_id == budget.category_id,
                    Transaction.txn_type == "expense",
                    Transaction.transaction_date >= start_date,
                    Transaction.transaction_date <= end_date
                )
            )
            actual_spent = self.session.exec(statement).one() or 0.0
            actual_spent = float(actual_spent)
            
            budget_amount = float(budget.amount)
            percentage_used = (actual_spent / budget_amount * 100) if budget_amount > 0 else 0
            
            adherence_report.append({
                'budget_id': budget.id,
                'budget_name': budget.name,
                'category_name': budget.category.name if budget.category else 'Unknown',
                'budget_amount': budget_amount,
                'actual_spent': actual_spent,
                'remaining': budget_amount - actual_spent,
                'percentage_used': percentage_used,
                'status': 'over' if percentage_used > 100 else 
                         'warning' if percentage_used >= budget.alert_threshold * 100 else
                         'good',
                'period': budget.period
            })
        
        return adherence_report
    
    def get_goals_progress(self, user_id: int) -> List[Dict[str, Any]]:
        """Get progress towards financial goals."""
        goals = self.session.exec(
            select(Goal).where(Goal.user_id == user_id)
        ).all()
        
        progress_report = []
        for goal in goals:
            target_amount = float(goal.target_amount)
            current_amount = float(goal.current_amount)
            progress_percentage = (current_amount / target_amount * 100) if target_amount > 0 else 0
            
            # Calculate months remaining
            today = date.today()
            months_remaining = 0
            if goal.target_date:
                if goal.target_date > today:
                    months_remaining = (goal.target_date.year - today.year) * 12 + (goal.target_date.month - today.month)
                else:
                    months_remaining = 0
            
            # Calculate required monthly savings to reach goal
            monthly_savings_needed = 0
            if months_remaining > 0 and target_amount > current_amount:
                monthly_savings_needed = (target_amount - current_amount) / months_remaining
            
            progress_report.append({
                'goal_id': goal.id,
                'goal_name': goal.name,
                'target_amount': target_amount,
                'current_amount': current_amount,
                'remaining_amount': target_amount - current_amount,
                'progress_percentage': progress_percentage,
                'target_date': goal.target_date.isoformat() if goal.target_date else None,
                'months_remaining': months_remaining,
                'monthly_savings_needed': monthly_savings_needed,
                'status': 'achieved' if current_amount >= target_amount else
                         'on_track' if months_remaining > 0 and monthly_savings_needed > 0 else
                         'behind'
            })
        
        return progress_report
    
    def get_spending_insights(self, user_id: int) -> Dict[str, Any]:
        """Generate insights about user's spending habits."""
        # Get expenses for last 30 days
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        expenses_by_category = self.get_user_expenses_by_category(user_id, start_date, end_date)
        
        if not expenses_by_category:
            return {
                'top_category': None,
                'top_category_amount': 0,
                'spending_vs_last_month': 0,
                'trend': 'no_data',
                'recommendations': ['Start recording your expenses to get insights!']
            }
        
        # Find top spending category
        top_category = max(expenses_by_category.items(), key=lambda x: x[1]) if expenses_by_category else (None, 0)
        
        # Compare with previous month
        prev_start = start_date - timedelta(days=30)
        prev_end = start_date
        prev_expenses = self.get_user_expenses_by_category(user_id, prev_start, prev_end)
        total_prev = sum(prev_expenses.values())
        total_current = sum(expenses_by_category.values())
        
        spending_change = 0
        if total_prev > 0:
            spending_change = ((total_current - total_prev) / total_prev) * 100
        
        # Generate recommendations
        recommendations = []
        if spending_change > 20:
            recommendations.append("Pengeluaran Anda meningkat signifikan bulan ini. Pertimbangkan untuk melihat kategori mana yang mengalami peningkatan terbesar.")
        elif spending_change < -20:
            recommendations.append("Pengeluaran Anda menurun bulan ini! Bagus, teruskan kebijakan hemat Anda.")
        
        if top_category[0]:
            recommendations.append(f"Kategori pengeluaran terbesar Anda adalah '{top_category[0]}' dengan total {top_category[1]:,.0f} IDR. Pertimbangkan apakah ada cara untuk mengurangi pengeluaran di kategori ini.")
        
        # Check if user has budgets
        budgets = self.session.exec(select(Budget).where(Budget.user_id == user_id)).all()
        if not budgets:
            recommendations.append("Anda belum mengatur anggaran. Pertimbangkan untuk membuat anggaran bulanan untuk setiap kategori pengeluaran utama.")
        
        return {
            'top_category': top_category[0],
            'top_category_amount': top_category[1],
            'spending_vs_last_month': spending_change,
            'trend': 'increasing' if spending_change > 5 else 'decreasing' if spending_change < -5 else 'stable',
            'recommendations': recommendations
        }

def get_financial_engine(session: Session) -> FinancialEngine:
    """Factory function to get a financial engine instance."""
    return FinancialEngine(session)