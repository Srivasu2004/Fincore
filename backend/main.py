from decimal import Decimal

from fastapi import (
    FastAPI,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from sqlalchemy import select

from .database import (
    Base,
    engine,
    get_db
)

from .models import (
    User,
    Wallet,
    Beneficiary,
    Transfer,
    LedgerEntry,
    Dispute,
    AuditLog,
    PaymentEvent
)

from .schemas import (
    RegisterIn,
    LoginIn,
    BeneficiaryIn,
    TransferIn,
    TopupIn,
    DisputeIn
)

from .auth import (
    hash_password,
    verify_password,
    create_token,
    current_user,
    require_roles
)

from .services import (
    wallet_balance,
    top_up,
    make_transfer,
    create_dispute
)


# CREATE DATABASE TABLES

Base.metadata.create_all(bind=engine)


# CREATE FASTAPI APPLICATION

app = FastAPI(

    title="FinCore",

    description=(
        "Digital Wallet and Payment Processing Platform. "
        "Educational simulation only."
    ),

    version="1.0.0"

)


# HEALTH CHECK

@app.get("/health")
def health_check():

    return {

        "status": "healthy",

        "application": "FinCore",

        "mode": "SIMULATION_ONLY"

    }


# CUSTOMER REGISTRATION

@app.post("/auth/register", status_code=201)
def register(
    data: RegisterIn,
    db: Session = Depends(get_db)
):

    existing = db.scalar(

        select(User).where(
            User.email == data.email.lower()
        )

    )

    if existing:

        raise HTTPException(
            409,
            "Email already registered"
        )

    try:

        user = User(

            name=data.name,

            email=data.email.lower(),

            password_hash=hash_password(data.password),

            role="customer"

        )

        db.add(user)

        db.flush()

        wallet = Wallet(

            user_id=user.id,

            currency="INR"

        )

        db.add(wallet)

        db.add(
            AuditLog(
                user_id=user.id,
                action="REGISTER",
                detail="Customer account created"
            )
        )

        db.commit()

        return {

            "message": "Registration successful",

            "user_id": user.id

        }

    except Exception:

        db.rollback()
        raise


# CUSTOMER LOGIN

@app.post("/auth/login")
def login(
    data: LoginIn,
    db: Session = Depends(get_db)
):

    user = db.scalar(

        select(User).where(
            User.email == data.email.lower()
        )

    )

    if not user or not verify_password(
        data.password,
        user.password_hash
    ):

        raise HTTPException(
            401,
            "Invalid email or password"
        )

    token = create_token(user)

    return {

        "access_token": token,

        "token_type": "bearer",

        "user": {

            "id": user.id,

            "name": user.name,

            "email": user.email,

            "role": user.role

        }

    }


# CURRENT USER

@app.get("/me")
def get_current_user(
    user: User = Depends(current_user)
):

    return {

        "id": user.id,

        "name": user.name,

        "email": user.email,

        "role": user.role

    }


# WALLET DETAILS

@app.get("/wallet")
def get_wallet(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    wallet = db.scalar(

        select(Wallet).where(
            Wallet.user_id == user.id
        )

    )

    if not wallet:

        raise HTTPException(
            404,
            "Wallet not found"
        )

    return {

        "wallet_id": wallet.id,

        "currency": wallet.currency,

        "balance": str(
            wallet_balance(db, wallet.id)
        ),

        "label": "SIMULATED BALANCE"

    }


# SIMULATED MONEY DEPOSIT

@app.post("/wallet/topup")
def add_money(
    data: TopupIn,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    balance = top_up(
        db,
        user,
        data.amount
    )

    return {

        "message": "Simulated deposit successful",

        "new_balance": str(balance)

    }


# ADD BENEFICIARY

@app.post("/beneficiaries", status_code=201)
def add_beneficiary(
    data: BeneficiaryIn,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    target = db.scalar(

        select(User).where(
            User.email == data.email.lower()
        )

    )

    if not target or target.id == user.id:

        raise HTTPException(
            400,
            "Invalid beneficiary"
        )

    existing = db.scalar(

        select(Beneficiary).where(

            Beneficiary.owner_id == user.id,

            Beneficiary.beneficiary_user_id == target.id

        )

    )

    if existing:

        raise HTTPException(
            409,
            "Beneficiary already exists"
        )

    beneficiary = Beneficiary(

        owner_id=user.id,

        beneficiary_user_id=target.id,

        nickname=data.nickname

    )

    db.add(beneficiary)

    db.commit()

    db.refresh(beneficiary)

    return {

        "message": "Beneficiary added",

        "beneficiary_id": beneficiary.id,

        "nickname": beneficiary.nickname

    }


# BENEFICIARY LIST

@app.get("/beneficiaries")
def get_beneficiaries(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    rows = db.scalars(

        select(Beneficiary).where(
            Beneficiary.owner_id == user.id
        )

    ).all()

    return [

        {

            "id": item.id,

            "nickname": item.nickname,

            "email": db.get(
                User,
                item.beneficiary_user_id
            ).email

        }

        for item in rows

    ]


# MONEY TRANSFER

@app.post("/transfers", status_code=201)
def transfer_money(
    data: TransferIn,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    transfer, duplicate = make_transfer(

        db,

        user,

        data.beneficiary_id,

        data.amount,

        data.idempotency_key

    )

    return {

        "transfer_id": transfer.id,

        "amount": str(transfer.amount),

        "status": transfer.status,

        "duplicate_request": duplicate

    }


# TRANSFER HISTORY

@app.get("/transfers")
def get_transfers(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    wallet = db.scalar(

        select(Wallet).where(
            Wallet.user_id == user.id
        )

    )

    if not wallet:

        raise HTTPException(404, "Wallet not found")

    transfers = db.scalars(

        select(Transfer).where(

            (Transfer.sender_wallet_id == wallet.id)
            |
            (Transfer.receiver_wallet_id == wallet.id)

        ).order_by(
            Transfer.created_at.desc()
        ).limit(100)

    ).all()

    return [

        {

            "id": item.id,

            "amount": str(item.amount),

            "status": item.status,

            "direction": (
                "sent"
                if item.sender_wallet_id == wallet.id
                else "received"
            )

        }

        for item in transfers

    ]


# WALLET STATEMENT

@app.get("/statements")
def get_statement(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    wallet = db.scalar(

        select(Wallet).where(
            Wallet.user_id == user.id
        )

    )

    if not wallet:

        raise HTTPException(404, "Wallet not found")

    entries = db.scalars(

        select(LedgerEntry).where(

            LedgerEntry.wallet_id == wallet.id

        ).order_by(
            LedgerEntry.created_at.desc()
        ).limit(200)

    ).all()

    return {

        "balance": str(
            wallet_balance(db, wallet.id)
        ),

        "entries": [

            {

                "id": entry.id,

                "debit": str(entry.debit),

                "credit": str(entry.credit),

                "description": entry.description

            }

            for entry in entries

        ]

    }


# CREATE DISPUTE

@app.post("/disputes", status_code=201)
def raise_dispute(
    data: DisputeIn,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    dispute = create_dispute(

        db,

        user,

        data.transfer_id,

        data.reason

    )

    return {

        "dispute_id": dispute.id,

        "status": dispute.status

    }


# VIEW CUSTOMER DISPUTES

@app.get("/disputes")
def get_disputes(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):

    disputes = db.scalars(

        select(Dispute).where(
            Dispute.user_id == user.id
        )

    ).all()

    return [

        {

            "id": item.id,

            "transfer_id": item.transfer_id,

            "reason": item.reason,

            "status": item.status

        }

        for item in disputes

    ]


# OPERATIONS RISK ANALYTICS

@app.get("/operations/risk")
def risk_analysis(
    db: Session = Depends(get_db),
    user: User = Depends(
        require_roles("operations", "admin")
    )
):

    transfers = db.scalars(

        select(Transfer).order_by(
            Transfer.created_at.desc()
        ).limit(100)

    ).all()

    alerts = [

        {

            "transfer_id": item.id,

            "amount": str(item.amount),

            "risk_flag": "HIGH_VALUE_REVIEW"

        }

        for item in transfers

        if Decimal(str(item.amount)) >= Decimal("10000")

    ]

    return {

        "notice": "Risk flags are not proof of fraud.",

        "alerts": alerts

    }


# AUDIT HISTORY

@app.get("/operations/audit")
def audit_history(
    db: Session = Depends(get_db),
    user: User = Depends(
        require_roles("operations", "admin")
    )
):

    records = db.scalars(

        select(AuditLog).order_by(
            AuditLog.created_at.desc()
        ).limit(200)

    ).all()

    return [

        {

            "id": item.id,

            "user_id": item.user_id,

            "action": item.action,

            "detail": item.detail

        }

        for item in records

    ]


# SIMULATED PAYMENT EVENT DEDUPLICATION

@app.post("/operations/payment-events")
def receive_payment_event(
    provider_event_id: str,
    event_type: str,
    db: Session = Depends(get_db),
    user: User = Depends(
        require_roles("operations", "admin")
    )
):

    existing = db.scalar(

        select(PaymentEvent).where(
            PaymentEvent.provider_event_id == provider_event_id
        )

    )

    if existing:

        return {

            "message": "Duplicate event ignored",

            "duplicate": True

        }

    event = PaymentEvent(

        provider_event_id=provider_event_id,

        event_type=event_type,

        processed=True

    )

    db.add(event)

    db.commit()

    return {

        "message": "Payment event recorded",

        "duplicate": False

    }


# LEDGER BALANCE CHECK

@app.get("/operations/ledger-check")
def ledger_check(
    db: Session = Depends(get_db),
    user: User = Depends(
        require_roles("operations", "admin")
    )
):

    entries = db.scalars(
        select(LedgerEntry)
    ).all()

    total_debit = sum(
        (Decimal(str(item.debit)) for item in entries),
        Decimal("0")
    )

    total_credit = sum(
        (Decimal(str(item.credit)) for item in entries),
        Decimal("0")
    )

    return {

        "total_debits": str(total_debit),

        "total_credits": str(total_credit),

        "balanced": total_debit == total_credit

    }