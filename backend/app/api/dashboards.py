from datetime import date, timedelta
from typing import Optional
from uuid import UUID
from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.models.models import (
    User, UserRole, UserStatus, Batch, Evaluation, Attendance,
    AttendanceStatus, WeeklyPlan, Notification, PlacementStatus,
    District, HiringPartner, Placement,
)
from app.schemas.schemas import (
    AdminDashboard, TLDashboard, InternDashboard, PlacementOut, WeeklyPlanOut,
)
from app.core.deps import require_admin, require_tl, require_intern, get_current_user
from app.services.scoring import current_week_for_batch, compute_placement

router = APIRouter(prefix="/api/dashboard", tags=["dashboards"])


# --------- ADMIN ---------
@router.get("/admin")
def admin_dashboard(
    district: Optional[str] = None,
    batch_id: Optional[UUID] = None,
    start_after: Optional[date] = None,
    start_before: Optional[date] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    # filter batches by criteria
    bq = db.query(Batch)
    if district:
        bq = bq.filter(Batch.district == district)
    if batch_id:
        bq = bq.filter(Batch.id == batch_id)
    if start_after:
        bq = bq.filter(Batch.start_date >= start_after)
    if start_before:
        bq = bq.filter(Batch.start_date <= start_before)
    filtered_batches = bq.all()
    filtered_batch_ids = [b.id for b in filtered_batches]

    if filtered_batch_ids:
        total_interns = db.query(func.count(User.id)).filter(
            User.role == UserRole.INTERN, User.batch_id.in_(filtered_batch_ids)
        ).scalar() or 0
    else:
        total_interns = db.query(func.count(User.id)).filter(User.role == UserRole.INTERN).scalar() or 0

    total_tls = db.query(func.count(User.id)).filter(User.role == UserRole.TECHNICAL_LEAD).scalar() or 0
    total_batches = len(filtered_batches) if (district or batch_id or start_after or start_before) else (db.query(func.count(Batch.id)).scalar() or 0)

    by_district = defaultdict(int)
    rows_q = db.query(Batch.district, func.count(User.id)).join(
        User, User.batch_id == Batch.id
    ).filter(User.role == UserRole.INTERN)
    if filtered_batch_ids and (district or batch_id or start_after or start_before):
        rows_q = rows_q.filter(Batch.id.in_(filtered_batch_ids))
    rows = rows_q.group_by(Batch.district).all()
    for d, cnt in rows:
        by_district[d] = cnt

    by_batch = []
    iter_batches = filtered_batches if (district or batch_id or start_after or start_before) else db.query(Batch).all()
    for b in iter_batches:
        intern_count = db.query(func.count(User.id)).filter(
            User.batch_id == b.id, User.role == UserRole.INTERN
        ).scalar() or 0
        avg_score = db.query(func.avg(Evaluation.weekly_score)).join(
            User, User.id == Evaluation.intern_id
        ).filter(User.batch_id == b.id).scalar()
        by_batch.append({
            "batch_id": str(b.id),
            "name": b.name,
            "district": b.district,
            "tech_stack": b.tech_stack,
            "interns": intern_count,
            "avg_score": round(float(avg_score), 2) if avg_score else 0.0,
            "current_week": current_week_for_batch(b.start_date, b.duration_weeks),
            "start_date": str(b.start_date),
            "duration_weeks": b.duration_weeks,
        })

    # placement summary (respects filters)
    placement = {"READY": 0, "BORDERLINE": 0, "NOT_READY": 0}
    placement_iter = filtered_batches if (district or batch_id or start_after or start_before) else db.query(Batch).all()
    for b in placement_iter:
        for i in db.query(User).filter(User.batch_id == b.id, User.role == UserRole.INTERN).all():
            r = compute_placement(db, i.id, b)
            placement[r["status"].value] += 1

    return {
        "total_interns": total_interns,
        "total_tls": total_tls,
        "total_batches": total_batches,
        "by_district": dict(by_district),
        "by_batch": by_batch,
        "placement_summary": placement,
        "filters_applied": {
            "district": district, "batch_id": str(batch_id) if batch_id else None,
            "start_after": str(start_after) if start_after else None,
            "start_before": str(start_before) if start_before else None,
        }
    }


# --------- PROGRAM OVERVIEW (AP-wide) ---------
@router.get("/program-overview")
def program_overview(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """One-shot aggregation for the program executor.

    Returns:
      - headline: total interns, TLs, batches, districts, partners, openings
      - districts: per-district breakdown (batch count, intern count, TLs assigned)
      - partners: list of hiring partners with status + openings
      - tech_demand: total openings grouped by tech_stack across partners
    """
    # ---- Headline counters ----
    total_interns = db.query(func.count(User.id)).filter(User.role == UserRole.INTERN).scalar() or 0
    active_interns = db.query(func.count(User.id)).filter(
        User.role == UserRole.INTERN, User.status == UserStatus.ACTIVE
    ).scalar() or 0
    total_tls = db.query(func.count(User.id)).filter(User.role == UserRole.TECHNICAL_LEAD).scalar() or 0
    total_batches = db.query(func.count(Batch.id)).scalar() or 0
    total_districts = db.query(func.count(District.id)).scalar() or 0

    partners = db.query(HiringPartner).filter(HiringPartner.is_active.is_(True)).all()
    total_partners = len(partners)
    total_openings = sum(p.openings or 0 for p in partners)

    # ---- Placements ----
    all_placements = db.query(Placement).all()
    # Per-partner counts of how many slots are filled / pending
    placed_per_partner: dict = {}
    for pl in all_placements:
        slot = placed_per_partner.setdefault(pl.partner_id, {"OFFERED": 0, "JOINED": 0, "REJECTED": 0, "WITHDRAWN": 0})
        slot[pl.status] = slot.get(pl.status, 0) + 1
    # An offer counts toward "filled" until it's REJECTED or WITHDRAWN
    def _filled(pid):
        s = placed_per_partner.get(pid, {})
        return s.get("OFFERED", 0) + s.get("JOINED", 0)
    total_placed_unique_interns = len({pl.intern_id for pl in all_placements if pl.status in ("OFFERED", "JOINED")})
    total_joined = sum(1 for pl in all_placements if pl.status == "JOINED")

    # ---- District breakdown ----
    # Pull batches once and group in Python to avoid N+1 round-trips
    all_batches = db.query(Batch).all()
    all_tls = {u.id: u for u in db.query(User).filter(User.role == UserRole.TECHNICAL_LEAD).all()}

    intern_counts = dict(
        db.query(Batch.district, func.count(User.id))
          .join(User, User.batch_id == Batch.id)
          .filter(User.role == UserRole.INTERN)
          .group_by(Batch.district)
          .all()
    )

    by_district: dict[str, dict] = {}
    # seed from districts table so empty districts still show up
    for d in db.query(District).all():
        by_district[d.name] = {
            "district": d.name,
            "batch_count": 0,
            "active_batch_count": 0,
            "intern_count": int(intern_counts.get(d.name, 0)),
            "tls": [],          # filled below
            "tech_stacks": [],  # filled below
        }

    today = date.today()
    for b in all_batches:
        slot = by_district.setdefault(b.district, {
            "district": b.district,
            "batch_count": 0,
            "active_batch_count": 0,
            "intern_count": int(intern_counts.get(b.district, 0)),
            "tls": [],
            "tech_stacks": [],
        })
        slot["batch_count"] += 1

        # active = current week within duration
        cw = current_week_for_batch(b.start_date, b.duration_weeks)
        if 1 <= cw <= b.duration_weeks:
            slot["active_batch_count"] += 1

        if b.tech_stack and b.tech_stack not in slot["tech_stacks"]:
            slot["tech_stacks"].append(b.tech_stack)

        if b.tl_id and b.tl_id in all_tls:
            tl = all_tls[b.tl_id]
            existing = next((t for t in slot["tls"] if t["id"] == str(tl.id)), None)
            if existing:
                existing["batches"] += 1
                if b.name not in existing["batch_names"]:
                    existing["batch_names"].append(b.name)
            else:
                slot["tls"].append({
                    "id": str(tl.id),
                    "name": tl.name,
                    "email": tl.email,
                    "batches": 1,
                    "batch_names": [b.name],
                })

    districts_list = sorted(by_district.values(), key=lambda d: d["district"].lower())

    # ---- Tech demand from partners ----
    demand: dict[str, int] = {}
    for p in partners:
        if not p.tech_stacks:
            continue
        for s in p.tech_stacks.split(","):
            s = s.strip()
            if not s:
                continue
            demand[s] = demand.get(s, 0) + (p.openings or 0)
    tech_demand = sorted(
        [{"tech_stack": k, "openings": v} for k, v in demand.items()],
        key=lambda x: x["openings"], reverse=True,
    )

    # ---- Partner snapshot (with placement breakdown) ----
    partner_list = []
    for p in partners:
        s = placed_per_partner.get(p.id, {})
        filled = _filled(p.id)
        remaining = max(0, (p.openings or 0) - filled)
        partner_list.append({
            "id": str(p.id),
            "name": p.name,
            "industry": p.industry,
            "tech_stacks": p.tech_stacks,
            "openings": p.openings,
            "hiring_status": p.hiring_status,
            "contact_name": p.contact_name,
            "website": p.website,
            "placed": filled,
            "remaining": remaining,
            "joined": s.get("JOINED", 0),
            "offered": s.get("OFFERED", 0),
            "rejected": s.get("REJECTED", 0),
            "withdrawn": s.get("WITHDRAWN", 0),
        })

    return {
        "headline": {
            "total_districts": total_districts,
            "total_batches": total_batches,
            "total_tls": total_tls,
            "total_interns": total_interns,
            "active_interns": active_interns,
            "total_partners": total_partners,
            "total_openings": total_openings,
            "total_placed": total_placed_unique_interns,
            "total_joined": total_joined,
        },
        "districts": districts_list,
        "partners": partner_list,
        "tech_demand": tech_demand,
    }


# --------- TL ---------
@router.get("/tl")
def tl_dashboard(db: Session = Depends(get_db), tl: User = Depends(require_tl)):
    batches = db.query(Batch).filter(Batch.tl_id == tl.id).all()
    if not batches:
        return {
            "intern_count": 0, "active_count": 0, "inactive_count": 0, "current_week": 0,
            "top_performers": 0, "average_performers": 0, "low_performers": 0,
            "top_performers_list": [], "average_performers_list": [], "low_performers_list": [],
            "risk_flags": [], "batches": [],
        }

    batch_ids = [b.id for b in batches]
    interns = db.query(User).filter(User.batch_id.in_(batch_ids), User.role == UserRole.INTERN).all()
    intern_ids = [i.id for i in interns]

    active = sum(1 for i in interns if i.status == UserStatus.ACTIVE)
    inactive = len(interns) - active

    # use the most recent batch for "current week" indicator
    cw = max((current_week_for_batch(b.start_date, b.duration_weeks) for b in batches), default=0)

    # performance buckets — use latest evaluation per intern, WITH NAMES
    top_list, avg_list, low_list = [], [], []
    for i in interns:
        e = db.query(Evaluation).filter(Evaluation.intern_id == i.id).order_by(
            Evaluation.week_number.desc()
        ).first()
        if not e:
            continue
        entry = {"id": str(i.id), "name": i.name, "score": e.weekly_score}
        if e.weekly_score >= 4:
            top_list.append(entry)
        elif e.weekly_score >= 3:
            avg_list.append(entry)
        else:
            low_list.append(entry)

    # risk flags: low score, leaves > 2, or no submission in 3+ days
    risk_flags = []
    today = date.today()
    cutoff = today - timedelta(days=3)
    for i in interns:
        flags = []
        e = db.query(Evaluation).filter(Evaluation.intern_id == i.id).order_by(
            Evaluation.week_number.desc()
        ).first()
        if e and e.weekly_score < 3:
            flags.append("Low performer")

        # leaves count for the most recent batch
        b = next((bb for bb in batches if bb.id == i.batch_id), None)
        if b:
            leaves = 0
            d = b.start_date
            while d <= today:
                if d.weekday() < 6:
                    p = db.query(Attendance).filter(
                        Attendance.user_id == i.id, Attendance.day == d,
                        Attendance.status == AttendanceStatus.PRESENT,
                    ).first()
                    if not p:
                        leaves += 1
                d += timedelta(days=1)
            if leaves > 2:
                flags.append(f"{leaves} leaves")

        from app.models.models import Submission
        last_sub = db.query(Submission).filter(Submission.intern_id == i.id).order_by(
            Submission.submitted_for.desc()
        ).first()
        if not last_sub or last_sub.submitted_for < cutoff:
            flags.append("Missing updates")

        if flags:
            risk_flags.append({"intern_id": str(i.id), "name": i.name, "flags": flags})

    # batch summary for header strip
    batch_summary = [{
        "id": str(b.id), "name": b.name, "district": b.district,
        "tech_stack": b.tech_stack, "start_date": str(b.start_date),
        "current_week": current_week_for_batch(b.start_date, b.duration_weeks),
        "duration_weeks": b.duration_weeks,
    } for b in batches]

    return {
        "intern_count": len(interns),
        "active_count": active,
        "inactive_count": inactive,
        "current_week": cw,
        "top_performers": len(top_list),
        "average_performers": len(avg_list),
        "low_performers": len(low_list),
        "top_performers_list": top_list,
        "average_performers_list": avg_list,
        "low_performers_list": low_list,
        "risk_flags": risk_flags,
        "batches": batch_summary,
    }


# --------- INTERN ---------
@router.get("/intern", response_model=InternDashboard)
def intern_dashboard(db: Session = Depends(get_db), intern: User = Depends(require_intern)):
    if not intern.batch_id:
        raise HTTPException(400, "Not assigned to a batch")
    batch = db.query(Batch).filter(Batch.id == intern.batch_id).first()
    cw = current_week_for_batch(batch.start_date, batch.duration_weeks)

    plan = db.query(WeeklyPlan).filter(
        WeeklyPlan.tech_stack == intern.tech_stack, WeeklyPlan.week_number == cw
    ).first()

    # progress: # tasks with submission this week / total tasks
    progress = 0.0
    if plan and plan.tasks:
        from app.models.models import Submission
        completed = db.query(func.count(func.distinct(Submission.task_id))).filter(
            Submission.intern_id == intern.id,
            Submission.week_number == cw,
            Submission.task_id.isnot(None),
        ).scalar() or 0
        progress = round((completed / len(plan.tasks)) * 100, 1)

    # attendance rate this week
    week_start = batch.start_date + timedelta(days=(cw - 1) * 7)
    week_end = week_start + timedelta(days=5)
    present = db.query(func.count(Attendance.id)).filter(
        Attendance.user_id == intern.id,
        Attendance.day >= week_start, Attendance.day <= week_end,
        Attendance.status == AttendanceStatus.PRESENT,
    ).scalar() or 0
    attn_rate = round((present / 6) * 100, 1)

    # overall leaves
    today = date.today()
    leaves = 0
    d = batch.start_date
    while d <= today:
        if d.weekday() < 6:
            p = db.query(Attendance).filter(
                Attendance.user_id == intern.id, Attendance.day == d,
                Attendance.status == AttendanceStatus.PRESENT,
            ).first()
            if not p:
                leaves += 1
        d += timedelta(days=1)

    avg_score = db.query(func.avg(Evaluation.weekly_score)).filter(
        Evaluation.intern_id == intern.id
    ).scalar()
    avg_score = round(float(avg_score), 2) if avg_score else 0.0

    feedback = [
        {"week": e.week_number, "score": e.weekly_score, "feedback": e.feedback}
        for e in db.query(Evaluation).filter(Evaluation.intern_id == intern.id).order_by(
            Evaluation.week_number.desc()
        ).limit(3).all()
    ]

    return InternDashboard(
        current_week=cw,
        week_plan=WeeklyPlanOut.model_validate(plan) if plan else None,
        progress_pct=progress,
        attendance_rate=attn_rate,
        leaves=leaves,
        avg_score=avg_score,
        recent_feedback=feedback,
    )


# --------- PLACEMENT ---------
@router.get("/placement", response_model=list[PlacementOut])
def placement_report(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    out = []
    for b in db.query(Batch).all():
        for i in db.query(User).filter(User.batch_id == b.id, User.role == UserRole.INTERN).all():
            r = compute_placement(db, i.id, b)
            out.append(PlacementOut(
                intern_id=i.id,
                name=i.name,
                avg_weekly_score=r["avg_weekly_score"],
                consistency=r["consistency"],
                attendance=r["attendance"],
                task_completion=r["task_completion"],
                final_score=r["final_score"],
                status=r["status"],
            ))
    out.sort(key=lambda x: x.final_score, reverse=True)
    return out
