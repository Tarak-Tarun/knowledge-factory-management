from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.models import (
    Placement, HiringPartner, User, UserRole,
)
from app.schemas.schemas import (
    PlacementIn, PlacementUpdateIn, PlacementRecordOut,
)
from app.core.deps import require_admin, require_admin_or_tl, get_current_user

router = APIRouter(prefix="/api/placements", tags=["placements"])

VALID_STATUS = {"OFFERED", "JOINED", "REJECTED", "WITHDRAWN"}


def _to_out(p: Placement, intern: Optional[User], partner: Optional[HiringPartner]) -> dict:
    return {
        "id": p.id,
        "intern_id": p.intern_id,
        "partner_id": p.partner_id,
        "role_title": p.role_title,
        "status": p.status,
        "offer_date": p.offer_date,
        "join_date": p.join_date,
        "ctc": p.ctc,
        "notes": p.notes,
        "created_at": p.created_at,
        "updated_at": p.updated_at,
        "intern_name": intern.name if intern else None,
        "intern_email": intern.email if intern else None,
        "partner_name": partner.name if partner else None,
    }


@router.get("", response_model=List[PlacementRecordOut])
def list_placements(
    intern_id: Optional[UUID] = None,
    partner_id: Optional[UUID] = None,
    status_f: Optional[str] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_or_tl),
):
    q = db.query(Placement)
    if intern_id:
        q = q.filter(Placement.intern_id == intern_id)
    if partner_id:
        q = q.filter(Placement.partner_id == partner_id)
    if status_f:
        q = q.filter(Placement.status == status_f)
    rows = q.order_by(Placement.created_at.desc()).all()

    # denormalise once
    intern_ids = {r.intern_id for r in rows}
    partner_ids = {r.partner_id for r in rows}
    interns = {u.id: u for u in db.query(User).filter(User.id.in_(intern_ids)).all()} if intern_ids else {}
    partners = {p.id: p for p in db.query(HiringPartner).filter(HiringPartner.id.in_(partner_ids)).all()} if partner_ids else {}

    return [_to_out(r, interns.get(r.intern_id), partners.get(r.partner_id)) for r in rows]


@router.post("", response_model=PlacementRecordOut, status_code=201)
def create_placement(
    payload: PlacementIn,
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin),
):
    if payload.status not in VALID_STATUS:
        raise HTTPException(400, f"Invalid status — must be one of {sorted(VALID_STATUS)}")

    intern = db.query(User).filter(User.id == payload.intern_id, User.role == UserRole.INTERN).first()
    if not intern:
        raise HTTPException(404, "Intern not found")
    partner = db.query(HiringPartner).filter(HiringPartner.id == payload.partner_id).first()
    if not partner:
        raise HTTPException(404, "Hiring partner not found")

    existing = db.query(Placement).filter(
        Placement.intern_id == payload.intern_id,
        Placement.partner_id == payload.partner_id,
    ).first()
    if existing:
        raise HTTPException(409, "A placement record already exists for this intern + partner — edit it instead")

    p = Placement(
        intern_id=payload.intern_id,
        partner_id=payload.partner_id,
        role_title=payload.role_title,
        status=payload.status,
        offer_date=payload.offer_date,
        join_date=payload.join_date,
        ctc=payload.ctc,
        notes=payload.notes,
        created_by=actor.id,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return _to_out(p, intern, partner)


@router.patch("/{placement_id}", response_model=PlacementRecordOut)
def update_placement(
    placement_id: UUID,
    payload: PlacementUpdateIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    p = db.query(Placement).filter(Placement.id == placement_id).first()
    if not p:
        raise HTTPException(404, "Placement not found")
    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] not in VALID_STATUS:
        raise HTTPException(400, f"Invalid status — must be one of {sorted(VALID_STATUS)}")
    for k, v in data.items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    intern = db.query(User).filter(User.id == p.intern_id).first()
    partner = db.query(HiringPartner).filter(HiringPartner.id == p.partner_id).first()
    return _to_out(p, intern, partner)


@router.delete("/{placement_id}")
def delete_placement(
    placement_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    p = db.query(Placement).filter(Placement.id == placement_id).first()
    if not p:
        raise HTTPException(404, "Placement not found")
    db.delete(p)
    db.commit()
    return {"ok": True, "deleted_id": str(placement_id)}
