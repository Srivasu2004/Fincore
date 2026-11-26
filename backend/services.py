from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from fastapi import HTTPException

from .models import (
    Wallet,
    LedgerEntry,
    Transfer,
    Beneficiary,
    AuditLog,
    Dispute,
    User
)


CENT = Decimal("0.01")


def money(value):

    return Decimal(str(value)).quantize(
        CENT,
        rounding=ROUND_HALF_UP
    )


def wallet_balance(db: Session, wallet_id: int):

    result = db.execute(

        select(
            func.coalesce(func.sum(LedgerEntry.credit), 0),
            func.coalesce(func.sum(LedgerEntry.debit), 0)
        ).where(
            LedgerEntry.wallet_id == wallet_id
        )

    ).one()

    credit = Decimal(str(result[0]))
    debit = Decimal(str(result[1]))

    return money(credit - debit)


def audit(db, user_id, action, detail):

    db.add(
        AuditLog(
            user_id=user_id,
            action=action,
            detail=detail
        )
    )


def top_up(db: Session, user: User, amount):

    amount = money(amount)

    wallet = db.scalar(
        select(Wallet).where(
            Wallet.user_id == user.id
        )
    )

    if not wallet:

        raise HTTPException(
            status_code=404,
            detail="Wallet not found"
        )

    try:

        # Debit simulated clearing account.

        db.add(
            LedgerEntry(
                wallet_id=None,
                account_name="SIMULATED_CLEARING",
                debit=amount,
                credit=Decimal("0"),
                description="Simulated wallet deposit"
            )
        )

        # Credit customer wallet.

        db.add(
            LedgerEntry(
                wallet_id=wallet.id,
                account_name=f"WALLET_{wallet.id}",
                debit=Decimal("0"),
                credit=amount,
                description="Simulated wallet deposit"
            )
        )

        audit(
            db,
            user.id,
            "WALLET_TOPUP",
            f"Simulated deposit: {amount}"
        )

        db.commit()

        return wallet_balance(
            db,
            wallet.id
        )

    except Exception:

        db.rollback()
        raise


def make_transfer(
    db: Session,
    user: User,
    beneficiary_id: int,
    amount,
    idempotency_key: str
):

    amount = money(amount)

    # Check duplicate request.

    existing = db.scalar(
        select(Transfer).where(
            Transfer.idempotency_key == idempotency_key
        )
    )

    sender = db.scalar(
        select(Wallet).where(
            Wallet.user_id == user.id
        )
    )

    if not sender:

        raise HTTPException(404, "Wallet not found")

    if existing:

        if existing.sender_wallet_id != sender.id:

            raise HTTPException(
                409,
                "Idempotency key already used"
            )

        return existing, True

    # Validate beneficiary.

    beneficiary = db.get(
        Beneficiary,
        beneficiary_id
    )

    if not beneficiary or beneficiary.owner_id != user.id:

        raise HTTPException(
            404,
            "Beneficiary not found"
        )

    receiver = db.scalar(
        select(Wallet).where(
            Wallet.user_id == beneficiary.beneficiary_user_id
        )
    )

    if not receiver:

        raise HTTPException(
            404,
            "Receiver wallet not found"
        )

    if sender.id == receiver.id:

        raise HTTPException(
            400,
            "Cannot transfer to your own wallet"
        )

    balance = wallet_balance(
        db,
        sender.id
    )

    if balance < amount:

        raise HTTPException(
            400,
            "Insufficient funds"
        )

    try:

        # Create transfer.

        transfer = Transfer(

            sender_wallet_id=sender.id,

            receiver_wallet_id=receiver.id,

            amount=amount,

            status="completed",

            idempotency_key=idempotency_key

        )

        db.add(transfer)

        db.flush()

        # Debit sender.

        debit_entry = LedgerEntry(

            transfer_id=transfer.id,

            wallet_id=sender.id,

            account_name=f"WALLET_{sender.id}",

            debit=amount,

            credit=Decimal("0"),

            description="Money transferred"

        )

        # Credit receiver.

        credit_entry = LedgerEntry(

            transfer_id=transfer.id,

            wallet_id=receiver.id,

            account_name=f"WALLET_{receiver.id}",

            debit=Decimal("0"),

            credit=amount,

            description="Money received"

        )

        db.add_all([
            debit_entry,
            credit_entry
        ])

        audit(
            db,
            user.id,
            "TRANSFER",
            f"Transfer ID: {transfer.id}"
        )

        db.commit()

        db.refresh(transfer)

        return transfer, False

    except Exception:

        db.rollback()
        raise


def create_dispute(
    db,
    user,
    transfer_id,
    reason
):

    transfer = db.get(
        Transfer,
        transfer_id
    )

    wallet = db.scalar(
        select(Wallet).where(
            Wallet.user_id == user.id
        )
    )

    if not transfer or not wallet:

        raise HTTPException(
            404,
            "Transfer not found"
        )

    if wallet.id not in (
        transfer.sender_wallet_id,
        transfer.receiver_wallet_id
    ):

        raise HTTPException(
            403,
            "You cannot dispute this transfer"
        )

    dispute = Dispute(

        user_id=user.id,

        transfer_id=transfer_id,

        reason=reason,

        status="open"

    )

    db.add(dispute)

    audit(
        db,
        user.id,
        "DISPUTE_CREATED",
        f"Dispute for transfer {transfer_id}"
    )

    db.commit()

    db.refresh(dispute)

    return dispute