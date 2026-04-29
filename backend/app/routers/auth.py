# app/routers/auth.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, oauth2_scheme
from app.schemas.auth import LoginRequest, LoginResponse
from app.schemas.profile import ProfileResponse
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
):
    return auth_service.login(db, payload)


@router.get("/me", response_model=ProfileResponse)
def me(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    return auth_service.get_current_user(db, token)
