from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.models.profile import Profile
from app.schemas.profile import ProfileCreate, ProfileUpdate
from app.services.base import CRUDService
from app.services.exceptions import ConflictError, ValidationError

VALID_PROFILE_ROLES = {"ADMIN", "TECHNICAL_LEAD", "INTERN"}


class ProfileService(CRUDService[Profile]):
    model = Profile
    resource_name = "Profile"
    table_name = "profiles"

    def create_profile(self, db: Session, payload: ProfileCreate) -> Profile:
        role = payload.role.strip().upper()
        if role not in VALID_PROFILE_ROLES:
            raise ValidationError(f"Role must be one of: {', '.join(sorted(VALID_PROFILE_ROLES))}.")
        if payload.batch_id is not None:
            self._ensure_batch_exists(db, payload.batch_id)

        return self.create(
            db,
            {
                "id": uuid4(),
                "name": payload.name.strip(),
                "email": payload.email.lower(),
                "role": role,
                "tech_stack": payload.tech_stack,
                "batch_id": payload.batch_id,
            },
        )

    def list_profiles(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100,
        role: str | None = None,
        batch_id: UUID | None = None,
    ) -> list[Profile]:
        query = db.query(Profile)
        if role:
            query = query.filter(Profile.role == role.strip().upper())
        if batch_id:
            query = query.filter(Profile.batch_id == batch_id)
        return query.order_by(Profile.created_at.desc()).offset(skip).limit(limit).all()

    def update_profile(self, db: Session, profile_id: UUID, payload: ProfileUpdate) -> Profile:
        updates = payload.model_dump(exclude_unset=True)
        if "batch_id" in updates and updates["batch_id"] is not None:
            self._ensure_batch_exists(db, updates["batch_id"])
        if "name" in updates and updates["name"] is not None:
            updates["name"] = updates["name"].strip()
        return self.update(db, profile_id, updates)

    def _ensure_batch_exists(self, db: Session, batch_id: UUID) -> None:
        from app.models.batch import Batch

        if db.get(Batch, batch_id) is None:
            raise ConflictError(f"Batch '{batch_id}' does not exist.")


profile_service = ProfileService()
