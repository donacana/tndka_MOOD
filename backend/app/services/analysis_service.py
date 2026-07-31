from __future__ import annotations

import base64
import binascii
import re
import uuid
from pathlib import Path
from typing import Any

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.repositories.analysis_repository import AnalysisRepository
from app.schemas.analysis import AnalysisResponse, AnalysisResult
from app.services.curator import MockCurator
from app.services.external_ai import ExternalAIClient, ExternalAIError
from app.services.image_features import InvalidImageError, extract_image_features

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
EXTENSIONS = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


class AnalysisService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.curator = MockCurator()
        self.external_client = ExternalAIClient(settings)
        self.settings.upload_dir.mkdir(parents=True, exist_ok=True)

    async def analyze_upload(self, db: Session, upload: UploadFile) -> AnalysisResponse:
        mime_type = upload.content_type or "application/octet-stream"
        if mime_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="JPG, PNG, WEBP 이미지만 업로드할 수 있습니다.",
            )
        content = await upload.read()
        return await self._analyze_bytes(db, content, upload.filename or "uploaded-image", mime_type)

    async def analyze_base64(
        self, db: Session, filename: str, mime_type: str, image_base64: str
    ) -> AnalysisResponse:
        if mime_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(status_code=415, detail="JPG, PNG, WEBP 이미지만 지원합니다.")
        cleaned = re.sub(r"^data:[^;]+;base64,", "", image_base64.strip())
        try:
            content = base64.b64decode(cleaned, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise HTTPException(status_code=400, detail="유효한 Base64 이미지가 아닙니다.") from exc
        return await self._analyze_bytes(db, content, filename, mime_type)

    async def _analyze_bytes(
        self, db: Session, content: bytes, original_filename: str, mime_type: str
    ) -> AnalysisResponse:
        max_bytes = self.settings.max_upload_mb * 1024 * 1024
        if not content:
            raise HTTPException(status_code=400, detail="빈 파일입니다.")
        if len(content) > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"파일은 {self.settings.max_upload_mb}MB 이하여야 합니다.",
            )

        try:
            features = extract_image_features(content, original_filename)
        except InvalidImageError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        mock_result = self.curator.analyze(features, original_filename)
        result = mock_result
        mode = "mock"

        if self.settings.analysis_mode == "external":
            try:
                result = await self.external_client.analyze(content, mime_type, mock_result)
                result["mode"] = "external"
                mode = "external"
            except ExternalAIError as exc:
                result = mock_result | {
                    "mode": "mock-fallback",
                    "fallback_reason": str(exc),
                }
                mode = "mock-fallback"

        try:
            validated = AnalysisResult.model_validate(result)
        except Exception:
            validated = AnalysisResult.model_validate(mock_result | {"mode": "mock-fallback"})
            result = validated.model_dump()
            mode = "mock-fallback"

        stored_filename = f"{uuid.uuid4().hex}{EXTENSIONS[mime_type]}"
        target = self.settings.upload_dir / stored_filename
        target.write_bytes(content)

        record = AnalysisRepository.create(
            db,
            original_filename=original_filename[:255],
            stored_filename=stored_filename,
            mime_type=mime_type,
            analysis_mode=mode,
            brightness=validated.metrics.brightness,
            saturation=validated.metrics.saturation,
            warmth=validated.metrics.warmth,
            spatiality=validated.metrics.spatiality,
            objects=validated.objects,
            moods=validated.moods,
            matched_work_title=validated.work.title,
            matched_work_category=validated.work.category,
            match_reason=validated.work.reason,
            source_note=validated.work.source_note,
            curated_line=validated.curated_line,
            music=[item.model_dump() for item in validated.music],
            raw_result=validated.model_dump(),
        )
        return self.to_response(record)

    @staticmethod
    def to_response(record: Any) -> AnalysisResponse:
        return AnalysisResponse(
            id=record.id,
            original_filename=record.original_filename,
            image_url=f"/uploads/{record.stored_filename}",
            analysis_mode=record.analysis_mode,
            result=AnalysisResult.model_validate(record.raw_result),
            created_at=record.created_at,
        )
