from datetime import datetime, timedelta, date
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import User, UserStatus, AuthToken, Attendance, AttendanceStatus
from app.schemas.schemas import LoginIn, TokenOut, SetPasswordIn, ForgotPasswordIn, UserOut
from app.core.security import (
    verify_password, hash_password, create_access_token,
    generate_url_token, password_strength_ok,
)
from app.core.config import settings
from app.core.deps import get_current_user
from app.services.notifier import send_reset_email

router = APIRouter(prefix="/api/auth", tags=["auth"])


# NOTE: There is NO signup endpoint by design.
# Users are created exclusively by Admin (TLs) and TLs (Interns).


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()

    # Generic message to avoid email enumeration
    invalid = HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")

    if not user:
        raise invalid
    if user.status == UserStatus.INACTIVE:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is not yet activated. Contact your TL/Admin.")
    if user.status == UserStatus.PENDING_PASSWORD:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Please set your password using the activation link sent to your email.")
    if user.status == UserStatus.DEACTIVATED:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is deactivated.")
    if user.status != UserStatus.ACTIVE:
        raise invalid
    if not user.password_hash or not verify_password(payload.password, user.password_hash):
        raise invalid

    # Mark attendance on login (per requirement)
    today = date.today()
    existing = db.query(Attendance).filter(
        Attendance.user_id == user.id, Attendance.day == today
    ).first()
    if not existing:
        db.add(Attendance(user_id=user.id, day=today, status=AttendanceStatus.PRESENT))

    user.last_login_at = datetime.utcnow()
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=str(user.id), role=user.role.value)
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.post("/logout")
def logout(_: User = Depends(get_current_user)):
    # JWT is stateless — clients drop the token. (For server-side revocation,
    # add a denylist table; out of scope for this scaffold.)
    return {"ok": True}


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/set-password")
def set_password(payload: SetPasswordIn, db: Session = Depends(get_db)):
    """Used for both initial activation and password reset."""
    ok, reason = password_strength_ok(payload.password)
    if not ok:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, reason)

    tok = db.query(AuthToken).filter(AuthToken.token == payload.token).first()
    if not tok or tok.used or tok.expires_at < datetime.utcnow():
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or expired token")

    user = db.query(User).filter(User.id == tok.user_id).first()
    if not user:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "User not found")

    user.password_hash = hash_password(payload.password)
    if user.status in (UserStatus.PENDING_PASSWORD, UserStatus.INACTIVE):
        user.status = UserStatus.ACTIVE
    tok.used = True
    db.commit()
    return {"ok": True, "message": "Password set successfully. You can now log in."}


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    # Always return ok to avoid enumeration
    if user and user.status == UserStatus.ACTIVE:
        token = generate_url_token()
        db.add(AuthToken(
            user_id=user.id,
            token=token,
            purpose="RESET",
            expires_at=datetime.utcnow() + timedelta(hours=settings.RESET_TOKEN_EXPIRE_HOURS),
        ))
        db.commit()
        send_reset_email(to_email=user.email, name=user.name, token=token)
    return {"ok": True, "message": "If the email exists, a reset link has been sent."}
