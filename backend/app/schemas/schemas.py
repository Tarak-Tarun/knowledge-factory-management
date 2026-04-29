from datetime import datetime, date
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict, field_validator
from app.models.models import UserRole, UserStatus, AttendanceStatus, PlacementStatus, TaskProgressStatus


# Email validator that accepts .local domains (unlike EmailStr which rejects them)
def validate_email(v: str) -> str:
    """Validate email format, accepting .local domains"""
    if not v or '@' not in v:
        raise ValueError('Invalid email format')
    local, domain = v.rsplit('@', 1)
    if not local or not domain:
        raise ValueError('Invalid email format')
    return v.lower()


# ----- AUTH -----
class LoginIn(BaseModel):
    email: str = Field(min_length=5)
    password: str

    @field_validator('email')
    @classmethod
    def validate_email_field(cls, v: str) -> str:
        return validate_email(v)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class SetPasswordIn(BaseModel):
    token: str
    password: str = Field(min_length=8)


class ForgotPasswordIn(BaseModel):
    email: str = Field(min_length=5)

    @field_validator('email')
    @classmethod
    def validate_email_field(cls, v: str) -> str:
        return validate_email(v)


# ----- USER -----
class UserOut(BaseModel):
    id: UUID
    name: str
    email: str
    role: UserRole
    status: UserStatus
    tech_stack: Optional[str] = None
    batch_id: Optional[UUID] = None
    last_login_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CreateTLIn(BaseModel):
    name: str
    email: str = Field(min_length=5)

    @field_validator('email')
    @classmethod
    def validate_email_field(cls, v: str) -> str:
        return validate_email(v)


class CreateInternIn(BaseModel):
    name: str
    email: str = Field(min_length=5)
    tech_stack: str
    batch_id: UUID

    @field_validator('email')
    @classmethod
    def validate_email_field(cls, v: str) -> str:
        return validate_email(v)


class BulkInternRow(BaseModel):
    name: str
    email: str = Field(min_length=5)
    tech_stack: str
    batch_id: UUID

    @field_validator('email')
    @classmethod
    def validate_email_field(cls, v: str) -> str:
        return validate_email(v)


class ActivateUsersIn(BaseModel):
    user_ids: List[UUID]


# ----- DISTRICT -----
class DistrictCreateIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class DistrictOut(BaseModel):
    id: UUID
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ----- BATCH -----
class BatchCreateIn(BaseModel):
    name: str
    district: str
    tech_stack: str
    start_date: date
    duration_weeks: int = 8
    tl_id: Optional[UUID] = None


class BatchOut(BaseModel):
    id: UUID
    name: str
    district: str
    tech_stack: str
    start_date: date
    duration_weeks: int
    tl_id: Optional[UUID]
    current_week: int

    model_config = ConfigDict(from_attributes=True)


