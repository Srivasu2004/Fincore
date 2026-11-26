from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    DateTime,
    Numeric,
    Boolean
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column
)

from .database import Base


def current_time():
    return datetime.now(timezone.utc)


# USER TABLE

class User(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(100)
    )

    email: Mapped[str] = mapped_column(
        String(200),
        unique=True,
        index=True
    )

    password_hash: Mapped[str] = mapped_column(
        String(300)
    )

    role: Mapped[str] = mapped_column(
        String(30),
        default="customer"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_time
    )


# WALLET TABLE

class Wallet(Base):

    __tablename__ = "wallets"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        unique=True
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="INR"
    )


# BENEFICIARY TABLE

class Beneficiary(Base):

    __tablename__ = "beneficiaries"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        index=True
    )

    beneficiary_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    nickname: Mapped[str] = mapped_column(
        String(100)
    )


# TRANSFER TABLE

class Transfer(Base):

    __tablename__ = "transfers"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    sender_wallet_id: Mapped[int] = mapped_column(
        ForeignKey("wallets.id")
    )

    receiver_wallet_id: Mapped[int] = mapped_column(
        ForeignKey("wallets.id")
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2)
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="completed"
    )

    idempotency_key: Mapped[str] = mapped_column(
        String(100),
        unique=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_time
    )


# LEDGER TABLE

class LedgerEntry(Base):

    __tablename__ = "ledger_entries"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    transfer_id: Mapped[int | None] = mapped_column(
        ForeignKey("transfers.id"),
        nullable=True
    )

    wallet_id: Mapped[int | None] = mapped_column(
        ForeignKey("wallets.id"),
        nullable=True
    )

    account_name: Mapped[str] = mapped_column(
        String(100)
    )

    debit: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        default=Decimal("0")
    )

    credit: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        default=Decimal("0")
    )

    description: Mapped[str] = mapped_column(
        String(250)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_time
    )


# DISPUTE TABLE

class Dispute(Base):

    __tablename__ = "disputes"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    transfer_id: Mapped[int] = mapped_column(
        ForeignKey("transfers.id")
    )

    reason: Mapped[str] = mapped_column(
        String(500)
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="open"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_time
    )


# AUDIT LOG TABLE

class AuditLog(Base):

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    action: Mapped[str] = mapped_column(
        String(100)
    )

    detail: Mapped[str] = mapped_column(
        String(500)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_time
    )


# PAYMENT EVENT TABLE

class PaymentEvent(Base):

    __tablename__ = "payment_events"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    provider_event_id: Mapped[str] = mapped_column(
        String(150),
        unique=True
    )

    event_type: Mapped[str] = mapped_column(
        String(100)
    )

    processed: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )