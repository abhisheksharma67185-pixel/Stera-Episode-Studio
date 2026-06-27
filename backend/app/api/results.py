from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.constants import JobStatus
from app.db.database import get_db
from app.db.schemas import ResultResponse
from app.services.job_service import get_job_by_key
from app.utils.mappers import to_result_response

router = APIRouter(prefix="/results", tags=["results"])


@router.get("/{job_key}", response_model=ResultResponse)
def get_result(job_key: str, db: Session = Depends(get_db)):
    job = get_job_by_key(db, job_key)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    if job.status != JobStatus.COMPLETED.value:
        raise HTTPException(status_code=409, detail="Job is not completed yet.")

    return to_result_response(job)
