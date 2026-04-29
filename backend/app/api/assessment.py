from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import AssessmentCriteria, User, Batch
from app.schemas.schemas import (
    AssessmentCriteriaIn, AssessmentCriteriaOut, AssessmentCriteriaUpdateIn,
)
from app.core.deps import require_tl, get_current_user

router = APIRouter(prefix="/api/assessment-criteria", tags=["assessment-criteria"])


def _tl_tech_stacks(tl: User, db: Session) -> list[str]:
    """Return all tech stacks managed by this TL (via their batch assignments)."""
    batches = db.query(Batch).filter(Batch.tl_id == tl.id).all()
    return list({b.tech_stack for b in batches})


@router.post("", response_model=AssessmentCriteriaOut, status_code=201)
def create_criteria(
    payload: AssessmentCriteriaIn,
    db: Session = Depends(get_db),
    tl: User = Depends(require_tl),
):
    allowed = _tl_tech_stacks(tl, db)
    if payload.tech_stack not in allowed:
        raise HTTPException(403, f"You do not manage the '{payload.tech_stack}' stack")

    c = AssessmentCriteria(
        tech_stack=payload.tech_stack,
        name=payload.name,
        description=payload.description,
        max_points=payload.max_points,
        order_index=payload.order_index,
        created_by=tl.id,
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.get("", response_model=List[AssessmentCriteriaOut])
def list_criteria(
    tech_stack: Optional[str] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(AssessmentCriteria)
    if tech_stack:
        q = q.filter(AssessmentCriteria.tech_stack == tech_stack)
    return q.order_by(AssessmentCriteria.tech_stack, AssessmentCriteria.order_index).all()


@router.patch("/{criteria_id}", response_model=AssessmentCriteriaOut)
def update_criteria(
    criteria_id: UUID,
    payload: AssessmentCriteriaUpdateIn,
    db: Session = Depends(get_db),
    tl: User = Depends(require_tl),
):
    c = db.query(AssessmentCriteria).filter(AssessmentCriteria.id == criteria_id).first()
    if not c:
        raise HTTPException(404, "Criteria not found")

    allowed = _tl_tech_stacks(tl, db)
    if c.tech_stack not in allowed:
        raise HTTPException(403, "Not your tech stack")

    if payload.name is not None:
        c.name = payload.name
    if payload.description is not None:
        c.description = payload.description
    if payload.max_points is not None:
        c.max_points = payload.max_points
    if payload.order_index is not None:
        c.order_index = payload.order_index

    db.commit()
    db.refresh(c)
    return c


@router.delete("/{criteria_id}")
def delete_criteria(
    criteria_id: UUID,
    db: Session = Depends(get_db),
    tl: User = Depends(require_tl),
):
    c = db.query(AssessmentCriteria).filter(AssessmentCriteria.id == criteria_id).first()
    if not c:
        raise HTTPException(404, "Criteria not found")

    allowed = _tl_tech_stacks(tl, db)
    if c.tech_stack not in allowed:
        raise HTTPException(403, "Not your tech stack")

    db.delete(c)
    db.commit()
    return {"ok": True}
