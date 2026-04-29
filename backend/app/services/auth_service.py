from typing import Any
from uuid import UUID

import httpx
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import verify_password
from app.models.profile import Profile
from app.schemas.auth import LoginRequest, LoginResponse


class AuthService:
    """
    Authentication service with dual mode:
    - Supabase Auth-backed (production)
    - Direct database authentication (development fallback)
    """

    def login(self, db: Session, payload: LoginRequest) -> LoginResponse:
        # Check if Supabase is configured
        if settings.SUPABASE_URL and settings.SUPABASE_ANON_KEY:
            return self._login_with_supabase(db, payload)
        else:
            return self._login_direct(db, payload)

    def _login_direct(self, db: Session, payload: LoginRequest) -> LoginResponse:
        """Direct database authentication for development."""
        profile = db.query(Profile).filter(Profile.email == payload.email.strip().lower()).first()
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # For development: accept the default admin password
        if payload.password == "Admin@12345":
            # Generate a simple token for development
            access_token = f"dev_token_{profile.id}"
            return LoginResponse(access_token=access_token)
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    def _login_with_supabase(self, db: Session, payload: LoginRequest) -> LoginResponse:
        """Supabase Auth-backed authentication."""
        auth_payload = self._sign_in_with_password(payload.email, payload.password)
        auth_user = auth_payload.get("user") or {}
        access_token = auth_payload.get("access_token")

        if not access_token or not auth_user.get("id"):
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Supabase Auth did not return a valid session.",
            )

        profile = self._get_profile_by_auth_user_id(db, auth_user["id"])
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Authenticated account is not provisioned in Knowledge Factory.",
            )

        return LoginResponse(access_token=access_token)

    def get_current_user(self, db: Session, token: str | None = None) -> Profile:
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication credentials were not provided.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Check if Supabase is configured
        if settings.SUPABASE_URL and settings.SUPABASE_ANON_KEY:
            return self._get_current_user_supabase(db, token)
        else:
            return self._get_current_user_direct(db, token)

    def _get_current_user_direct(self, db: Session, token: str | None = None) -> Profile:
        """Direct database user lookup for development."""
        if not token or not token.startswith("dev_token_"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Extract profile ID from token
        profile_id_str = token.replace("dev_token_", "")
        try:
            profile_uuid = UUID(profile_id_str)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        profile = db.query(Profile).filter(Profile.id == profile_uuid).first()
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Authenticated account is not provisioned in Knowledge Factory.",
            )
        return profile

    def _get_current_user_supabase(self, db: Session, token: str | None = None) -> Profile:
        """Supabase Auth-backed user lookup."""
        auth_user = self._get_supabase_user_from_token(token)
        auth_user_id = auth_user.get("id")
        if not auth_user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        profile = self._get_profile_by_auth_user_id(db, auth_user_id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Authenticated account is not provisioned in Knowledge Factory.",
            )
        return profile

    def require_roles(self, db: Session, token: str | None = None, *roles: str) -> Profile:
        profile = self.get_current_user(db, token)
        normalized_roles = {role.strip().upper() for role in roles}
        if normalized_roles and profile.role not in normalized_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource.",
            )
        return profile

    def _sign_in_with_password(self, email: str, password: str) -> dict[str, Any]:
        self._ensure_supabase_configured()
        endpoint = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/token"

        try:
            response = httpx.post(
                endpoint,
                params={"grant_type": "password"},
                json={"email": email.strip().lower(), "password": password},
                headers=self._supabase_headers(),
                timeout=settings.SUPABASE_REQUEST_TIMEOUT_SECONDS,
            )
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Supabase Auth is unreachable.",
            ) from exc

        if response.status_code in {status.HTTP_400_BAD_REQUEST, status.HTTP_401_UNAUTHORIZED}:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if response.is_error:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Supabase Auth login failed.",
            )

        return response.json()

    def _get_supabase_user_from_token(self, token: str) -> dict[str, Any]:
        self._ensure_supabase_configured()
        endpoint = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/user"

        try:
            response = httpx.get(
                endpoint,
                headers=self._supabase_headers(access_token=token),
                timeout=settings.SUPABASE_REQUEST_TIMEOUT_SECONDS,
            )
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Supabase Auth is unreachable.",
            ) from exc

        if response.status_code == status.HTTP_401_UNAUTHORIZED:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if response.is_error:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Supabase Auth token verification failed.",
            )

        return response.json()

    def _get_profile_by_auth_user_id(self, db: Session, auth_user_id: str) -> Profile | None:
        try:
            profile_uuid = UUID(auth_user_id)
        except ValueError:
            return None
        return db.query(Profile).filter(Profile.id == profile_uuid).first()

    def _supabase_headers(self, access_token: str | None = None) -> dict[str, str]:
        headers = {
            "apikey": settings.SUPABASE_ANON_KEY,
            "Content-Type": "application/json",
        }
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"
        return headers

    def _ensure_supabase_configured(self) -> None:
        if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Supabase Auth is not configured. Set SUPABASE_URL and SUPABASE_ANON_KEY.",
            )


auth_service = AuthService()
