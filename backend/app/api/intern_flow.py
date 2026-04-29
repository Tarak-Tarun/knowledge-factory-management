from datetime import date, timedelta
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.models.models import (
    Submission, User, UserRole, Batch, Attendance, AttendanceStatus,
    Evaluation, Notification, InternTaskStatus, Task,
    AssessmentCriteria, CriteriaScore,
)
from app.schemas.schemas import (
    SubmissionIn, SubmissionOut, AttendanceOut, EvaluationIn, EvaluationOut,
    AttendanceMarkIn, TaskStatusIn, TaskStatusOut, CriteriaScoreOut,
)
from app.core.deps import (
    require_intern, require_tl, require_admin_or_tl, get_current_user,
)
from app.services.scoring import compute_weekly_score

router = APIRouter(prefix="/api", tags=["intern-flow"])


# --------- TASK PROGRESS STATUS ---------
@router.post("/task-status", response_model=TaskStatusOut, status_code=200)
def upsert_task_status(
    payload: TaskStatusIn,
    db: Session = Depends(get_db),
    intern: User = Depends(require_intern),
):
    """Create or update the intern's progress status on a specific task."""
    task = db.query(Task).filter(Task.id == payload.task_id).first()
    if not task:
        raise HTTPException(404, "Task not found")

    record = db.query(InternTaskStatus).filter(
        InternTaskStatus.intern_id == intern.id,
        InternTaskStatus.task_id == payload.task_id,
    ).first()

    if record:
        record.status = payload.status
    else:
        record = InternTaskStatus(
            intern_id=intern.id,
            task_id=payload.task_id,
            status=payload.status,
        )
        db.add(record)

    db.commit()
    db.refresh(record)
    return record


@router.get("/task-status", response_model=List[TaskStatusOut])
def list_task_statuses(
    db: Session = Depends(get_db),
    intern: User = Depends(require_intern),
):
    """Return all task progress statuses for the current intern."""
    return db.query(InternTaskStatus).filter(
        InternTaskStatus.intern_id == intern.id
    ).all()


