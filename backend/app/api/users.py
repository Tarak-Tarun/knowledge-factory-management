import csv
import io
from datetime import datetime, timedelta
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import (
    User, UserRole, UserStatus, AuthToken, Batch,
    Attendance, Submission, Evaluation, Notification,
    InternProject, WeeklyPlan, Announcement,
)
from app.schemas.schemas import (
    UserOut, CreateTLIn, CreateInternIn, ActivateUsersIn,
)
from app.core.security import generate_url_token, hash_password
from app.core.deps import require_admin, require_tl, require_admin_or_tl, get_current_user
from app.core.config import settings
from app.services.notifier import send_activation_email

router = APIRouter(prefix="/api/users", tags=["users"])


def _create_activation_token(db: Session, user: User) -> str:
    token = generate_url_token()
    db.add(AuthToken(
        user_id=user.id,
        token=token,
        purpose="ACTIVATION",
        expires_at=datetime.utcnow() + timedelta(hours=settings.ACTIVATION_TOKEN_EXPIRE_HOURS),
    ))
    return token


def _purge_user_dependencies(db: Session, user: User, reassign_to: User) -> None:
    """
    Remove or reassign every row in the database that references this user via
    a foreign key, so the user row itself can be deleted without violating any
    FK constraints.

    - AuthToken / Attendance / Submission / Evaluation / Notification /
      InternProject rows belonging to the user are hard-deleted (they have no
      independent meaning once the user is gone).
    - Evaluation rows where the user was the *evaluator* (tl_id) are also
      deleted — they are no longer trustworthy without the evaluator on file.
    - WeeklyPlan.created_by and Announcement.created_by are NOT NULL FKs and
      must be reassigned to the acting admin so historical content survives.
    - Batch.tl_id is nullable, so it's set to NULL (the batch is left without
      a TL until reassigned).
    - User.created_by (self-FK) is nullable, so it's set to NULL on any
      account this user created.
    """
    uid = user.id

    # Hard-delete rows owned by the user
    db.query(AuthToken).filter(AuthToken.user_id == uid).delete(synchronize_session=False)
    db.query(Attendance).filter(Attendance.user_id == uid).delete(synchronize_session=False)
    db.query(Submission).filter(Submission.intern_id == uid).delete(synchronize_session=False)
    db.query(Notification).filter(Notification.user_id == uid).delete(synchronize_session=False)
    db.query(InternProject).filter(InternProject.intern_id == uid).delete(synchronize_session=False)

    # Evaluations: drop both sides (as intern, and as evaluator)
    db.query(Evaluation).filter(
        (Evaluation.intern_id == uid) | (Evaluation.tl_id == uid)
    ).delete(synchronize_session=False)

    # Reassign authorship of content that should outlive the user
    db.query(WeeklyPlan).filter(WeeklyPlan.created_by == uid).update(
        {WeeklyPlan.created_by: reassign_to.id}, synchronize_session=False
    )
    db.query(Announcement).filter(Announcement.created_by == uid).update(
        {Announcement.created_by: reassign_to.id}, synchronize_session=False
    )

    # Null-out nullable FKs
    db.query(Batch).filter(Batch.tl_id == uid).update(
        {Batch.tl_id: None}, synchronize_session=False
    )
    db.query(User).filter(User.created_by == uid).update(
        {User.created_by: None}, synchronize_session=False
    )

    db.flush()


