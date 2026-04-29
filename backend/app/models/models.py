import enum
import uuid
from datetime import datetime, date
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Date,
    ForeignKey, Enum as SAEnum, Text, UniqueConstraint, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.session import Base


# ---------- ENUMS ----------
class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    TECHNICAL_LEAD = "TECHNICAL_LEAD"
    INTERN = "INTERN"


class UserStatus(str, enum.Enum):
    INACTIVE = "INACTIVE"          # created but not yet activated
    PENDING_PASSWORD = "PENDING_PASSWORD"  # activated, awaiting password set
    ACTIVE = "ACTIVE"              # fully active
    DEACTIVATED = "DEACTIVATED"    # disabled by admin/TL


class AttendanceStatus(str, enum.Enum):
    PRESENT = "PRESENT"
    LEAVE = "LEAVE"


class PlacementStatus(str, enum.Enum):
    READY = "READY"
    BORDERLINE = "BORDERLINE"
    NOT_READY = "NOT_READY"


class TaskProgressStatus(str, enum.Enum):
    STARTED = "STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


# ---------- USERS ----------
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=True)  # null until set
    role = Column(SAEnum(UserRole), nullable=False)
    status = Column(SAEnum(UserStatus), nullable=False, default=UserStatus.INACTIVE)

    tech_stack = Column(String(80), nullable=True)  # only for interns
    batch_id = Column(UUID(as_uuid=True), ForeignKey("batches.id"), nullable=True)

    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login_at = Column(DateTime, nullable=True)

    batch = relationship("Batch", back_populates="members", foreign_keys=[batch_id])


# ---------- DISTRICTS ----------
class District(Base):
    __tablename__ = "districts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(120), nullable=False, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    batches = relationship("Batch", back_populates="district_obj")


# ---------- BATCHES ----------
class Batch(Base):
    __tablename__ = "batches"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(120), nullable=False)
    district_id = Column(UUID(as_uuid=True), ForeignKey("districts.id"), nullable=False, index=True)
    district = Column(String(120), nullable=False, index=True)  # Keep for backward compatibility (copy of district name)
    tech_stack = Column(String(80), nullable=False, index=True)
    start_date = Column(Date, nullable=False)
    duration_weeks = Column(Integer, default=8, nullable=False)

    tl_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    members = relationship("User", back_populates="batch", foreign_keys="User.batch_id")
    tl = relationship("User", foreign_keys=[tl_id], post_update=True)
    district_obj = relationship("District", back_populates="batches", foreign_keys=[district_id])