# --------- SUBMISSIONS ---------
@router.post("/submissions", response_model=SubmissionOut, status_code=201)
def create_submission(payload: SubmissionIn, db: Session = Depends(get_db), intern: User = Depends(require_intern)):
    s = Submission(
        intern_id=intern.id,
        task_id=payload.task_id,
        week_number=payload.week_number,
        submitted_for=payload.submitted_for,
        content=payload.content,
        blockers=payload.blockers,
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@router.get("/submissions", response_model=List[SubmissionOut])
def list_submissions(
    intern_id: Optional[UUID] = None,
    task_id: Optional[UUID] = None,
    day: Optional[date] = None,
    week_number: Optional[int] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(Submission)

    if actor.role == UserRole.INTERN:
        q = q.filter(Submission.intern_id == actor.id)
    elif actor.role == UserRole.TECHNICAL_LEAD:
        my_intern_ids = [
            u.id for u in db.query(User).filter(
                User.role == UserRole.INTERN,
                User.batch_id.in_([b.id for b in db.query(Batch).filter(Batch.tl_id == actor.id).all()]),
            ).all()
        ]
        q = q.filter(Submission.intern_id.in_(my_intern_ids))

    if intern_id:
        q = q.filter(Submission.intern_id == intern_id)
    if task_id:
        q = q.filter(Submission.task_id == task_id)
    if day:
        q = q.filter(Submission.submitted_for == day)
    if week_number:
        q = q.filter(Submission.week_number == week_number)

    return q.order_by(Submission.submitted_for.desc()).all()


# --------- ATTENDANCE ---------
@router.get("/attendance", response_model=List[AttendanceOut])
def list_attendance(
    user_id: Optional[UUID] = None,
    start: Optional[date] = None,
    end: Optional[date] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(Attendance)
    if actor.role == UserRole.INTERN:
        q = q.filter(Attendance.user_id == actor.id)
    if user_id:
        q = q.filter(Attendance.user_id == user_id)
    if start:
        q = q.filter(Attendance.day >= start)
    if end:
        q = q.filter(Attendance.day <= end)
    return q.order_by(Attendance.day.desc()).all()


# --- Admin / TL: mark or override attendance for any user ---
@router.post("/attendance/mark", response_model=AttendanceOut)
def admin_mark_attendance(
    payload: AttendanceMarkIn,
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin_or_tl),
):
    """Create or update an attendance entry for a single (user, day) pair.
    Admins can mark for anyone; TLs only for interns in their own batches."""
    target = db.query(User).filter(User.id == payload.user_id).first()
    if not target:
        raise HTTPException(404, "User not found")

    if actor.role == UserRole.TECHNICAL_LEAD:
        if target.role != UserRole.INTERN:
            raise HTTPException(403, "TLs can only mark interns")
        batch = db.query(Batch).filter(Batch.id == target.batch_id).first()
        if not batch or batch.tl_id != actor.id:
            raise HTTPException(403, "Not your intern")

    rec = db.query(Attendance).filter(
        Attendance.user_id == payload.user_id,
        Attendance.day == payload.day,
    ).first()

    if rec:
        rec.status = payload.status
    else:
        rec = Attendance(user_id=payload.user_id, day=payload.day, status=payload.status)
        db.add(rec)

    db.commit()
    db.refresh(rec)
    return rec


@router.delete("/attendance/{attendance_id}")
def admin_delete_attendance(
    attendance_id: UUID,
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin_or_tl),
):
    """Remove a single attendance row (effectively marks the day as Leave,
    since absence of PRESENT == Leave in the rest of the system)."""
    rec = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not rec:
        raise HTTPException(404, "Attendance entry not found")

    if actor.role == UserRole.TECHNICAL_LEAD:
        target = db.query(User).filter(User.id == rec.user_id).first()
        if not target or target.role != UserRole.INTERN:
            raise HTTPException(403, "TLs can only modify intern attendance")
        batch = db.query(Batch).filter(Batch.id == target.batch_id).first()
        if not batch or batch.tl_id != actor.id:
            raise HTTPException(403, "Not your intern")

    db.delete(rec)
    db.commit()
    return {"ok": True, "deleted_id": str(attendance_id)}


@router.get("/attendance/leaves-summary")
def leaves_summary(
    intern_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin_or_tl),
):
    """Count weekdays (Mon-Sat) since batch start with no PRESENT record."""
    user = db.query(User).filter(User.id == intern_id).first()
    if not user or not user.batch_id:
        raise HTTPException(404, "Intern not found")
    batch = db.query(Batch).filter(Batch.id == user.batch_id).first()
    today = date.today()
    leaves = 0
    d = batch.start_date
    while d <= today:
        if d.weekday() < 6:  # Mon..Sat
            present = db.query(Attendance).filter(
                Attendance.user_id == intern_id,
                Attendance.day == d,
                Attendance.status == AttendanceStatus.PRESENT,
            ).first()
            if not present:
                leaves += 1
        d += timedelta(days=1)
    return {"intern_id": str(intern_id), "leaves": leaves, "flagged": leaves > 2}


# --------- EVALUATIONS ---------
def _enrich_evaluation(e: Evaluation, db: Session) -> EvaluationOut:
    """Build EvaluationOut with embedded CriteriaScoreOut list."""
    raw_scores = db.query(CriteriaScore).filter(CriteriaScore.evaluation_id == e.id).all()
    cs_out = []
    for cs in raw_scores:
        crit = db.query(AssessmentCriteria).filter(AssessmentCriteria.id == cs.criteria_id).first()
        cs_out.append(CriteriaScoreOut(
            id=cs.id,
            criteria_id=cs.criteria_id,
            score=cs.score,
            criteria_name=crit.name if crit else None,
            max_points=crit.max_points if crit else None,
        ))
    out = EvaluationOut.model_validate(e)
    out.criteria_scores = cs_out
    return out


