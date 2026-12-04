from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from core.auth import get_current_user
from core.supabase_client import get_supabase

router = APIRouter(prefix="/auth", tags=["auth"])


class Credentials(BaseModel):
    email: str
    password: str


@router.post("/signup")
def signup(credentials: Credentials):
    supabase = get_supabase()

    try:
        response = supabase.auth.sign_up(
            {"email": credentials.email, "password": credentials.password}
        )
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {"user_id": response.user.id, "email": response.user.email}


@router.post("/login")
def login(credentials: Credentials):
    supabase = get_supabase()

    try:
        response = supabase.auth.sign_in_with_password(
            {"email": credentials.email, "password": credentials.password}
        )
    except Exception as error:
        print(f"Login failed for {credentials.email}: {error}")
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    return {
        "access_token": response.session.access_token,
        "token_type": "bearer",
    }


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return {"id": user["id"], "email": user["email"]}