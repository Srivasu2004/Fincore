import os
import hashlib
import hmac
import secrets

from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError

from fastapi import (
    Depends,
    HTTPException
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.orm import Session

from .database import get_db
from .models import User


SECRET_KEY = os.getenv(
    "JWT_SECRET",
    "development-secret-change-before-deployment"
)

ALGORITHM = "HS256"

bearer = HTTPBearer()


def hash_password(password):

    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    return f"{salt}${hashed}"


def verify_password(password, stored):

    try:

        salt, expected = stored.split("$", 1)

        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            200000
        ).hex()

        return hmac.compare_digest(
            actual,
            expected
        )

    except ValueError:

        return False


def create_token(user):

    payload = {

        "sub": str(user.id),

        "role": user.role,

        "exp": datetime.now(timezone.utc)
        + timedelta(hours=4)

    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db)
):

    try:

        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user = db.get(
            User,
            int(payload["sub"])
        )

    except (JWTError, ValueError, KeyError):

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    if not user:

        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user


def require_roles(*roles):

    def check(
        user: User = Depends(current_user)
    ):

        if user.role not in roles:

            raise HTTPException(
                status_code=403,
                detail="Permission denied"
            )

        return user

    return check