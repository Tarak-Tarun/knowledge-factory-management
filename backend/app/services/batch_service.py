from uuid import UUID

from sqlalchemy.orm import Session

from app.models.batch import Batch
from app.models.profile import Profile
from app.schemas.batch import BatchCreate, BatchUpdate
from app.services.base import CRUDService
from app.services.exceptions import ConflictError, ValidationError


class BatchService(CRUDService[Batch]):
    model = Batch
    resource_name = "Batch"
    table_name = "batches"

    def create_batch(self, db: Session, payload: BatchCreate) -> Batch:
        if payload.team_lead_id is not None:
            self._ensure_team_lead(db, payload.team_lead_id)

        return self.create(
            db,
            {
                "name": payload.name.strip(),
                "tech_stack": payload.tech_stack.strip(),
                "start_date": payload.start_date,
                "team_lead_id": payload.team_lead_id,
            },
        )

    def list_batches(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100,
        team_lead_id: UUID | None = None,
    ) -> list[Batch]:
        query = db.query(Batch)
        if team_lead_id:
            query = query.filter(Batch.team_lead_id == team_lead_id)
        return query.order_by(Batch.start_date.desc(), Batch.created_at.desc()).offset(skip).limit(limit).all()

    def update_batch(self, db: Session, batch_id: UUID, payload: BatchUpdate) -> Batch:
        updates = payload.model_dump(exclude_unset=True)
        if "team_lead_id" in updates and updates["team_lead_id"] is not None:
            self._ensure_team_lead(db, updates["team_lead_id"])
        if "name" in updates and updates["name"] is not None:
            updates["name"] = updates["name"].strip()
        if "tech_stack" in updates and updates["tech_stack"] is not None:
            updates["tech_stack"] = updates["tech_stack"].strip()
        return self.update(db, batch_id, updates)

    def _ensure_team_lead(self, db: Session, team_lead_id: UUID) -> None:
        profile = db.get(Profile, team_lead_id)
        if profile is None:
            raise ConflictError(f"Profile '{team_lead_id}' does not exist.")
        if profile.role != "TECHNICAL_LEAD":
            raise ValidationError("Assigned team lead must have role TECHNICAL_LEAD.")


batch_service = BatchService()
