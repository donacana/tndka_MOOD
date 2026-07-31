from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    analysis_mode: Mapped[str] = mapped_column(String(30), nullable=False, default="mock")

    brightness: Mapped[float] = mapped_column(Float, nullable=False)
    saturation: Mapped[float] = mapped_column(Float, nullable=False)
    warmth: Mapped[float] = mapped_column(Float, nullable=False)
    spatiality: Mapped[str] = mapped_column(String(80), nullable=False)

    objects: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    moods: Mapped[list[str]] = mapped_column(JSON, nullable=False)

    matched_work_title: Mapped[str] = mapped_column(String(255), nullable=False)
    matched_work_category: Mapped[str] = mapped_column(String(120), nullable=False)
    match_reason: Mapped[str] = mapped_column(Text, nullable=False)
    source_note: Mapped[str] = mapped_column(Text, nullable=False)
    curated_line: Mapped[str] = mapped_column(Text, nullable=False)
    music: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    raw_result: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