# ----- LEARNING TRACK -----
class LearningTrackIn(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    tech_stack: str = Field(min_length=1, max_length=80)
    description: Optional[str] = None
    total_weeks: int = Field(default=8, ge=1, le=52)
    is_active: bool = True


class LearningTrackUpdateIn(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=160)
    tech_stack: Optional[str] = Field(default=None, min_length=1, max_length=80)
    description: Optional[str] = None
    total_weeks: Optional[int] = Field(default=None, ge=1, le=52)
    is_active: Optional[bool] = None


class LearningTrackOut(BaseModel):
    id: UUID
    name: str
    tech_stack: str
    description: Optional[str]
    total_weeks: int
    is_active: bool
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: Optional[datetime]
    week_count: int = 0  # populated by router from WeeklyPlan count

    model_config = ConfigDict(from_attributes=True)


class LearningTrackDetailOut(LearningTrackOut):
    """Track plus the weekly plans that share its tech_stack."""
    weeks: List["WeeklyPlanOut"] = []


# ----- WEEKLY PLAN -----
class TaskIn(BaseModel):
    title: str
    description: Optional[str] = None
    day_index: Optional[int] = None


class TaskOut(TaskIn):
    id: UUID
    model_config = ConfigDict(from_attributes=True)


class WeeklyPlanIn(BaseModel):
    week_number: int = Field(ge=1, le=8)
    tech_stack: str
    title: str
    description: Optional[str] = None
    tasks: List[TaskIn] = []


class WeeklyPlanOut(BaseModel):
    id: UUID
    week_number: int
    tech_stack: str
    title: str
    description: Optional[str]
    tasks: List[TaskOut] = []
    model_config = ConfigDict(from_attributes=True)


# ----- SUBMISSIONS -----
class SubmissionIn(BaseModel):
    task_id: Optional[UUID] = None
    week_number: int
    submitted_for: date
    content: str
    blockers: Optional[str] = None


class SubmissionOut(BaseModel):
    id: UUID
    intern_id: UUID
    task_id: Optional[UUID]
    week_number: int
    submitted_for: date
    content: str
    blockers: Optional[str]
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ----- ATTENDANCE -----
class AttendanceOut(BaseModel):
    id: UUID
    user_id: UUID
    day: date
    status: AttendanceStatus
    model_config = ConfigDict(from_attributes=True)


# ----- CRITERIA SCORE (needed by EvaluationIn/Out below) -----
class CriteriaScoreIn(BaseModel):
    criteria_id: UUID
    score: float = Field(ge=0)


class CriteriaScoreOut(BaseModel):
    id: UUID
    criteria_id: UUID
    score: float
    criteria_name: Optional[str] = None
    max_points: Optional[float] = None
    model_config = ConfigDict(from_attributes=True)


# ----- EVALUATION -----
class EvaluationIn(BaseModel):
    intern_id: UUID
    week_number: int = Field(ge=1, le=8)
    # tl_score is computed from criteria_scores when provided; required otherwise
    tl_score: Optional[float] = Field(default=None, ge=0, le=4)
    criteria_scores: Optional[List[CriteriaScoreIn]] = None
    feedback: Optional[str] = None


class EvaluationOut(BaseModel):
    id: UUID
    intern_id: UUID
    week_number: int
    tl_score: float
    daily_update_score: float
    attendance_score: float
    weekly_score: float
    feedback: Optional[str]
    criteria_scores: List[CriteriaScoreOut] = []
    model_config = ConfigDict(from_attributes=True)


# ----- DASHBOARD -----
class AdminDashboard(BaseModel):
    total_interns: int
    total_tls: int
    total_batches: int
    by_district: dict
    by_batch: list
    placement_summary: dict


class TLDashboard(BaseModel):
    intern_count: int
    active_count: int
    inactive_count: int
    current_week: int
    top_performers: int
    average_performers: int
    low_performers: int
    risk_flags: list


class InternDashboard(BaseModel):
    current_week: int
    week_plan: Optional[WeeklyPlanOut]
    progress_pct: float
    attendance_rate: float
    leaves: int
    avg_score: float
    recent_feedback: list


class PlacementOut(BaseModel):
    intern_id: UUID
    name: str
    avg_weekly_score: float
    consistency: float
    attendance: float
    task_completion: float
    final_score: float
    status: PlacementStatus


# ----- USER UPDATES -----
class UserUpdateIn(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = Field(default=None, min_length=5)
    tech_stack: Optional[str] = None
    batch_id: Optional[UUID] = None

    @field_validator('email')
    @classmethod
    def validate_email_field(cls, v: str) -> Optional[str]:
        if v is None:
            return v
        return validate_email(v)


# ----- ASSESSMENT CRITERIA -----
class AssessmentCriteriaIn(BaseModel):
    tech_stack: str
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    max_points: float = Field(default=1.0, gt=0)
    order_index: int = Field(default=0, ge=0)


class AssessmentCriteriaUpdateIn(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    max_points: Optional[float] = Field(default=None, gt=0)
    order_index: Optional[int] = Field(default=None, ge=0)


class AssessmentCriteriaOut(BaseModel):
    id: UUID
    tech_stack: str
    name: str
    description: Optional[str]
    max_points: float
    order_index: int
    created_by: UUID
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ----- TASK PROGRESS STATUS -----
class TaskStatusIn(BaseModel):
    task_id: UUID
    status: TaskProgressStatus


class TaskStatusOut(BaseModel):
    id: UUID
    intern_id: UUID
    task_id: UUID
    status: TaskProgressStatus
    updated_at: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)


# ----- WEEKLY PLAN UPDATE -----
class WeeklyPlanUpdateIn(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    tasks: Optional[List[TaskIn]] = None  # if provided, replaces all tasks


# ----- INTERN PROJECTS / WORK -----
class InternProjectIn(BaseModel):
    week_number: int = Field(ge=1, le=8)
    title: str
    description: Optional[str] = None
    project_url: Optional[str] = None
    kind: str = "WEEKLY_WORK"


class InternProjectOut(BaseModel):
    id: UUID
    intern_id: UUID
    week_number: int
    title: str
    description: Optional[str]
    project_url: Optional[str]
    file_path: Optional[str]
    kind: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ----- HIRING PARTNERS -----
class HiringPartnerIn(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    industry: Optional[str] = None
    website: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    tech_stacks: Optional[str] = None  # CSV: "Python,React,Java"
    openings: int = Field(default=0, ge=0)
    hiring_status: str = "ACTIVE"
    mou_signed_on: Optional[date] = None
    notes: Optional[str] = None
    is_active: bool = True


class HiringPartnerUpdateIn(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=160)
    industry: Optional[str] = None
    website: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    tech_stacks: Optional[str] = None
    openings: Optional[int] = Field(default=None, ge=0)
    hiring_status: Optional[str] = None
    mou_signed_on: Optional[date] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class HiringPartnerOut(BaseModel):
    id: UUID
    name: str
    industry: Optional[str]
    website: Optional[str]
    contact_name: Optional[str]
    contact_email: Optional[str]
    contact_phone: Optional[str]
    tech_stacks: Optional[str]
    openings: int
    hiring_status: str
    mou_signed_on: Optional[date]
    notes: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)


# ----- PLACEMENTS -----
class PlacementIn(BaseModel):
    intern_id: UUID
    partner_id: UUID
    role_title: Optional[str] = None
    status: str = "OFFERED"   # OFFERED | JOINED | REJECTED | WITHDRAWN
    offer_date: Optional[date] = None
    join_date: Optional[date] = None
    ctc: Optional[str] = None
    notes: Optional[str] = None


class PlacementUpdateIn(BaseModel):
    role_title: Optional[str] = None
    status: Optional[str] = None
    offer_date: Optional[date] = None
    join_date: Optional[date] = None
    ctc: Optional[str] = None
    notes: Optional[str] = None


class PlacementRecordOut(BaseModel):
    id: UUID
    intern_id: UUID
    partner_id: UUID
    role_title: Optional[str]
    status: str
    offer_date: Optional[date]
    join_date: Optional[date]
    ctc: Optional[str]
    notes: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    # denormalised for the UI
    intern_name: Optional[str] = None
    intern_email: Optional[str] = None
    partner_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)


# ----- ATTENDANCE MUTATIONS (admin/TL override) -----
class AttendanceMarkIn(BaseModel):
    user_id: UUID
    day: date
    status: AttendanceStatus  # PRESENT | LEAVE


# ----- ANNOUNCEMENTS -----
class AnnouncementIn(BaseModel):
    title: str
    body: str
    kind: str = "ANNOUNCEMENT"
    target_district: Optional[str] = None
    target_tech_stack: Optional[str] = None
    starts_on: Optional[date] = None
    ends_on: Optional[date] = None


class AnnouncementOut(BaseModel):
    id: UUID
    title: str
    body: str
    kind: str
    target_district: Optional[str]
    target_tech_stack: Optional[str]
    starts_on: Optional[date]
    ends_on: Optional[date]
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ----- BATCH-PLAN MAPPING -----
class BatchPlanMappingIn(BaseModel):
    batch_id: UUID
    week_number: int = Field(ge=1, le=8)
    plan_id: UUID


class BatchPlanMappingOut(BaseModel):
    id: UUID
    batch_id: UUID
    week_number: int
    plan_id: UUID
    model_config = ConfigDict(from_attributes=True)


# ----- DISTRICT-PLAN MAPPING -----
class DistrictPlanMappingIn(BaseModel):
    district: str
    week_number: int = Field(ge=1, le=8)
    plan_id: UUID


class DistrictPlanMappingOut(BaseModel):
    id: UUID
    district: str
    week_number: int
    plan_id: UUID
    model_config = ConfigDict(from_attributes=True)


# ----- INTERN PROFILE -----
class InternProfileOut(BaseModel):
    id: UUID
    name: str
    email: str
    tech_stack: Optional[str]
    batch_name: Optional[str]
    batch_district: Optional[str]
    batch_start_date: Optional[date]
    current_week: int
    tl_name: Optional[str]
    tl_email: Optional[str]

    model_config = ConfigDict(from_attributes=True)


# resolve forward refs
TokenOut.model_rebuild()
LearningTrackDetailOut.model_rebuild()