# --------- ADMIN: create TL ---------
@router.post("/tl", response_model=UserOut, status_code=201)
def create_tl(payload: CreateTLIn, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    email = payload.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already exists")

    # If a default password is configured, create the TL as ACTIVE so they
    # can login immediately. Otherwise, fall back to the activation-email flow.
    if settings.DEFAULT_USER_PASSWORD:
        user = User(
            name=payload.name,
            email=email,
            role=UserRole.TECHNICAL_LEAD,
            status=UserStatus.ACTIVE,
            password_hash=hash_password(settings.DEFAULT_USER_PASSWORD),
            created_by=admin.id,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    user = User(
        name=payload.name,
        email=email,
        role=UserRole.TECHNICAL_LEAD,
        status=UserStatus.PENDING_PASSWORD,  # TL must set password
        created_by=admin.id,
    )
    db.add(user)
    db.flush()
    token = _create_activation_token(db, user)
    db.commit()
    db.refresh(user)
    send_activation_email(to_email=user.email, name=user.name, token=token)
    return user


# --------- TL: create single intern ---------
@router.post("/intern", response_model=UserOut, status_code=201)
def create_intern(payload: CreateInternIn, db: Session = Depends(get_db), tl: User = Depends(require_tl)):
    email = payload.email.lower()
    batch = db.query(Batch).filter(Batch.id == payload.batch_id).first()
    if not batch:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Batch not found")
    if batch.tl_id != tl.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You don't manage this batch")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already exists")

    # Default-password mode: create as ACTIVE so the intern can login right away.
    if settings.DEFAULT_USER_PASSWORD:
        user = User(
            name=payload.name,
            email=email,
            role=UserRole.INTERN,
            status=UserStatus.ACTIVE,
            password_hash=hash_password(settings.DEFAULT_USER_PASSWORD),
            tech_stack=payload.tech_stack,
            batch_id=payload.batch_id,
            created_by=tl.id,
        )
    else:
        user = User(
            name=payload.name,
            email=email,
            role=UserRole.INTERN,
            status=UserStatus.INACTIVE,  # TL must activate first
            tech_stack=payload.tech_stack,
            batch_id=payload.batch_id,
            created_by=tl.id,
        )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# --------- TL: bulk upload via CSV ---------
@router.post("/interns/csv")
async def upload_interns_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    tl: User = Depends(require_tl),
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Please upload a .csv file")

    content = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))

    required = {"name", "email", "tech_stack", "batch_id"}
    if not reader.fieldnames or not required.issubset({h.strip() for h in reader.fieldnames}):
        raise HTTPException(400, f"CSV must contain headers: {sorted(required)}")

    created, skipped, errors = 0, 0, []
    # Pre-fetch batches the TL owns. Index by BOTH uuid-string and batch name
    # (case-insensitive) so the CSV can use whichever the user has on hand.
    tl_batches = db.query(Batch).filter(Batch.tl_id == tl.id).all()
    own_batches: dict[str, Batch] = {}
    for b in tl_batches:
        own_batches[str(b.id)] = b
        own_batches[b.name.strip().lower()] = b

    # Also fetch every other batch so we can give a clearer error when the
    # batch exists but belongs to another TL.
    all_batches = db.query(Batch).all()
    name_to_owner = {b.name.strip().lower(): b for b in all_batches}
    id_to_owner = {str(b.id): b for b in all_batches}

    for i, row in enumerate(reader, start=2):  # row 1 = header
        try:
            email = row["email"].strip().lower()
            name = row["name"].strip()
            tech_stack = row["tech_stack"].strip()
            raw_batch = row["batch_id"].strip()
            batch_key = raw_batch.lower()

            if not (email and name and tech_stack and raw_batch):
                errors.append(f"Row {i}: missing fields")
                continue

            batch = own_batches.get(raw_batch) or own_batches.get(batch_key)
            if not batch:
                # Distinguish "doesn't exist" vs "exists but not yours"
                existing = id_to_owner.get(raw_batch) or name_to_owner.get(batch_key)
                if existing:
                    errors.append(
                        f"Row {i}: batch '{raw_batch}' belongs to another TL — ask admin to reassign"
                    )
                else:
                    errors.append(
                        f"Row {i}: no batch found for '{raw_batch}' (use the batch name or UUID exactly)"
                    )
                continue

            batch_id = str(batch.id)  # use the real UUID downstream
            if db.query(User).filter(User.email == email).first():
                skipped += 1
                continue

            if settings.DEFAULT_USER_PASSWORD:
                db.add(User(
                    name=name,
                    email=email,
                    role=UserRole.INTERN,
                    status=UserStatus.ACTIVE,
                    password_hash=hash_password(settings.DEFAULT_USER_PASSWORD),
                    tech_stack=tech_stack,
                    batch_id=batch_id,
                    created_by=tl.id,
                ))
            else:
                db.add(User(
                    name=name,
                    email=email,
                    role=UserRole.INTERN,
                    status=UserStatus.INACTIVE,
                    tech_stack=tech_stack,
                    batch_id=batch_id,
                    created_by=tl.id,
                ))
            created += 1
        except Exception as e:
            errors.append(f"Row {i}: {e}")

    db.commit()
    return {"created": created, "skipped_duplicates": skipped, "errors": errors}


# --------- TL/Admin: activate users ---------
@router.post("/activate")
def activate_users(
    payload: ActivateUsersIn,
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin_or_tl),
):
    users = db.query(User).filter(User.id.in_(payload.user_ids)).all()
    if not users:
        raise HTTPException(404, "No users found")

    activated = []
    for u in users:
        # TL can only activate interns in their batches
        if actor.role == UserRole.TECHNICAL_LEAD:
            if u.role != UserRole.INTERN:
                continue
            batch = db.query(Batch).filter(Batch.id == u.batch_id).first()
            if not batch or batch.tl_id != actor.id:
                continue

        if u.status == UserStatus.INACTIVE:
            if settings.DEFAULT_USER_PASSWORD:
                # Default-password mode: activate immediately, no email needed.
                u.status = UserStatus.ACTIVE
                if not u.password_hash:
                    u.password_hash = hash_password(settings.DEFAULT_USER_PASSWORD)
                activated.append(str(u.id))
            else:
                u.status = UserStatus.PENDING_PASSWORD
                token = _create_activation_token(db, u)
                db.flush()
                send_activation_email(to_email=u.email, name=u.name, token=token)
                activated.append(str(u.id))

    db.commit()
    default_pw = settings.DEFAULT_USER_PASSWORD
    return {
        "activated": activated,
        "count": len(activated),
        "default_password": default_pw if default_pw else None,
        "note": (
            f"Users can login immediately with default password '{default_pw}'."
            if default_pw else "Activation emails sent."
        ),
    }


