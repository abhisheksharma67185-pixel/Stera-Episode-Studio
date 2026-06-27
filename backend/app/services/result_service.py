import json

from sqlalchemy.orm import Session

from app.db.models import Job
from app.services.job_service import get_job_by_key


def get_completed_result(db: Session, job_key: str) -> Job | None:
    job = get_job_by_key(db, job_key)
    if not job or job.status != "completed":
        return None
    return job


def parse_report_summary(job: Job) -> dict:
    if not job.report_summary_json:
        return {}
    return json.loads(job.report_summary_json)
