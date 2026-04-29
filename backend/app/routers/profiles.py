# app/routers/profiles.py

from uuid import UUID

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.profile import ProfileCreate, ProfileResponse, ProfileUpdate
from app.services.profile_service import profile_service

router = APIRouter(prefix="/profiles", tags=["Profiles"])


@router.get("/", response_model=list[ProfileResponse])
def get_profiles(
    skip: int = 0,
    limit: int = 100,
    role: str | None = None,
    batch_id: UUID | None = None,
    db: Session = Depends(get_db),
):
    return profile_service.list_profiles(db, skip=skip, limit=limit, role=role, batch_id=batch_id)


@router.get("/{profile_id}", response_model=ProfileResponse)
def get_profile(
    profile_id: UUID,
    db: Session = Depends(get_db),
):
    return profile_service.get(db, profile_id)


@router.post("/", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def create_profile(
    payload: ProfileCreate,
    db: Session = Depends(get_db),
):
    return profile_service.create_profile(db, payload)


@router.put("/{profile_id}", response_model=ProfileResponse)
def update_profile(
    profile_id: UUID,
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
):
    return profile_service.update_profile(db, profile_id, payload)


@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(
    profile_id: UUID,
    db: Session = Depends(get_db),
) -> Response:
    profile_service.delete(db, profile_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
