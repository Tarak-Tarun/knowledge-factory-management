from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import Batch, User, UserRole, District
from app.schemas.schemas import BatchCreateIn, BatchOut
from app.core.deps import require_admin, get_current_user
from app.services.scoring import current_week_for_batch

router = APIRouter(prefix="/api/batches", tags=["batches"])


def _to_out(b: Batch) -> BatchOut:
    return BatchOut(
        id=b.id, name=b.name, district=b.district, tech_stack=b.tech_stack,
        start_date=b.start_date, duration_weeks=b.duration_weeks, tl_id=b.tl_id,
        current_week=current_week_for_batch(b.start_date, b.duration_weeks),
    )


@router.post("", response_model=BatchOut, status_code=201)
def create_batch(payload: BatchCreateIn, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    if payload.tl_id:
        tl = db.query(User).filter(User.id == payload.tl_id, User.role == UserRole.TECHNICAL_LEAD).first()
        if not tl:
            raise HTTPException(400, "Invalid TL")
        # one TL per batch
        if db.query(Batch).filter(Batch.tl_id == payload.tl_id).first():
            raise HTTPException(409, "TL already assigned to a batch")

    # Get or create district
    district = db.query(District).filter(District.name == payload.district).first()
    if not district:
        district = District(name=payload.district)
        db.add(district)
        db.commit()
        db.refresh(district)

    # Create batch with district_id
    b = Batch(
        name=payload.name,
        district=payload.district,
        district_id=district.id,
        tech_stack=payload.tech_stack,
        start_date=payload.start_date,
        duration_weeks=payload.duration_weeks,
        tl_id=payload.tl_id,
    )
    db.add(b)
    db.commit()
    db.refresh(b)
    return _to_out(b)


@router.get("", response_model=List[BatchOut])
def list_batches(
    district: Optional[str] = None,
    tech_stack: Optional[str] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(Batch)
    if district:
        q = q.filter(Batch.district == district)
    if tech_stack:
        q = q.filter(Batch.tech_stack == tech_stack)

    if actor.role == UserRole.TECHNICAL_LEAD:
        q = q.filter(Batch.tl_id == actor.id)
    elif actor.role == UserRole.INTERN:
        q = q.filter(Batch.id == actor.batch_id)

    return [_to_out(b) for b in q.order_by(Batch.start_date.desc()).all()]


@router.post("/{batch_id}/assign-tl/{tl_id}", response_model=BatchOut)
def assign_tl(batch_id: UUID, tl_id: UUID, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    b = db.query(Batch).filter(Batch.id == batch_id).first()
    if not b:
        raise HTTPException(404, "Batch not found")
    tl = db.query(User).filter(User.id == tl_id, User.role == UserRole.TECHNICAL_LEAD).first()
    if not tl:
        raise HTTPException(400, "Invalid TL")
    if db.query(Batch).filter(Batch.tl_id == tl_id, Batch.id != batch_id).first():
        raise HTTPException(409, "TL already assigned elsewhere")
    b.tl_id = tl_id
    db.commit()
    db.refresh(b)
    return _to_out(b)
