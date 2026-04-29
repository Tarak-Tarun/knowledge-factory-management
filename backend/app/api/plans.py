from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import WeeklyPlan, Task, User, UserRole, Batch, Notification
from app.schemas.schemas import WeeklyPlanIn, WeeklyPlanOut, WeeklyPlanUpdateIn
from app.core.deps import require_admin, get_current_user
from app.services.scoring import current_week_for_batch

router = APIRouter(prefix="/api/plans", tags=["weekly-plans"])


@router.post("", response_model=WeeklyPlanOut, status_code=201)
def create_plan(payload: WeeklyPlanIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    existing = db.query(WeeklyPlan).filter(
        WeeklyPlan.week_number == payload.week_number,
        WeeklyPlan.tech_stack == payload.tech_stack,
    ).first()
    if existing:
        raise HTTPException(409, "Plan already exists for that week + tech stack")

    plan = WeeklyPlan(
        week_number=payload.week_number,
        tech_stack=payload.tech_stack,
        title=payload.title,
        description=payload.description,
        created_by=admin.id,
    )
    db.add(plan)
    db.flush()
    for t in payload.tasks:
        db.add(Task(plan_id=plan.id, **t.model_dump()))

    # Notify interns of matching tech stack
    interns = db.query(User).filter(
        User.role == UserRole.INTERN, User.tech_stack == payload.tech_stack
    ).all()
    for i in interns:
        db.add(Notification(
            user_id=i.id,
            title=f"Week {plan.week_number} plan released",
            message=plan.title,
            kind="PLAN_RELEASED",
        ))

    db.commit()
    db.refresh(plan)
    return plan


@router.get("", response_model=List[WeeklyPlanOut])
def list_plans(
    tech_stack: Optional[str] = None,
    week_number: Optional[int] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(WeeklyPlan)
    if tech_stack:
        q = q.filter(WeeklyPlan.tech_stack == tech_stack)
    if week_number:
        q = q.filter(WeeklyPlan.week_number == week_number)

    # Interns: only their tech stack and only up to their current week
    if actor.role == UserRole.INTERN:
        if not actor.batch_id or not actor.tech_stack:
            return []
        batch = db.query(Batch).filter(Batch.id == actor.batch_id).first()
        if not batch:
            return []
        cw = current_week_for_batch(batch.start_date, batch.duration_weeks)
        q = q.filter(WeeklyPlan.tech_stack == actor.tech_stack, WeeklyPlan.week_number <= cw)

    return q.order_by(WeeklyPlan.week_number).all()


@router.get("/current", response_model=Optional[WeeklyPlanOut])
def current_week_plan(db: Session = Depends(get_db), actor: User = Depends(get_current_user)):
    """Intern-focused: returns the plan for the intern's current week.

    Resolution order (most-specific wins):
      1. Batch-level override   (BatchPlanMapping)
      2. District-level override (DistrictPlanMapping)
      3. Default plan for the intern's tech_stack
    """
    if actor.role != UserRole.INTERN or not actor.batch_id or not actor.tech_stack:
        raise HTTPException(400, "Only available for interns")
    batch = db.query(Batch).filter(Batch.id == actor.batch_id).first()
    if not batch:
        return None
    cw = current_week_for_batch(batch.start_date, batch.duration_weeks)

    from app.models.models import DistrictPlanMapping, BatchPlanMapping

    # 1) batch-specific override (highest priority)
    batch_override = db.query(BatchPlanMapping).filter(
        BatchPlanMapping.batch_id == batch.id,
        BatchPlanMapping.week_number == cw,
    ).first()
    if batch_override:
        plan = db.query(WeeklyPlan).filter(WeeklyPlan.id == batch_override.plan_id).first()
        if plan:
            return plan

    # 2) district-specific override
    district_override = db.query(DistrictPlanMapping).filter(
        DistrictPlanMapping.district == batch.district,
        DistrictPlanMapping.week_number == cw,
    ).first()
    if district_override:
        plan = db.query(WeeklyPlan).filter(WeeklyPlan.id == district_override.plan_id).first()
        if plan:
            return plan

    # 3) default tech-stack plan
    return db.query(WeeklyPlan).filter(
        WeeklyPlan.tech_stack == actor.tech_stack,
        WeeklyPlan.week_number == cw,
    ).first()


@router.patch("/{plan_id}", response_model=WeeklyPlanOut)
def update_plan(
    plan_id: UUID,
    payload: WeeklyPlanUpdateIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    plan = db.query(WeeklyPlan).filter(WeeklyPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Plan not found")

    if payload.title is not None:
        plan.title = payload.title
    if payload.description is not None:
        plan.description = payload.description

    if payload.tasks is not None:
        # replace all tasks
        for t in plan.tasks:
            db.delete(t)
        db.flush()
        for t in payload.tasks:
            db.add(Task(plan_id=plan.id, **t.model_dump()))

    db.commit()
    db.refresh(plan)
    return plan


@router.delete("/{plan_id}")
def delete_plan(plan_id: UUID, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    plan = db.query(WeeklyPlan).filter(WeeklyPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Plan not found")
    db.delete(plan)
    db.commit()
    return {"ok": True}