# ---------- LEARNING TRACKS ----------
class LearningTrack(Base):
    """A curriculum track keyed by tech_stack. Holds metadata (name, description,
    duration) and groups WeeklyPlan rows that share the same tech_stack.

    A track is the "course" view of a tech_stack: admins publish one named
    curriculum (e.g. "Python Backend - Cohort 8") with description, owner and
    active flag, without changing the existing WeeklyPlan data model.
    """
    __tablename__ = "learning_tracks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(160), nullable=False, unique=True, index=True)
    tech_stack = Column(String(80), nullable=False, index=True)
    description = Column(Text, nullable=True)
    total_weeks = Column(Integer, default=8, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- WEEKLY PLANS ----------
class WeeklyPlan(Base):
    __tablename__ = "weekly_plans"
    __table_args__ = (UniqueConstraint("week_number", "tech_stack", name="uq_week_stack"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    week_number = Column(Integer, nullable=False)  # 1..8
    tech_stack = Column(String(80), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    tasks = relationship("Task", back_populates="plan", cascade="all, delete-orphan")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("weekly_plans.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    day_index = Column(Integer, nullable=True)  # 1..6 within the week, optional

    plan = relationship("WeeklyPlan", back_populates="tasks")


# ---------- DAILY UPDATES ----------
class Submission(Base):
    __tablename__ = "submissions"
    __table_args__ = (
        Index("ix_submission_intern_date", "intern_id", "submitted_for"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    intern_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=True)
    week_number = Column(Integer, nullable=False)
    submitted_for = Column(Date, nullable=False)  # the day this update is for
    content = Column(Text, nullable=False)
    blockers = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ---------- ATTENDANCE ----------
class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (
        UniqueConstraint("user_id", "day", name="uq_attendance_user_day"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    day = Column(Date, nullable=False)
    status = Column(SAEnum(AttendanceStatus), nullable=False, default=AttendanceStatus.PRESENT)
    marked_at = Column(DateTime, default=datetime.utcnow)


# ---------- EVALUATIONS ----------
class Evaluation(Base):
    __tablename__ = "evaluations"
    __table_args__ = (
        UniqueConstraint("intern_id", "week_number", name="uq_eval_intern_week"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    intern_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    tl_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    week_number = Column(Integer, nullable=False)
    tl_score = Column(Float, nullable=False)  # 0..4
    daily_update_score = Column(Float, nullable=False, default=0.0)  # 0..0.5
    attendance_score = Column(Float, nullable=False, default=0.0)    # 0..0.5
    weekly_score = Column(Float, nullable=False, default=0.0)        # 0..5
    feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ---------- TOKENS (activation / reset) ----------
class AuthToken(Base):
    __tablename__ = "auth_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    token = Column(String(255), unique=True, nullable=False, index=True)
    purpose = Column(String(30), nullable=False)  # ACTIVATION | RESET
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# ---------- NOTIFICATIONS ----------
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    kind = Column(String(40), default="INFO")  # INFO | RISK | EVAL_REMINDER | PLAN_RELEASED
    read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# ---------- INTERN PROJECTS / WORK PROOFS ----------
class InternProject(Base):
    """Weekly work proof submitted by an intern.
    Stores either a URL (GitHub, Drive, etc.) or a description.
    Files uploaded are stored on disk and the path saved in `file_path`."""
    __tablename__ = "intern_projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    intern_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    week_number = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    project_url = Column(String(500), nullable=True)   # github / deployed link
    file_path = Column(String(500), nullable=True)     # local file path
    kind = Column(String(40), default="WEEKLY_WORK")   # WEEKLY_WORK | CAPSTONE
    created_at = Column(DateTime, default=datetime.utcnow)


# ---------- HIRING PARTNERS / COMPANIES ----------
class HiringPartner(Base):
    """Companies / startups the program has tied up with for placements.
    Tracks who's hiring, for which tech stacks, and how many openings — so
    the program executor can match cohorts to demand.
    """
    __tablename__ = "hiring_partners"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(160), nullable=False, unique=True, index=True)
    industry = Column(String(80), nullable=True)
    website = Column(String(255), nullable=True)
    contact_name = Column(String(160), nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(40), nullable=True)
    # Comma-separated tech stacks they hire for (e.g. "Python,React,Java")
    tech_stacks = Column(String(255), nullable=True)
    openings = Column(Integer, default=0, nullable=False)
    hiring_status = Column(String(40), default="ACTIVE")  # ACTIVE | PAUSED | CLOSED
    mou_signed_on = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- PLACEMENTS (intern ↔ hiring partner) ----------
class Placement(Base):
    """Records a placement / offer for an intern at a hiring partner.
    An intern can have multiple placement records over time (offer, joined,
    rejected, etc.). The status drives reporting on Program Overview."""
    __tablename__ = "placements"
    __table_args__ = (
        UniqueConstraint("intern_id", "partner_id", name="uq_intern_partner"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    intern_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    partner_id = Column(UUID(as_uuid=True), ForeignKey("hiring_partners.id"), nullable=False, index=True)
    role_title = Column(String(160), nullable=True)
    # OFFERED | JOINED | REJECTED | WITHDRAWN
    status = Column(String(40), default="OFFERED", nullable=False)
    offer_date = Column(Date, nullable=True)
    join_date = Column(Date, nullable=True)
    ctc = Column(String(40), nullable=True)  # free-form so it can hold "₹6 LPA" etc.
    notes = Column(Text, nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- ANNOUNCEMENTS / HACKATHONS ----------
class Announcement(Base):
    """Admin-published announcements: hackathons, capstone briefs, plan changes."""
    __tablename__ = "announcements"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    kind = Column(String(40), default="ANNOUNCEMENT")  # HACKATHON | CAPSTONE | PLAN_CHANGE | ANNOUNCEMENT
    target_district = Column(String(120), nullable=True)   # null = all
    target_tech_stack = Column(String(80), nullable=True)  # null = all
    starts_on = Column(Date, nullable=True)
    ends_on = Column(Date, nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# ---------- ASSESSMENT CRITERIA ----------
class AssessmentCriteria(Base):
    """Per-tech-stack evaluation rubric defined by TLs.
    Each criterion has a name and max_points; scores sum to a normalized tl_score (0-4)."""
    __tablename__ = "assessment_criteria"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tech_stack = Column(String(80), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    max_points = Column(Float, nullable=False, default=1.0)
    order_index = Column(Integer, nullable=False, default=0)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    scores = relationship("CriteriaScore", back_populates="criteria", cascade="all, delete-orphan")


class CriteriaScore(Base):
    """Individual criterion score captured as part of a weekly evaluation."""
    __tablename__ = "criteria_scores"
    __table_args__ = (
        UniqueConstraint("evaluation_id", "criteria_id", name="uq_eval_criteria"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    evaluation_id = Column(UUID(as_uuid=True), ForeignKey("evaluations.id", ondelete="CASCADE"), nullable=False, index=True)
    criteria_id = Column(UUID(as_uuid=True), ForeignKey("assessment_criteria.id", ondelete="CASCADE"), nullable=False)
    score = Column(Float, nullable=False)

    criteria = relationship("AssessmentCriteria", back_populates="scores")


# ---------- INTERN TASK PROGRESS ----------
class InternTaskStatus(Base):
    """Tracks an intern's progress on each task in their weekly plan."""
    __tablename__ = "intern_task_statuses"
    __table_args__ = (
        UniqueConstraint("intern_id", "task_id", name="uq_intern_task"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    intern_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    status = Column(SAEnum(TaskProgressStatus), nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- BATCH → PLAN MAPPING ----------
class BatchPlanMapping(Base):
    """Per-batch override of which weekly plan a batch follows for a given week.
    Takes precedence over DistrictPlanMapping (more specific wins).
    Without an entry, the batch falls back to the district override and then
    to plans matching its tech_stack."""
    __tablename__ = "batch_plan_mappings"
    __table_args__ = (
        UniqueConstraint("batch_id", "week_number", name="uq_batch_week"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    batch_id = Column(UUID(as_uuid=True), ForeignKey("batches.id"), nullable=False, index=True)
    week_number = Column(Integer, nullable=False)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("weekly_plans.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# ---------- DISTRICT → PLAN MAPPING ----------
class DistrictPlanMapping(Base):
    """Lets admin override which weekly plan a particular district follows.
    Without an entry, a district defaults to plans matching its batch tech_stack."""
    __tablename__ = "district_plan_mappings"
    __table_args__ = (
        UniqueConstraint("district_id", "week_number", name="uq_district_week"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    district_id = Column(UUID(as_uuid=True), ForeignKey("districts.id"), nullable=False, index=True)
    district = Column(String(120), nullable=False)  # Keep for backward compatibility
    week_number = Column(Integer, nullable=False)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("weekly_plans.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    district_obj = relationship("District")