# --------- Deactivate ---------
@router.post("/{user_id}/deactivate", response_model=UserOut)
def deactivate_user(user_id: UUID, db: Session = Depends(get_db), actor: User = Depends(require_admin_or_tl)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404, "User not found")
    if actor.role == UserRole.TECHNICAL_LEAD:
        if u.role != UserRole.INTERN:
            raise HTTPException(403, "TLs may only deactivate interns")
        batch = db.query(Batch).filter(Batch.id == u.batch_id).first()
        if not batch or batch.tl_id != actor.id:
            raise HTTPException(403, "Not your batch")
    u.status = UserStatus.DEACTIVATED
    db.commit()
    db.refresh(u)
    return u


# --------- List users ---------
@router.get("", response_model=List[UserOut])
def list_users(
    role: Optional[UserRole] = None,
    status_f: Optional[UserStatus] = Query(default=None, alias="status"),
    batch_id: Optional[UUID] = None,
    db: Session = Depends(get_db),
    actor: User = Depends(get_current_user),
):
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    if status_f:
        q = q.filter(User.status == status_f)
    if batch_id:
        q = q.filter(User.batch_id == batch_id)

    if actor.role == UserRole.TECHNICAL_LEAD:
        my_batches = [b.id for b in db.query(Batch).filter(Batch.tl_id == actor.id).all()]
        q = q.filter(User.batch_id.in_(my_batches))
    elif actor.role == UserRole.INTERN:
        # interns see only themselves
        q = q.filter(User.id == actor.id)

    return q.order_by(User.created_at.desc()).all()


# --------- Admin-triggered password reset (sends email) ---------
@router.post("/{user_id}/send-reset")
def admin_send_reset(user_id: UUID, db: Session = Depends(get_db), _: User = Depends(require_admin_or_tl)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404, "User not found")
    token = generate_url_token()
    db.add(AuthToken(
        user_id=u.id, token=token, purpose="RESET",
        expires_at=datetime.utcnow() + timedelta(hours=settings.RESET_TOKEN_EXPIRE_HOURS),
    ))
    db.commit()
    from app.services.notifier import send_reset_email
    send_reset_email(to_email=u.email, name=u.name, token=token)
    return {"ok": True}


# --------- Edit user (rename / change email / reassign) ---------
@router.patch("/{user_id}", response_model=UserOut)
def update_user(
    user_id: UUID,
    payload: "UserUpdateIn",
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin_or_tl),
):
    from app.schemas.schemas import UserUpdateIn  # local import to avoid circular
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404, "User not found")

    # TLs may only edit interns in their own batches
    if actor.role == UserRole.TECHNICAL_LEAD:
        if u.role != UserRole.INTERN:
            raise HTTPException(403, "TLs may only edit their interns")
        batch = db.query(Batch).filter(Batch.id == u.batch_id).first()
        if not batch or batch.tl_id != actor.id:
            raise HTTPException(403, "Not your intern")

    if payload.name is not None:
        u.name = payload.name
    if payload.email is not None:
        new_email = payload.email.lower()
        if new_email != u.email:
            if db.query(User).filter(User.email == new_email).first():
                raise HTTPException(409, "Email already in use")
            u.email = new_email
    if payload.tech_stack is not None and u.role == UserRole.INTERN:
        u.tech_stack = payload.tech_stack
    if payload.batch_id is not None and u.role == UserRole.INTERN:
        b = db.query(Batch).filter(Batch.id == payload.batch_id).first()
        if not b:
            raise HTTPException(400, "Invalid batch")
        u.batch_id = payload.batch_id

    db.commit()
    db.refresh(u)
    return u


