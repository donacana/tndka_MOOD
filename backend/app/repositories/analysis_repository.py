from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analysis import Analysis


class AnalysisRepository:
    @staticmethod
    def create(db: Session, **values: object) -> Analysis:
        record = Analysis(**values)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def get(db: Session, analysis_id: int) -> Analysis | None:
        return db.get(Analysis, analysis_id)

    @staticmethod
    def list_recent(db: Session, limit: int = 30) -> list[Analysis]:
        statement = select(Analysis).order_by(Analysis.created_at.desc()).limit(limit)
        return list(db.scalars(statement).all())

    @staticmethod
    def delete(db: Session, record: Analysis) -> None:
        db.delete(record)
        db.commit()
