from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.models import HiringPartner, User
from app.schemas.schemas import (
    HiringPartnerIn, HiringPartnerUpdateIn, HiringPartnerOut,
)
from app.core.deps import require_admin, get_current_user

router = APIRouter(prefix="/api/partners", tags=["hiring-partners"])


@router.get("", response_model=List[HiringPartnerOut])
def list_partners(
    active_only: bool = Query(default=False),
    tech_stack: Optional[str] = None,
    hiring_status: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Visible to any authenticated user so TLs/interns can browse the
    placement pipeline. Filters narrow the list."""
    q = db.query(HiringPartner)
    if active_only:
        q = q.filter(HiringPartner.is_active.is_(True))
    if hiring_status:
        q = q.filter(HiringPartner.hiring_status == hiring_status)
    partners = q.order_by(HiringPartner.created_at.desc()).all()
    if tech_stack:
        ts = tech_stack.lower()
        partners = [p for p in partners if p.tech_stacks and ts in p.tech_stacks.lower()]
    return partners


@router.get("/{partner_id}", response_model=HiringPartnerOut)
def get_partner(partner_id: UUID, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    p = db.query(HiringPartner).filter(HiringPartner.id == partner_id).first()
    if not p:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Partner not found")
    return p


@router.post("", response_model=HiringPartnerOut, status_code=201)
def create_partner(
    payload: HiringPartnerIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    if db.query(HiringPartner).filter(HiringPartner.name == payload.name).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "A partner with that name already exists")
    p = HiringPartner(**payload.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@router.patch("/{partner_id}", response_model=HiringPartnerOut)
def update_partner(
    partner_id: UUID,
    payload: HiringPartnerUpdateIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    p = db.query(HiringPartner).filter(HiringPartner.id == partner_id).first()
    if not p:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Partner not found")

    data = payload.model_dump(exclude_unset=True)
    if "name" in data and data["name"] != p.name:
        if db.query(HiringPartner).filter(HiringPartner.name == data["name"]).first():
            raise HTTPException(status.HTTP_409_CONFLICT, "A partner with that name already exists")
    for k, v in data.items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    return p


@router.delete("/{partner_id}")
def delete_partner(partner_id: UUID, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    p = db.query(HiringPartner).filter(HiringPartner.id == partner_id).first()
    if not p:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Partner not found")
    db.delete(p)
    db.commit()
    return {"ok": True, "deleted_id": str(partner_id)}
