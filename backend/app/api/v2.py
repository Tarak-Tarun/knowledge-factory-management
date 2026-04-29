"""Extra endpoints added in v2: intern projects/uploads, announcements,
district-plan overrides, attendance check-in, intern profile."""
import os
import uuid as _uuid
from datetime import date, datetime
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.models.models import (
    User, UserRole, Batch, Attendance, AttendanceStatus, District,
    InternProject, Announcement, DistrictPlanMapping, WeeklyPlan,
    Notification, BatchPlanMapping,
)
from app.schemas.schemas import (
    InternProjectIn, InternProjectOut,
    AnnouncementIn, AnnouncementOut,
    DistrictCreateIn, DistrictOut,
    DistrictPlanMappingIn, DistrictPlanMappingOut,
    BatchPlanMappingIn, BatchPlanMappingOut,
    InternProfileOut,
)
from app.core.deps import (
    get_current_user, require_admin, require_intern, require_admin_or_tl,
)
from app.services.scoring import current_week_for_batch

router = APIRouter(prefix="/api", tags=["v2-features"])


UPLOAD_DIR = os.path.join(os.getcwd(), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ============================================================
#  ATTENDANCE CHECK-IN (intern self-marks; notifies TL)
# ============================================================
@router.post("/attendance/check-in")
def attendance_check_in(db: Session = Depends(get_db), intern: User = Depends(require_intern)):
    today = date.today()
    existing = db.query(Attendance).filter(
        Attendance.user_id == intern.id, Attendance.day == today
    ).first()
    if existing:
        return {"ok": True, "already_marked": True, "day": str(today)}

    db.add(Attendance(user_id=intern.id, day=today, status=AttendanceStatus.PRESENT))

    # notify the TL
    if intern.batch_id:
        batch = db.query(Batch).filter(Batch.id == intern.batch_id).first()
        if batch and batch.tl_id:
            db.add(Notification(
                user_id=batch.tl_id,
                title=f"{intern.name} checked in",
                message=f"{intern.name} marked attendance for {today}.",
                kind="INFO",
            ))

    db.commit()
    return {"ok": True, "already_marked": False, "day": str(today)}


@router.get("/attendance/today")
def attendance_today(db: Session = Depends(get_db), intern: User = Depends(require_intern)):
    today = date.today()
    rec = db.query(Attendance).filter(
        Attendance.user_id == intern.id, Attendance.day == today
    ).first()
    return {"checked_in": bool(rec), "day": str(today)}


# ============================================================
#  INTERN PROJECTS / WEEKLY WORK PROOFS
# ============================================================
@router.post("/projects", response_model=InternProjectOut, status_code=201)
async def submit_project(
    week_number: int = Form(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    project_url: Optional[str] = Form(None),
    kind: str = Form("WEEKLY_WORK"),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    intern: User = Depends(require_intern),
):
    file_path = None
    if file and file.filename:
        ext = os.path.splitext(file.filename)[1]
        safe_name = f"{intern.id}_{_uuid.uuid4().hex}{ext}"
        full = os.path.join(UPLOAD_DIR, safe_name)
        with open(full, "wb") as f:
            f.write(await file.read())
        file_path = safe_name  # store relative name only

    p = InternProject(
        intern_id=intern.id,
        week_number=week_number,
        title=title,
        description=description,
        project_url=project_url,
        file_path=file_path,
        kind=kind,
    )
    db.add(p)

    # Notify TL of new submission
    if intern.batch_id:
        batch = db.query(Batch).filter(Batch.id == intern.batch_id).first()
        if batch and batch.tl_id:
            db.add(Notification(
                user_id=batch.tl_id,
                title=f"New work submitted by {intern.name}",
                message=f"Week {week_number}: {title}",
                kind="INFO",
            ))

    db.commit()
    db.refresh(p)
    return p


@router.get("/projects", response_model=List[InternProjectOut])
def list_projects(
    intern_id: Optional[UUID] = None,
    week_number: Optional[int] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(InternProject)
    if actor.role == UserRole.INTERN:
        q = q.filter(InternProject.intern_id == actor.id)
    elif actor.role == UserRole.TECHNICAL_LEAD:
        my_intern_ids = [
            u.id for u in db.query(User).filter(
                User.role == UserRole.INTERN,
                User.batch_id.in_(
                    [b.id for b in db.query(Batch).filter(Batch.tl_id == actor.id).all()]
                ),
            ).all()
        ]
        q = q.filter(InternProject.intern_id.in_(my_intern_ids))

    if intern_id:
        q = q.filter(InternProject.intern_id == intern_id)
    if week_number:
        q = q.filter(InternProject.week_number == week_number)

    return q.order_by(InternProject.created_at.desc()).all()


@router.get("/projects/{project_id}/file")
def download_file(project_id: UUID, db: Session = Depends(get_db), actor: User = Depends(get_current_user)):
    p = db.query(InternProject).filter(InternProject.id == project_id).first()
    if not p or not p.file_path:
        raise HTTPException(404, "File not found")

    # access control
    if actor.role == UserRole.INTERN and p.intern_id != actor.id:
        raise HTTPException(403, "Not your file")
    if actor.role == UserRole.TECHNICAL_LEAD:
        intern = db.query(User).filter(User.id == p.intern_id).first()
        batch = db.query(Batch).filter(Batch.id == intern.batch_id).first() if intern else None
        if not batch or batch.tl_id != actor.id:
            raise HTTPException(403, "Not your intern")

    full = os.path.join(UPLOAD_DIR, p.file_path)
    if not os.path.exists(full):
        raise HTTPException(404, "File missing on disk")
    return FileResponse(full, filename=p.file_path)


@router.delete("/projects/{project_id}")
def delete_project(project_id: UUID, db: Session = Depends(get_db), intern: User = Depends(require_intern)):
    p = db.query(InternProject).filter(
        InternProject.id == project_id, InternProject.intern_id == intern.id
    ).first()
    if not p:
        raise HTTPException(404, "Not found")
    if p.file_path:
        try:
            os.remove(os.path.join(UPLOAD_DIR, p.file_path))
        except OSError:
            pass
    db.delete(p)
    db.commit()
    return {"ok": True}


# ============================================================
#  ANNOUNCEMENTS (hackathons, capstone, plan changes)
# ============================================================
@router.post("/announcements", response_model=AnnouncementOut, status_code=201)
def create_announcement(
    payload: AnnouncementIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    a = Announcement(**payload.model_dump(), created_by=admin.id)
    db.add(a)
    db.flush()

    # notify matching users
    q = db.query(User).filter(User.role.in_([UserRole.INTERN, UserRole.TECHNICAL_LEAD]))
    if a.target_district:
        b_ids = [b.id for b in db.query(Batch).filter(Batch.district == a.target_district).all()]
        q = q.filter(User.batch_id.in_(b_ids))
    if a.target_tech_stack:
        q = q.filter(User.tech_stack == a.target_tech_stack)

    for u in q.all():
        db.add(Notification(
            user_id=u.id,
            title=f"[{a.kind}] {a.title}",
            message=a.body[:200],
            kind=a.kind,
        ))

    db.commit()
    db.refresh(a)
    return a


@router.get("/announcements", response_model=List[AnnouncementOut])
def list_announcements(
    kind: Optional[str] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(Announcement)
    if kind:
        q = q.filter(Announcement.kind == kind)

    # Interns: filter by their district + tech_stack
    if actor.role == UserRole.INTERN and actor.batch_id:
        batch = db.query(Batch).filter(Batch.id == actor.batch_id).first()
        if batch:
            q = q.filter(
                ((Announcement.target_district.is_(None)) | (Announcement.target_district == batch.district)) &
                ((Announcement.target_tech_stack.is_(None)) | (Announcement.target_tech_stack == actor.tech_stack))
            )

    return q.order_by(Announcement.created_at.desc()).all()


@router.delete("/announcements/{ann_id}")
def delete_announcement(ann_id: UUID, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    a = db.query(Announcement).filter(Announcement.id == ann_id).first()
    if not a:
        raise HTTPException(404, "Not found")
    db.delete(a)
    db.commit()
    return {"ok": True}


# ============================================================
#  DISTRICTS (CRUD operations)
# ============================================================
@router.post("/districts", response_model=DistrictOut, status_code=201)
def create_district(
    payload: DistrictCreateIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Create a new district"""
    # Check if district already exists
    existing = db.query(District).filter(District.name == payload.name).first()
    if existing:
        raise HTTPException(400, f"District '{payload.name}' already exists")

    district = District(name=payload.name)
    db.add(district)
    db.commit()
    db.refresh(district)
    return district


@router.get("/districts", response_model=List[DistrictOut])
def list_districts(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """List all districts"""
    return db.query(District).order_by(District.name).all()


@router.get("/districts/{district_id}", response_model=DistrictOut)
def get_district(district_id: UUID, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """Get a specific district"""
    district = db.query(District).filter(District.id == district_id).first()
    if not district:
        raise HTTPException(404, "District not found")
    return district


@router.patch("/districts/{district_id}", response_model=DistrictOut)
def update_district(
    district_id: UUID,
    payload: DistrictCreateIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Update a district"""
    district = db.query(District).filter(District.id == district_id).first()
    if not district:
        raise HTTPException(404, "District not found")

    # Check if new name already exists (and it's not the same district)
    if payload.name != district.name:
        existing = db.query(District).filter(District.name == payload.name).first()
        if existing:
            raise HTTPException(400, f"District '{payload.name}' already exists")

    district.name = payload.name
    db.commit()
    db.refresh(district)
    return district


@router.delete("/districts/{district_id}")
def delete_district(
    district_id: UUID,
    force: bool = False,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Delete a district. Pass ?force=true to delete even if it has batches (batches are also deleted, interns unassigned)."""
    district = db.query(District).filter(District.id == district_id).first()
    if not district:
        raise HTTPException(404, "District not found")

    batches = db.query(Batch).filter(Batch.district_id == district_id).all()
    if batches and not force:
        raise HTTPException(
            400,
            f"District has {len(batches)} batch(es). Pass ?force=true to delete anyway (batches will also be deleted, interns unassigned).",
        )

    # Cascade: unassign interns then delete batches
    for b in batches:
        members = db.query(User).filter(User.batch_id == b.id).all()
        for m in members:
            m.batch_id = None
        db.delete(b)

    db.delete(district)
    db.commit()
    return {"ok": True, "deleted_batches": len(batches)}


# ============================================================
#  DISTRICT-PLAN MAPPINGS (admin overrides which plan a district sees)
# ============================================================
@router.post("/district-plan-mapping", response_model=DistrictPlanMappingOut, status_code=201)
def map_district_plan(
    payload: DistrictPlanMappingIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    plan = db.query(WeeklyPlan).filter(WeeklyPlan.id == payload.plan_id).first()
    if not plan:
        raise HTTPException(400, "Plan not found")
    if plan.week_number != payload.week_number:
        raise HTTPException(400, f"Plan is for week {plan.week_number}, not {payload.week_number}")

    # The DistrictPlanMapping table has BOTH a NOT NULL `district_id` FK and a
    # legacy NOT NULL `district` name column. The incoming payload only carries
    # the district *name*, so look up the District row to get its UUID.
    district_row = db.query(District).filter(District.name == payload.district).first()
    if not district_row:
        raise HTTPException(400, f"District '{payload.district}' does not exist — create it first")

    existing = db.query(DistrictPlanMapping).filter(
        DistrictPlanMapping.district_id == district_row.id,
        DistrictPlanMapping.week_number == payload.week_number,
    ).first()
    if existing:
        existing.plan_id = payload.plan_id
        db.commit()
        db.refresh(existing)
        return existing

    m = DistrictPlanMapping(
        district_id=district_row.id,
        district=district_row.name,
        week_number=payload.week_number,
        plan_id=payload.plan_id,
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.get("/district-plan-mapping", response_model=List[DistrictPlanMappingOut])
def list_district_mappings(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(DistrictPlanMapping).all()


@router.patch("/district-plan-mapping/{mapping_id}", response_model=DistrictPlanMappingOut)
def update_district_mapping(
    mapping_id: UUID,
    payload: DistrictPlanMappingIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Update the learning track for a district-plan mapping"""
    m = db.query(DistrictPlanMapping).filter(DistrictPlanMapping.id == mapping_id).first()
    if not m:
        raise HTTPException(404, "Mapping not found")

    plan = db.query(WeeklyPlan).filter(WeeklyPlan.id == payload.plan_id).first()
    if not plan:
        raise HTTPException(400, "Plan not found")
    if plan.week_number != m.week_number:
        raise HTTPException(400, f"Plan is for week {plan.week_number}, not {m.week_number}")

    m.plan_id = payload.plan_id
    db.commit()
    db.refresh(m)
    return m


@router.delete("/district-plan-mapping/{mapping_id}")
def delete_district_mapping(mapping_id: UUID, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    m = db.query(DistrictPlanMapping).filter(DistrictPlanMapping.id == mapping_id).first()
    if not m:
        raise HTTPException(404, "Not found")
    db.delete(m)
    db.commit()
    return {"ok": True}


# ============================================================
#  BATCH-PLAN MAPPINGS (admin overrides plan for a specific batch)
# ============================================================
@router.post("/batch-plan-mapping", response_model=BatchPlanMappingOut, status_code=201)
def map_batch_plan(
    payload: BatchPlanMappingIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    batch = db.query(Batch).filter(Batch.id == payload.batch_id).first()
    if not batch:
        raise HTTPException(400, "Batch not found")

    plan = db.query(WeeklyPlan).filter(WeeklyPlan.id == payload.plan_id).first()
    if not plan:
        raise HTTPException(400, "Plan not found")
    if plan.week_number != payload.week_number:
        raise HTTPException(400, f"Plan is for week {plan.week_number}, not {payload.week_number}")

    existing = db.query(BatchPlanMapping).filter(
        BatchPlanMapping.batch_id == payload.batch_id,
        BatchPlanMapping.week_number == payload.week_number,
    ).first()
    if existing:
        existing.plan_id = payload.plan_id
        db.commit()
        db.refresh(existing)
        return existing

    m = BatchPlanMapping(
        batch_id=payload.batch_id,
        week_number=payload.week_number,
        plan_id=payload.plan_id,
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.get("/batch-plan-mapping", response_model=List[BatchPlanMappingOut])
def list_batch_mappings(
    batch_id: Optional[UUID] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    q = db.query(BatchPlanMapping)
    if batch_id:
        q = q.filter(BatchPlanMapping.batch_id == batch_id)
    return q.all()


@router.patch("/batch-plan-mapping/{mapping_id}", response_model=BatchPlanMappingOut)
def update_batch_mapping(
    mapping_id: UUID,
    payload: BatchPlanMappingIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    m = db.query(BatchPlanMapping).filter(BatchPlanMapping.id == mapping_id).first()
    if not m:
        raise HTTPException(404, "Mapping not found")

    plan = db.query(WeeklyPlan).filter(WeeklyPlan.id == payload.plan_id).first()
    if not plan:
        raise HTTPException(400, "Plan not found")
    if plan.week_number != m.week_number:
        raise HTTPException(400, f"Plan is for week {plan.week_number}, not {m.week_number}")

    m.plan_id = payload.plan_id
    db.commit()
    db.refresh(m)
    return m


@router.delete("/batch-plan-mapping/{mapping_id}")
def delete_batch_mapping(mapping_id: UUID, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    m = db.query(BatchPlanMapping).filter(BatchPlanMapping.id == mapping_id).first()
    if not m:
        raise HTTPException(404, "Not found")
    db.delete(m)
    db.commit()
    return {"ok": True}


# ============================================================
#  INTERN PROFILE (batch + tech-stack visible to intern)
# ============================================================
@router.get("/intern/profile", response_model=InternProfileOut)
def intern_profile(db: Session = Depends(get_db), intern: User = Depends(require_intern)):
    batch = db.query(Batch).filter(Batch.id == intern.batch_id).first() if intern.batch_id else None
    tl = None
    cw = 0
    if batch:
        cw = current_week_for_batch(batch.start_date, batch.duration_weeks)
        if batch.tl_id:
            tl = db.query(User).filter(User.id == batch.tl_id).first()

    return InternProfileOut(
        id=intern.id,
        name=intern.name,
        email=intern.email,
        tech_stack=intern.tech_stack,
        batch_name=batch.name if batch else None,
        batch_district=batch.district if batch else None,
        batch_start_date=batch.start_date if batch else None,
        current_week=cw,
        tl_name=tl.name if tl else None,
        tl_email=tl.email if tl else None,
    )


# ============================================================
#  BATCH UPDATE (rename / change start date)
# ============================================================
@router.patch("/batches/{batch_id}")
def update_batch(
    batch_id: UUID,
    payload: dict,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    b = db.query(Batch).filter(Batch.id == batch_id).first()
    if not b:
        raise HTTPException(404, "Batch not found")
    allowed = {"name", "district", "tech_stack", "duration_weeks"}
    for k, v in payload.items():
        if k in allowed and v is not None:
            setattr(b, k, v)
    if "start_date" in payload and payload["start_date"]:
        b.start_date = date.fromisoformat(payload["start_date"])
    db.commit()
    db.refresh(b)
    return {
        "id": str(b.id), "name": b.name, "district": b.district,
        "tech_stack": b.tech_stack, "start_date": str(b.start_date),
        "duration_weeks": b.duration_weeks, "tl_id": str(b.tl_id) if b.tl_id else None,
    }


@router.delete("/batches/{batch_id}")
def delete_batch(
    batch_id: UUID,
    force: bool = False,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Delete a batch. If it has members, pass ?force=true to also deactivate them."""
    b = db.query(Batch).filter(Batch.id == batch_id).first()
    if not b:
        raise HTTPException(404, "Batch not found")

    members = db.query(User).filter(User.batch_id == batch_id).all()
    if members and not force:
        raise HTTPException(
            400,
            f"Batch has {len(members)} intern(s). Pass ?force=true to delete anyway (interns will be unassigned).",
        )

    # Unassign interns from this batch (don't delete them)
    for m in members:
        m.batch_id = None

    db.delete(b)
    db.commit()
    return {"ok": True, "unassigned_interns": len(members)}
