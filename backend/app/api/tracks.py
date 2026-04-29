from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.models import LearningTrack, WeeklyPlan, User
from app.schemas.schemas import (
    LearningTrackIn, LearningTrackUpdateIn,
    LearningTrackOut, LearningTrackDetailOut, WeeklyPlanOut,
)
from app.core.deps import require_admin, get_current_user

router = APIRouter(prefix="/api/tracks", tags=["learning-tracks"])


def _to_out(track: LearningTrack, week_count: int) -> dict:
    return {
        "id": track.id,
        "name": track.name,
        "tech_stack": track.tech_stack,
        "description": track.description,
        "total_weeks": track.total_weeks,
        "is_active": track.is_active,
        "created_by": track.created_by,
        "created_at": track.created_at,
        "updated_at": track.updated_at,
        "week_count": week_count,
    }


@router.get("", response_model=List[LearningTrackOut])
def list_tracks(
    tech_stack: Optional[str] = None,
    active_only: bool = Query(default=False),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """List all learning tracks. Visible to any authenticated user so TLs and
    interns can browse the catalog."""
    q = db.query(LearningTrack)
    if tech_stack:
        q = q.filter(LearningTrack.tech_stack == tech_stack)
    if active_only:
        q = q.filter(LearningTrack.is_active.is_(True))
    tracks = q.order_by(LearningTrack.created_at.desc()).all()

    # Single grouped count keeps this O(1) round-trips regardless of #tracks
    from sqlalchemy import func
    rows = (
        db.query(WeeklyPlan.tech_stack, func.count(WeeklyPlan.id))
          .group_by(WeeklyPlan.tech_stack)
          .all()
    )
    by_stack = {stack: cnt for stack, cnt in rows}

    return [_to_out(t, by_stack.get(t.tech_stack, 0)) for t in tracks]


@router.get("/{track_id}", response_model=LearningTrackDetailOut)
def get_track(
    track_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Return a track plus every WeeklyPlan that shares its tech_stack,
    ordered by week_number. This is the read endpoint the intern's MyPlan
    page and the TL track-overview card should call."""
    t = db.query(LearningTrack).filter(LearningTrack.id == track_id).first()
    if not t:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Track not found")

    weeks = (
        db.query(WeeklyPlan)
          .filter(WeeklyPlan.tech_stack == t.tech_stack)
          .order_by(WeeklyPlan.week_number.asc())
          .all()
    )
    payload = _to_out(t, len(weeks))
    payload["weeks"] = [WeeklyPlanOut.model_validate(w) for w in weeks]
    return payload


@router.post("", response_model=LearningTrackOut, status_code=201)
def create_track(
    payload: LearningTrackIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if db.query(LearningTrack).filter(LearningTrack.name == payload.name).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "A track with that name already exists")

    t = LearningTrack(
        name=payload.name,
        tech_stack=payload.tech_stack,
        description=payload.description,
        total_weeks=payload.total_weeks,
        is_active=payload.is_active,
        created_by=admin.id,
    )
    db.add(t)
    db.commit()
    db.refresh(t)

    week_count = (
        db.query(WeeklyPlan).filter(WeeklyPlan.tech_stack == t.tech_stack).count()
    )
    return _to_out(t, week_count)


@router.patch("/{track_id}", response_model=LearningTrackOut)
def update_track(
    track_id: UUID,
    payload: LearningTrackUpdateIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    t = db.query(LearningTrack).filter(LearningTrack.id == track_id).first()
    if not t:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Track not found")

    if payload.name is not None and payload.name != t.name:
        if db.query(LearningTrack).filter(LearningTrack.name == payload.name).first():
            raise HTTPException(status.HTTP_409_CONFLICT, "A track with that name already exists")
        t.name = payload.name
    if payload.tech_stack is not None:
        t.tech_stack = payload.tech_stack
    if payload.description is not None:
        t.description = payload.description
    if payload.total_weeks is not None:
        t.total_weeks = payload.total_weeks
    if payload.is_active is not None:
        t.is_active = payload.is_active

    db.commit()
    db.refresh(t)
    week_count = (
        db.query(WeeklyPlan).filter(WeeklyPlan.tech_stack == t.tech_stack).count()
    )
    return _to_out(t, week_count)


@router.delete("/{track_id}")
def delete_track(
    track_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Hard-delete a track. Underlying WeeklyPlan rows (which are keyed by
    tech_stack, not by track_id) are intentionally left intact so that
    existing intern progress and submissions are not disturbed."""
    t = db.query(LearningTrack).filter(LearningTrack.id == track_id).first()
    if not t:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Track not found")
    db.delete(t)
    db.commit()
    return {"ok": True, "deleted_id": str(track_id)}
