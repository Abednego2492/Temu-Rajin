"""
Financial Models using SQLModel
"""
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship, Column
import sqlalchemy as sa
from sqlalchemy import Index
from sqlalchemy.dialects.sqlite import JSON


class User(SQLModel, table=True):
    __tablename__ = "user"
    id: Optional[int] = Field(default=None, primary_key=True)
    telegram_id: int = Field(unique=True, index=True)
    name: str
    timezone: str = "Asia/Jakarta"
    currency: str = "IDR"
    language: str = "id"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    gmail_client_id: Optional[str] = None
    gmail_client_secret: Optional[str] = None
    gmail_refresh_token: Optional[str] = None

    transactions: List["Transaction"] = Relationship(back_populates="user")
    categories: List["Category"] = Relationship(back_populates="user")
    budgets: List["Budget"] = Relationship(back_populates="user")
    goals: List["Goal"] = Relationship(back_populates="user")
    receipts: List["Receipt"] = Relationship(back_populates="user")
    gmail_sync_logs: List["GmailSyncLog"] = Relationship(back_populates="user")
    family_memberships: List["FamilyMember"] = Relationship(back_populates="user")


class Category(SQLModel, table=True):
    __tablename__ = "category"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    name: str
    cat_type: str = Field(default="expense", sa_column=Column("category_type", sa.String))
    icon: str = "📦"
    color: str = "#6366f1"
    parent_id: Optional[int] = Field(default=None, foreign_key="category.id")
    is_default: bool = False
    sort_order: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    user: "User" = Relationship(back_populates="categories")
    transactions: List["Transaction"] = Relationship(back_populates="category")
    budgets: List["Budget"] = Relationship(back_populates="category")
    children: List["Category"] = Relationship(back_populates="parent", sa_relationship_kwargs={"foreign_keys": "Category.parent_id"})
    parent: Optional["Category"] = Relationship(back_populates="children", sa_relationship_kwargs={"remote_side": "Category.id"})


class Transaction(SQLModel, table=True):
    __tablename__ = "transaction"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    category_id: Optional[int] = Field(default=None, foreign_key="category.id", index=True)
    amount: Decimal = Field(default=0, sa_column=Column(sa.Numeric(15, 2)))
    txn_type: str = Field(default="expense", sa_column=Column("txn_type", sa.String))
    description: str
    notes: Optional[str] = None
    transaction_date: date = Field(sa_column=Column("date", sa.Date))
    source_ref_id: Optional[str] = None
    tags: List[str] = Field(default=[], sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    user: "User" = Relationship(back_populates="transactions")
    category: Optional["Category"] = Relationship(back_populates="transactions")

    __table_args__ = (Index("ix_transaction_date", "date"),)


class Budget(SQLModel, table=True):
    __tablename__ = "budget"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    category_id: int = Field(foreign_key="category.id", index=True)
    name: str
    amount: Decimal = Field(default=0, sa_column=Column(sa.Numeric(15, 2)))
    period: str = "monthly"
    start_date: date
    end_date: Optional[date] = None
    alert_threshold: float = 0.8
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    user: "User" = Relationship(back_populates="budgets")
    category: "Category" = Relationship(back_populates="budgets")


class Goal(SQLModel, table=True):
    __tablename__ = "goal"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    name: str
    target_amount: Decimal = Field(default=0, sa_column=Column(sa.Numeric(15, 2)))
    current_amount: Decimal = Field(default=0, sa_column=Column(sa.Numeric(15, 2)))
    target_date: date
    category: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    user: "User" = Relationship(back_populates="goals")


class Receipt(SQLModel, table=True):
    __tablename__ = "receipt"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    file_path: str
    file_type: str
    merchant_name: Optional[str] = None
    total_amount: Optional[Decimal] = Field(default=None, sa_column=Column(sa.Numeric(15, 2)))
    currency: str = "IDR"
    transaction_date: Optional[date] = None
    raw_ocr_text: Optional[str] = None
    parsed_data: dict = Field(default={}, sa_column=Column(JSON))
    confidence_score: float = 0.0
    status: str = "pending"
    source: str = "telegram"
    source_ref_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None

    user: "User" = Relationship(back_populates="receipts")


class GmailSyncLog(SQLModel, table=True):
    __tablename__ = "gmail_sync_log"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    sync_type: str = "full"
    messages_processed: int = 0
    receipts_found: int = 0
    receipts_created: int = 0
    errors: List[str] = Field(default=[], sa_column=Column(JSON))
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    status: str = "running"

    user: "User" = Relationship(back_populates="gmail_sync_logs")


# Family/Group models
class Family(SQLModel, table=True):
    __tablename__ = "family"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    owner_id: int = Field(foreign_key="user.id", index=True)
    invite_code: str = Field(unique=True, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    owner: "User" = Relationship()
    members: List["FamilyMember"] = Relationship(back_populates="family")
    shared_budgets: List["SharedBudget"] = Relationship(back_populates="family")
    shared_goals: List["SharedGoal"] = Relationship(back_populates="family")


class FamilyMember(SQLModel, table=True):
    __tablename__ = "family_member"
    id: Optional[int] = Field(default=None, primary_key=True)
    family_id: int = Field(foreign_key="family.id", index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    role: str = "member"
    joined_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    family: "Family" = Relationship(back_populates="members")
    user: "User" = Relationship(back_populates="family_memberships")


class SharedBudget(SQLModel, table=True):
    __tablename__ = "shared_budget"
    id: Optional[int] = Field(default=None, primary_key=True)
    family_id: int = Field(foreign_key="family.id", index=True)
    category_id: int = Field(foreign_key="category.id", index=True)
    name: str
    amount: Decimal = Field(default=0, sa_column=Column(sa.Numeric(15, 2)))
    period: str = "monthly"
    alert_threshold: float = 0.8
    created_by: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    family: "Family" = Relationship(back_populates="shared_budgets")
    category: "Category" = Relationship()


class SharedGoal(SQLModel, table=True):
    __tablename__ = "shared_goal"
    id: Optional[int] = Field(default=None, primary_key=True)
    family_id: int = Field(foreign_key="family.id", index=True)
    name: str
    target_amount: Decimal = Field(default=0, sa_column=Column(sa.Numeric(15, 2)))
    current_amount: Decimal = Field(default=0, sa_column=Column(sa.Numeric(15, 2)))
    target_date: date
    category: Optional[str] = None
    created_by: int = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    family: "Family" = Relationship(back_populates="shared_goals")