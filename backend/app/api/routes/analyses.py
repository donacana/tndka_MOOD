from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.repositories.analysis_repository import AnalysisRepository
from app.schemas.analysis import (
    AnalysisListItem,
    AnalysisResponse,
    Base64AnalysisRequest,
    DeleteResponse,
)
from app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/api/v1/analyses", tags=["analyses"])


def get_service(settings: Settings = Depends(get_settings)) -> AnalysisService:
    return AnalysisService(settings)


@router.post("/upload", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_upload(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    service: AnalysisService = Depends(get_service),
) -> AnalysisResponse:
    return await service.analyze_upload(db, image)


@router.post("/base64", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_base64(
    payload: Base64AnalysisRequest,
    db: Session = Depends(get_db),
    service: AnalysisService = Depends(get_service),
) -> AnalysisResponse:
    return await service.analyze_base64(
        db,
        filename=payload.filename,
        mime_type=payload.mime_type,
        image_base64=payload.image_base64,
    )


@router.get("", response_model=list[AnalysisListItem])
def list_analyses(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[AnalysisListItem]:
    records = AnalysisRepository.list_recent(db, limit)
    return [
        AnalysisListItem(
            id=record.id,
            original_filename=record.original_filename,
            image_url=f"/uploads/{record.stored_filename}",
            analysis_mode=record.analysis_mode,
            matched_work_title=record.matched_work_title,
            moods=record.moods,
            curated_line=record.curated_line,
            created_at=record.created_at,
        )
        for record in records
    ]


@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    service: AnalysisService = Depends(get_service),
) -> AnalysisResponse:
    record = AnalysisRepository.get(db, analysis_id)
    if record is None:
        raise HTTPException(status_code=404, detail="분석 결과를 찾을 수 없습니다.")
    return service.to_response(record)


@router.delete("/{analysis_id}", response_model=DeleteResponse)
def delete_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> DeleteResponse:
    record = AnalysisRepository.get(db, analysis_id)
    if record is None:
        raise HTTPException(status_code=404, detail="분석 결과를 찾을 수 없습니다.")

    stored_path = Path(settings.upload_dir) / record.stored_filename
    AnalysisRepository.delete(db, record)
    stored_path.unlink(missing_ok=True)
    return DeleteResponse(message="분석 결과를 삭제했습니다.", deleted_id=analysis_id)
