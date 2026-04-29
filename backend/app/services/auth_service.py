import secrets
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token, decode_token
from app.models.profile import Profile
from app.schemas.auth import LoginRequest, LoginResponse


class AuthService:
    """
    Authentication service for the current rebuild.

    Current mode:
    - uses the `profiles` table as the identity source
    - validates credentials against environment-backed passwords
    - issues local JWT access tokens

    Migration path:
    - replace `_verify_credentials` with Supabase Auth verification
    - keep router and token-consuming code unchanged
    """

    def login(self, db: Session, payload: LoginRequest) -> LoginResponse:
        profile = self._get_profile_by_email(db, payload.email)
        if profile is None or not self._verify_credentials(profile, payload.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token = create_access_token(subject=str(profile.id), role=profile.role)
        return LoginResponse(access_token=access_token)

    def get_current_user(self, db: Session, token: str | None = None) -> Profile:
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication credentials were not provided.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        payload = decode_token(token)
        if not payload or payload.get("type") != "access" or not payload.get("sub"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        profile = self._get_profile_by_id(db, payload["sub"])
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authenticated user no longer exists.",
                headers={"WWW-Authenticate": "Bearer"},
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

    def _get_profile_by_email(self, db: Session, email: str) -> Profile | None:
        normalized_email = email.strip().lower()
        return db.query(Profile).filter(Profile.email == normalized_email).first()

    def _get_profile_by_id(self, db: Session, profile_id: str) -> Profile | None:
        try:
            profile_uuid = UUID(profile_id)
        except ValueError:
            return None
        return db.query(Profile).filter(Profile.id == profile_uuid).first()

    def _verify_credentials(self, profile: Profile, password: str) -> bool:
        """
        Temporary credential strategy until Supabase Auth is connected.

        - admin account uses ADMIN_PASSWORD
        - non-admin accounts use DEFAULT_USER_PASSWORD
        """
        expected_password = self._resolve_expected_password(profile)
        if not expected_password:
            return False
        return secrets.compare_digest(password, expected_password)

    def _resolve_expected_password(self, profile: Profile) -> str:
        if profile.email.lower() == settings.ADMIN_EMAIL.lower():
            return settings.ADMIN_PASSWORD
        return settings.DEFAULT_USER_PASSWORD


auth_service = AuthService()
