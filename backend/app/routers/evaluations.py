# app/routers/evaluations.py

from uuid import UUID

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.evaluation import EvaluationCreate, EvaluationResponse, EvaluationUpdate
from app.services.evaluation_service import evaluation_service

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])


@router.get("/", response_model=list[EvaluationResponse])
def get_evaluations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return evaluation_service.list(db, skip=skip, limit=limit)


@router.get("/{evaluation_id}", response_model=EvaluationResponse)
def get_evaluation(
    evaluation_id: UUID,
    db: Session = Depends(get_db),
):
    return evaluation_service.get(db, evaluation_id)


@router.post("/", response_model=EvaluationResponse, status_code=status.HTTP_201_CREATED)
def create_evaluation(
    payload: EvaluationCreate,
    db: Session = Depends(get_db),
):
    return evaluation_service.create_evaluation(db, payload)


@router.put("/{evaluation_id}", response_model=EvaluationResponse)
def update_evaluation(
    evaluation_id: UUID,
    payload: EvaluationUpdate,
    db: Session = Depends(get_db),
):
    return evaluation_service.update_evaluation(db, evaluation_id, payload)


@router.delete("/{evaluation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_evaluation(
    evaluation_id: UUID,
    db: Session = Depends(get_db),
) -> Response:
    evaluation_service.delete(db, evaluation_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
