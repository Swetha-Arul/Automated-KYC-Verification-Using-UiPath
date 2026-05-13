from fastapi import APIRouter, HTTPException, status
from app.schemas import SignInRequest, TokenResponse
from app.database import customers_collection
from app.auth import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signin", response_model=TokenResponse)
async def signin(req: SignInRequest):
    customer = await customers_collection.find_one({
        "email": req.email,
        "customer_id": req.customer_id,
    })
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or Customer ID. Please check your credentials.",
        )

    token = create_access_token({"sub": req.email, "customer_id": req.customer_id})
    return TokenResponse(access_token=token)
