import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from blog import schemas
import jwt
from jwt.exceptions import InvalidTokenError


load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY or not SECRET_KEY.strip():
    raise RuntimeError("SECRET_KEY environment variable is required")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str, credentials_exception):
    try:
        payload = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        subject = payload["sub"]
        if not isinstance(subject, str) or not subject.isascii() or not subject.isdecimal():
            raise credentials_exception
        user_id = int(subject)
        # SQLite integer primary keys are signed 64-bit values.
        if not 1 <= user_id <= 2**63 - 1:
            raise credentials_exception
        return schemas.TokenData(user_id=user_id)
    except (InvalidTokenError, ValueError, TypeError, OverflowError):
        raise credentials_exception from None
