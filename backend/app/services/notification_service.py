from uuid import UUID

from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.schemas.notification import NotificationCreate, NotificationUpdate
from app.services.base import CRUDService
from app.services.exceptions import ConflictError


class NotificationService(CRUDService[Notification]):
    model = Notification
    resource_name = "Notification"
    table_name = "notifications"

    def create_notification(self, db: Session, payload: NotificationCreate) -> Notification:
        self._ensure_profile_exists(db, payload.user_id)
        return self.create(
            db,
            {
                "user_id": payload.user_id,
                "title": payload.title.strip(),
                "message": payload.message.strip(),
                "is_read": False,
            },
        )

    def update_notification(
        self,
        db: Session,
        notification_id: UUID,
        payload: NotificationUpdate,
    ) -> Notification:
        return self.update(db, notification_id, {"is_read": payload.is_read})

    def _ensure_profile_exists(self, db: Session, profile_id: UUID) -> None:
        from app.models.profile import Profile

        if db.get(Profile, profile_id) is None:
            raise ConflictError(f"Profile '{profile_id}' does not exist.")


notification_service = NotificationService()
