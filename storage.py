from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, create_engine, select
from sqlalchemy.orm import Session, declarative_base, relationship, sessionmaker

from config import CONFIG
from schemas import CandidateResultDict, SummaryMetricsDict

Base = declarative_base()


class BatchRun(Base):
    __tablename__ = "batch_runs"

    id = Column(Integer, primary_key=True)
    jd_text = Column(Text, nullable=False)
    status = Column(String(32), nullable=False)
    batch_report = Column(Text, nullable=False, default="")
    total_resumes = Column(Integer, nullable=False, default=0)
    passed_count = Column(Integer, nullable=False, default=0)
    rejected_count = Column(Integer, nullable=False, default=0)
    elapsed_seconds = Column(Float, nullable=False, default=0.0)
    estimated_cost = Column(Float, nullable=False, default=0.0)
    warnings = Column(JSON, nullable=False, default=list)
    errors = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)

    candidates = relationship("CandidateRecord", back_populates="batch", cascade="all, delete-orphan")


class CandidateRecord(Base):
    __tablename__ = "candidate_records"

    id = Column(Integer, primary_key=True)
    batch_id = Column(Integer, ForeignKey("batch_runs.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False, default="")
    email = Column(String(255), nullable=False, default="")
    phone = Column(String(64), nullable=False, default="")
    raw_text = Column(Text, nullable=False, default="")
    skills = Column(JSON, nullable=False, default=list)
    years_of_experience = Column(Float, nullable=False, default=0.0)
    education = Column(String(255), nullable=False, default="")
    experience_summary = Column(Text, nullable=False, default="")
    parsed_successfully = Column(Boolean, nullable=False, default=False)
    parsing_error = Column(Text, nullable=False, default="")
    passed_hard_filter = Column(Boolean, nullable=False, default=False)
    rejection_reasons = Column(JSON, nullable=False, default=list)
    skill_match_score = Column(Float, nullable=True)
    experience_relevance_score = Column(Float, nullable=True)
    potential_score = Column(Float, nullable=True)
    total_score = Column(Float, nullable=True)
    reasoning = Column(Text, nullable=False, default="")
    interview_suggestion = Column(Text, nullable=False, default="")
    scoring_error = Column(Text, nullable=False, default="")
    review_status = Column(String(32), nullable=False, default="pending")
    review_notes = Column(Text, nullable=False, default="")

    batch = relationship("BatchRun", back_populates="candidates")


engine = create_engine(f"sqlite:///{CONFIG.database_path.as_posix()}", future=True)
SessionLocal = sessionmaker(bind=engine, future=True)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session() -> Session:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def persist_batch_result(
    jd_text: str,
    status: str,
    batch_report: str,
    metrics: SummaryMetricsDict,
    warnings: list[str],
    errors: list[str],
    candidates: list[CandidateResultDict],
) -> int:
    with get_session() as session:
        batch = BatchRun(
            jd_text=jd_text,
            status=status,
            batch_report=batch_report,
            total_resumes=metrics.get("total_resumes", 0),
            passed_count=metrics.get("passed_count", 0),
            rejected_count=metrics.get("rejected_count", 0),
            elapsed_seconds=metrics.get("elapsed_seconds", 0.0),
            estimated_cost=metrics.get("estimated_cost", 0.0),
            warnings=warnings,
            errors=errors,
            finished_at=datetime.utcnow(),
        )
        session.add(batch)
        session.flush()

        for candidate in candidates:
            session.add(
                CandidateRecord(
                    batch_id=batch.id,
                    file_name=candidate.get("file_name", ""),
                    name=candidate.get("name", ""),
                    email=candidate.get("email", ""),
                    phone=candidate.get("phone", ""),
                    raw_text=candidate.get("raw_text", ""),
                    skills=candidate.get("skills", []),
                    years_of_experience=candidate.get("years_of_experience", 0.0),
                    education=candidate.get("education", ""),
                    experience_summary=candidate.get("experience_summary", ""),
                    parsed_successfully=candidate.get("parsed_successfully", False),
                    parsing_error=candidate.get("parsing_error", ""),
                    passed_hard_filter=candidate.get("passed_hard_filter", False),
                    rejection_reasons=candidate.get("rejection_reasons", []),
                    skill_match_score=candidate.get("skill_match_score"),
                    experience_relevance_score=candidate.get("experience_relevance_score"),
                    potential_score=candidate.get("potential_score"),
                    total_score=candidate.get("total_score"),
                    reasoning=candidate.get("reasoning", ""),
                    interview_suggestion=candidate.get("interview_suggestion", ""),
                    scoring_error=candidate.get("scoring_error", ""),
                    review_status=candidate.get("review_status", "pending"),
                    review_notes=candidate.get("review_notes", ""),
                )
            )
        return batch.id


def list_batch_runs(limit: int = 10) -> list[dict]:
    with get_session() as session:
        stmt = select(BatchRun).order_by(BatchRun.id.desc()).limit(limit)
        runs = session.execute(stmt).scalars().all()
        return [
            {
                "id": run.id,
                "created_at": run.created_at,
                "status": run.status,
                "total_resumes": run.total_resumes,
                "passed_count": run.passed_count,
                "rejected_count": run.rejected_count,
                "estimated_cost": run.estimated_cost,
                "elapsed_seconds": run.elapsed_seconds,
            }
            for run in runs
        ]


def get_batch_details(batch_id: int) -> dict | None:
    with get_session() as session:
        batch = session.get(BatchRun, batch_id)
        if not batch:
            return None
        return {
            "id": batch.id,
            "jd_text": batch.jd_text,
            "status": batch.status,
            "batch_report": batch.batch_report,
            "warnings": batch.warnings,
            "errors": batch.errors,
            "metrics": {
                "total_resumes": batch.total_resumes,
                "passed_count": batch.passed_count,
                "rejected_count": batch.rejected_count,
                "elapsed_seconds": batch.elapsed_seconds,
                "estimated_cost": batch.estimated_cost,
            },
            "candidates": [
                {
                    "id": candidate.id,
                    "file_name": candidate.file_name,
                    "name": candidate.name,
                    "email": candidate.email,
                    "phone": candidate.phone,
                    "skills": candidate.skills,
                    "years_of_experience": candidate.years_of_experience,
                    "education": candidate.education,
                    "experience_summary": candidate.experience_summary,
                    "parsed_successfully": candidate.parsed_successfully,
                    "parsing_error": candidate.parsing_error,
                    "passed_hard_filter": candidate.passed_hard_filter,
                    "rejection_reasons": candidate.rejection_reasons,
                    "skill_match_score": candidate.skill_match_score,
                    "experience_relevance_score": candidate.experience_relevance_score,
                    "potential_score": candidate.potential_score,
                    "total_score": candidate.total_score,
                    "reasoning": candidate.reasoning,
                    "interview_suggestion": candidate.interview_suggestion,
                    "scoring_error": candidate.scoring_error,
                    "review_status": candidate.review_status,
                    "review_notes": candidate.review_notes,
                }
                for candidate in batch.candidates
            ],
        }


def update_candidate_review(candidate_id: int, review_status: str, review_notes: str) -> None:
    with get_session() as session:
        candidate = session.get(CandidateRecord, candidate_id)
        if not candidate:
            return
        candidate.review_status = review_status
        candidate.review_notes = review_notes
