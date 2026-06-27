import json
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.constants import JobStatus, ProgressStage
from app.db.models import Job, Recording


def utc_now():
    return datetime.now(timezone.utc)


def create_job(db: Session, recording: Recording) -> Job:
    job = Job(
        job_key=f"job_{uuid.uuid4().hex[:12]}",
        recording_id=recording.id,
        status=JobStatus.QUEUED.value,
        progress_percent=0,
        progress_stage=ProgressStage.QUEUED.value,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_job_by_key(db: Session, job_key: str) -> Job | None:
    return db.query(Job).filter(Job.job_key == job_key).first()


def list_jobs(db: Session):
    return db.query(Job).order_by(Job.created_at.desc()).all()


def get_active_job_for_recording(db: Session, recording_id: int) -> Job | None:
    return (
        db.query(Job)
        .filter(
            Job.recording_id == recording_id,
            Job.status.in_([JobStatus.QUEUED.value, JobStatus.RUNNING.value]),
        )
        .first()
    )


def update_job_progress(
    db: Session,
    job: Job,
    *,
    status: str,
    progress_percent: int,
    progress_stage: str,
    error_code: str | None = None,
    error_message: str | None = None,
) -> Job:
    if job.started_at is None and status == JobStatus.RUNNING.value:
        job.started_at = utc_now()

    job.status = status
    job.progress_percent = progress_percent
    job.progress_stage = progress_stage
    job.error_code = error_code
    job.error_message = error_message
    job.updated_at = utc_now()

    db.commit()
    db.refresh(job)
    return job


def mark_job_completed(
    db: Session,
    job: Job,
    *,
    episode_output_path: str,
    report_output_path: str,
    report_summary: dict,
) -> Job:
    job.status = JobStatus.COMPLETED.value
    job.progress_percent = 100
    job.progress_stage = ProgressStage.COMPLETED.value
    job.episode_output_path = episode_output_path
    job.report_output_path = report_output_path
    job.report_summary_json = json.dumps(report_summary)
    job.finished_at = utc_now()
    job.updated_at = utc_now()

    db.commit()
    db.refresh(job)
    return job


def mark_job_failed(db: Session, job: Job, *, error_code: str, error_message: str) -> Job:
    job.status = JobStatus.FAILED.value
    job.error_code = error_code
    job.error_message = error_message
    job.finished_at = utc_now()
    job.updated_at = utc_now()

    db.commit()
    db.refresh(job)
    return job
