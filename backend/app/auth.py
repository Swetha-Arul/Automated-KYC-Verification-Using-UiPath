from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRY_MINUTES
from app.database import customers_collection

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/signin")


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRY_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        email: str = payload.get("sub")
        customer_id: str = payload.get("customer_id")
        if email is None or customer_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    customer = await customers_collection.find_one({"email": email, "customer_id": customer_id})
    if customer is None:
        raise credentials_exception
    return customer