# --------- Reactivate (undo a deactivation) ---------
@router.post("/{user_id}/reactivate", response_model=UserOut)
def reactivate_user(user_id: UUID, db: Session = Depends(get_db), actor: User = Depends(require_admin_or_tl)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404, "User not found")
    if actor.role == UserRole.TECHNICAL_LEAD:
        if u.role != UserRole.INTERN:
            raise HTTPException(403, "TLs may only reactivate interns")
        batch = db.query(Batch).filter(Batch.id == u.batch_id).first()
        if not batch or batch.tl_id != actor.id:
            raise HTTPException(403, "Not your intern")
    if u.password_hash:
        u.status = UserStatus.ACTIVE
    else:
        u.status = UserStatus.PENDING_PASSWORD
    db.commit()
    db.refresh(u)
    return u


# --------- BULK: Deactivate multiple users (move to Archive) ---------
@router.post("/bulk-deactivate")
def bulk_deactivate_users(
    payload: ActivateUsersIn,  # reuses {"user_ids": [...]} schema
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin_or_tl),
):
    users = db.query(User).filter(User.id.in_(payload.user_ids)).all()
    if not users:
        raise HTTPException(404, "No users found")

    deactivated = []
    skipped = []
    for u in users:
        # TL can only deactivate interns in their batches
        if actor.role == UserRole.TECHNICAL_LEAD:
            if u.role != UserRole.INTERN:
                skipped.append({"id": str(u.id), "reason": "TLs may only deactivate interns"})
                continue
            batch = db.query(Batch).filter(Batch.id == u.batch_id).first()
            if not batch or batch.tl_id != actor.id:
                skipped.append({"id": str(u.id), "reason": "Not your batch"})
                continue
        # Don't deactivate admins as a safety net
        if u.role == UserRole.ADMIN:
            skipped.append({"id": str(u.id), "reason": "Cannot deactivate admins"})
            continue

        u.status = UserStatus.DEACTIVATED
        deactivated.append(str(u.id))

    db.commit()
    return {"deactivated": deactivated, "count": len(deactivated), "skipped": skipped}


# --------- BULK: Reactivate multiple users (restore from Archive) ---------
@router.post("/bulk-reactivate")
def bulk_reactivate_users(
    payload: ActivateUsersIn,
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin_or_tl),
):
    users = db.query(User).filter(User.id.in_(payload.user_ids)).all()
    if not users:
        raise HTTPException(404, "No users found")

    reactivated = []
    skipped = []
    for u in users:
        if actor.role == UserRole.TECHNICAL_LEAD:
            if u.role != UserRole.INTERN:
                skipped.append({"id": str(u.id), "reason": "TLs may only reactivate interns"})
                continue
            batch = db.query(Batch).filter(Batch.id == u.batch_id).first()
            if not batch or batch.tl_id != actor.id:
                skipped.append({"id": str(u.id), "reason": "Not your batch"})
                continue

        if u.password_hash:
            u.status = UserStatus.ACTIVE
        else:
            u.status = UserStatus.PENDING_PASSWORD
        reactivated.append(str(u.id))

    db.commit()
    return {"reactivated": reactivated, "count": len(reactivated), "skipped": skipped}


# --------- BULK: Permanently delete users from Archive ---------
@router.post("/bulk-delete")
def bulk_delete_users(
    payload: ActivateUsersIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),  # Admin only for permanent delete
):
    users = db.query(User).filter(User.id.in_(payload.user_ids)).all()
    if not users:
        raise HTTPException(404, "No users found")

    deleted = []
    skipped = []
    for u in users:
        # Safety: only delete users that are already DEACTIVATED
        if u.status != UserStatus.DEACTIVATED:
            skipped.append({"id": str(u.id), "email": u.email, "reason": "User must be deactivated first"})
            continue
        # Safety: never delete admins
        if u.role == UserRole.ADMIN:
            skipped.append({"id": str(u.id), "email": u.email, "reason": "Cannot delete admins"})
            continue

        # Clean up every dependent row (attendance, submissions, evaluations,
        # notifications, intern projects, auth tokens) and reassign authored
        # content (weekly plans, announcements) to the acting admin so we
        # don't violate any foreign-key constraints.
        _purge_user_dependencies(db, u, reassign_to=admin)
        deleted.append({"id": str(u.id), "email": u.email})
        db.delete(u)

    db.commit()
    return {"deleted": deleted, "count": len(deleted), "skipped": skipped}


# --------- Single permanent delete (Admin only) ---------
@router.delete("/{user_id}")
def delete_user(user_id: UUID, force: bool = False, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404, "User not found")
    if u.role == UserRole.ADMIN:
        raise HTTPException(403, "Cannot delete admin users")
    if u.status != UserStatus.DEACTIVATED and not force:
        raise HTTPException(400, "User must be deactivated before deletion. Pass ?force=true to delete immediately.")

    _purge_user_dependencies(db, u, reassign_to=admin)
    db.delete(u)
    db.commit()
    return {"ok": True, "deleted_id": str(user_id)}
