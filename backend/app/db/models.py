from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.constants import JobStatus, ProgressStage
from app.db.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Recording(Base):
    __tablename__ = "recordings"

    id = Column(Integer, primary_key=True, index=True)
    recording_key = Column(String, unique=True, nullable=False, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    size_bytes = Column(Integer, nullable=False)
    duration_seconds = Column(Float, nullable=True)
    status = Column(String, nullable=False, default="ready")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    jobs = relationship("Job", back_populates="recording")


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_key = Column(String, unique=True, nullable=False, index=True)
    recording_id = Column(Integer, ForeignKey("recordings.id"), nullable=False)

    status = Column(String, nullable=False, default=JobStatus.QUEUED.value)
    progress_percent = Column(Integer, nullable=False, default=0)
    progress_stage = Column(String, nullable=False, default=ProgressStage.QUEUED.value)

    error_code = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)

    episode_output_path = Column(String, nullable=True)
    report_output_path = Column(String, nullable=True)
    report_summary_json = Column(Text, nullable=True)

    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    recording = relationship("Recording", back_populates="jobs")
