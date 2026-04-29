from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from uuid import UUID
from app.models.models import (
    Submission, Attendance, AttendanceStatus, Evaluation,
    Batch, User, UserRole, PlacementStatus,
)


def current_week_for_batch(start_date: date, duration_weeks: int = 8, today: date | None = None) -> int:
    today = today or date.today()
    delta_days = (today - start_date).days
    if delta_days < 0:
        return 0
    week = delta_days // 7 + 1
    return max(1, min(week, duration_weeks))


def attendance_rate(db: Session, intern_id: UUID, week_number: int, batch_start: date) -> float:
    """Working-day attendance rate within the given week (Mon-Sat = 6 days)."""
    week_start = batch_start + timedelta(days=(week_number - 1) * 7)
    week_end = week_start + timedelta(days=6)
    total = 6  # Mon-Sat working days
    present = (
        db.query(func.count(Attendance.id))
        .filter(
            Attendance.user_id == intern_id,
            Attendance.day >= week_start,
            Attendance.day <= week_end,
            Attendance.status == AttendanceStatus.PRESENT,
        )
        .scalar() or 0
    )
    return min(present / total, 1.0)


def daily_update_rate(db: Session, intern_id: UUID, week_number: int) -> float:
    """How many of the working days in the week had a submission. Capped at 6."""
    days_with_submission = (
        db.query(func.count(func.distinct(Submission.submitted_for)))
        .filter(
            Submission.intern_id == intern_id,
            Submission.week_number == week_number,
        )
        .scalar() or 0
    )
    return min(days_with_submission / 6.0, 1.0)


def compute_weekly_score(
    db: Session,
    intern_id: UUID,
    week_number: int,
    tl_score: float,
    batch_start: date,
) -> tuple[float, float, float]:
    """
    Returns (daily_update_component, attendance_component, weekly_score_total).
    Scale:
      - daily updates → 0.5
      - attendance    → 0.5
      - tl evaluation → 4.0
      - total         → 5.0
    """
    daily = daily_update_rate(db, intern_id, week_number) * 0.5
    attn = attendance_rate(db, intern_id, week_number, batch_start) * 0.5
    total = round(daily + attn + tl_score, 2)
    return round(daily, 2), round(attn, 2), total


def compute_placement(db: Session, intern_id: UUID, batch: Batch) -> dict:
    """
    Final placement score:
      avg_weekly_score → 50%   (normalized to 100)
      consistency      → 20%   (1 - stddev/maxstd)
      attendance       → 15%
      task_completion  → 15%
    """
    evals = (
        db.query(Evaluation)
        .filter(Evaluation.intern_id == intern_id)
        .order_by(Evaluation.week_number)
        .all()
    )
    if not evals:
        return {
            "avg_weekly_score": 0,
            "consistency": 0,
            "attendance": 0,
            "task_completion": 0,
            "final_score": 0,
            "status": PlacementStatus.NOT_READY,
        }

    scores = [e.weekly_score for e in evals]
    avg = sum(scores) / len(scores)
    avg_pct = (avg / 5.0) * 100

    # consistency: lower stddev = higher consistency
    if len(scores) > 1:
        mean = avg
        var = sum((s - mean) ** 2 for s in scores) / len(scores)
        stddev = var ** 0.5
        # normalize: stddev of 0 → 100, stddev >= 2.5 → 0
        consistency_pct = max(0, 100 - (stddev / 2.5) * 100)
    else:
        consistency_pct = 100 if scores else 0

    # attendance across program
    total_days = batch.duration_weeks * 6
    present_days = (
        db.query(func.count(Attendance.id))
        .filter(
            Attendance.user_id == intern_id,
            Attendance.status == AttendanceStatus.PRESENT,
        )
        .scalar() or 0
    )
    attendance_pct = min(present_days / total_days, 1.0) * 100

    # task completion proxy: avg daily-update component / 0.5
    task_pct = (
        sum(e.daily_update_score for e in evals) / (len(evals) * 0.5)
    ) * 100

    final = (avg_pct * 0.5) + (consistency_pct * 0.2) + (attendance_pct * 0.15) + (task_pct * 0.15)
    final = round(final, 2)

    if final >= 75:
        status = PlacementStatus.READY
    elif final >= 60:
        status = PlacementStatus.BORDERLINE
    else:
        status = PlacementStatus.NOT_READY

    return {
        "avg_weekly_score": round(avg, 2),
        "consistency": round(consistency_pct, 2),
        "attendance": round(attendance_pct, 2),
        "task_completion": round(task_pct, 2),
        "final_score": final,
        "status": status,
    }
