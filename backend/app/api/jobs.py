import threading

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.constants import ErrorCode, JobStatus
from app.db.database import get_db
from app.db.models import Recording
from app.db.schemas import CreateJobRequest, JobResponse
from app.services.job_service import (
    create_job,
    get_active_job_for_recording,
    get_job_by_key,
    list_jobs,
)
from app.services.processing_service import run_processing_job
from app.utils.mappers import to_job_response

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[JobResponse])
def get_jobs(db: Session = Depends(get_db)):
    jobs = list_jobs(db)
    return [to_job_response(job) for job in jobs]


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_processing_job(payload: CreateJobRequest, db: Session = Depends(get_db)):
    recording = db.query(Recording).filter(Recording.id == payload.recording_id).first()
    if not recording:
        raise HTTPException(status_code=404, detail="Recording not found.")

    active_job = get_active_job_for_recording(db, recording.id)
    if active_job:
        raise HTTPException(
            status_code=409,
            detail={
                "code": ErrorCode.DUPLICATE_ACTIVE_JOB.value,
                "message": "An active job already exists for this recording.",
                "job_id": active_job.job_key,
            },
        )

    job = create_job(db, recording)

    worker = threading.Thread(target=run_processing_job, args=(job.job_key,), daemon=True)
    worker.start()

    return to_job_response(job)


@router.get("/{job_key}", response_model=JobResponse)
def get_job(job_key: str, db: Session = Depends(get_db)):
    job = get_job_by_key(db, job_key)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return to_job_response(job)


@router.post("/{job_key}/retry", response_model=JobResponse)
def retry_job(job_key: str, db: Session = Depends(get_db)):
    old_job = get_job_by_key(db, job_key)
    if not old_job:
        raise HTTPException(status_code=404, detail="Job not found.")

    if old_job.status != JobStatus.FAILED.value:
        raise HTTPException(status_code=409, detail="Only failed jobs can be retried.")

    recording = old_job.recording
    active_job = get_active_job_for_recording(db, recording.id)
    if active_job:
        raise HTTPException(
            status_code=409,
            detail={
                "code": ErrorCode.DUPLICATE_ACTIVE_JOB.value,
                "message": "An active job already exists for this recording.",
                "job_id": active_job.job_key,
            },
        )

    new_job = create_job(db, recording)

    worker = threading.Thread(target=run_processing_job, args=(new_job.job_key,), daemon=True)
    worker.start()

    return to_job_response(new_job)