@router.post("/evaluations", response_model=EvaluationOut, status_code=201)
def create_or_update_evaluation(payload: EvaluationIn, db: Session = Depends(get_db), tl: User = Depends(require_tl)):
    intern = db.query(User).filter(User.id == payload.intern_id, User.role == UserRole.INTERN).first()
    if not intern:
        raise HTTPException(404, "Intern not found")
    batch = db.query(Batch).filter(Batch.id == intern.batch_id).first()
    if not batch or batch.tl_id != tl.id:
        raise HTTPException(403, "Not your intern")

    # Compute tl_score from criteria_scores if provided, otherwise use raw tl_score
    if payload.criteria_scores:
        criteria_ids = [cs.criteria_id for cs in payload.criteria_scores]
        criteria_map = {
            c.id: c for c in db.query(AssessmentCriteria).filter(
                AssessmentCriteria.id.in_(criteria_ids)
            ).all()
        }
        total_max = sum(criteria_map[cs.criteria_id].max_points for cs in payload.criteria_scores if cs.criteria_id in criteria_map)
        if total_max == 0:
            raise HTTPException(400, "Criteria max_points sum to zero")
        raw_sum = sum(cs.score for cs in payload.criteria_scores)
        tl_score = round(min((raw_sum / total_max) * 4.0, 4.0), 2)
    elif payload.tl_score is not None:
        tl_score = payload.tl_score
    else:
        raise HTTPException(400, "Provide either tl_score or criteria_scores")

    daily, attn, total = compute_weekly_score(
        db, intern.id, payload.week_number, tl_score, batch.start_date
    )

    e = db.query(Evaluation).filter(
        Evaluation.intern_id == intern.id, Evaluation.week_number == payload.week_number
    ).first()
    if e:
        e.tl_score = tl_score
        e.daily_update_score = daily
        e.attendance_score = attn
        e.weekly_score = total
        e.feedback = payload.feedback
    else:
        e = Evaluation(
            intern_id=intern.id, tl_id=tl.id, week_number=payload.week_number,
            tl_score=tl_score, daily_update_score=daily,
            attendance_score=attn, weekly_score=total, feedback=payload.feedback,
        )
        db.add(e)

    db.flush()

    # Persist per-criteria scores (replace existing ones)
    if payload.criteria_scores:
        db.query(CriteriaScore).filter(CriteriaScore.evaluation_id == e.id).delete()
        for cs in payload.criteria_scores:
            if cs.criteria_id in criteria_map:
                cap = criteria_map[cs.criteria_id].max_points
                db.add(CriteriaScore(
                    evaluation_id=e.id,
                    criteria_id=cs.criteria_id,
                    score=min(cs.score, cap),
                ))

    # Notification + risk flag
    db.add(Notification(
        user_id=intern.id,
        title=f"Week {payload.week_number} evaluation submitted",
        message=f"Your weekly score: {total}/5",
        kind="INFO",
    ))
    if total < 3:
        db.add(Notification(
            user_id=tl.id,
            title="Risk: low performer",
            message=f"{intern.name} scored {total}/5 in week {payload.week_number}",
            kind="RISK",
        ))

    db.commit()
    db.refresh(e)
    return _enrich_evaluation(e, db)


@router.get("/evaluations", response_model=List[EvaluationOut])
def list_evaluations(
    intern_id: Optional[UUID] = None,
    week_number: Optional[int] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(Evaluation)
    if actor.role == UserRole.INTERN:
        q = q.filter(Evaluation.intern_id == actor.id)
    elif actor.role == UserRole.TECHNICAL_LEAD:
        my_intern_ids = [
            u.id for u in db.query(User).filter(
                User.role == UserRole.INTERN,
                User.batch_id.in_([b.id for b in db.query(Batch).filter(Batch.tl_id == actor.id).all()]),
            ).all()
        ]
        q = q.filter(Evaluation.intern_id.in_(my_intern_ids))
    if intern_id:
        q = q.filter(Evaluation.intern_id == intern_id)
    if week_number:
        q = q.filter(Evaluation.week_number == week_number)
    return [_enrich_evaluation(e, db) for e in q.order_by(Evaluation.week_number.desc()).all()]


# --------- BATCH RANKING ---------
@router.get("/evaluations/ranking/{batch_id}/{week_number}")
def batch_ranking(batch_id: UUID, week_number: int, db: Session = Depends(get_db), _: User = Depends(require_admin_or_tl)):
    interns = db.query(User).filter(User.batch_id == batch_id, User.role == UserRole.INTERN).all()
    rows = []
    for i in interns:
        e = db.query(Evaluation).filter(
            Evaluation.intern_id == i.id, Evaluation.week_number == week_number
        ).first()
        rows.append({
            "intern_id": str(i.id),
            "name": i.name,
            "score": e.weekly_score if e else 0,
        })
    rows.sort(key=lambda r: r["score"], reverse=True)
    for idx, r in enumerate(rows, start=1):
        r["rank"] = idx
    return rows
