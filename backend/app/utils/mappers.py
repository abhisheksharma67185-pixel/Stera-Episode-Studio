import json
from pathlib import Path

from app.db.models import Job
from app.core.config import settings


def _episode_public_url(path_value: str | None) -> str | None:
    if not path_value:
        return None

    episodes_dir = settings.resolve_path(settings.episodes_dir)
    try:
        relative_path = Path(path_value).resolve().relative_to(episodes_dir)
    except ValueError:
        return None

    return f"/artifacts/episodes/{relative_path.as_posix()}"


def to_job_response(job: Job):
    from app.db.schemas import JobResponse

    return JobResponse(
        job_id=job.job_key,
        recording_id=job.recording_id,
        status=job.status,
        progress_percent=job.progress_percent,
        progress_stage=job.progress_stage,
        started_at=job.started_at,
        finished_at=job.finished_at,
        error_code=job.error_code,
        error_message=job.error_message,
        episode_output_path=job.episode_output_path,
        report_output_path=job.report_output_path,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def to_result_response(job: Job):
    from app.db.schemas import ResultResponse

    report_summary = {}
    if job.report_summary_json:
        report_summary = json.loads(job.report_summary_json)

    sdk_integration = report_summary.get("sdk_integration", {})
    is_placeholder = sdk_integration.get("status") == "blocked"

    return ResultResponse(
        job_id=job.job_key,
        recording_id=job.recording_id,
        status=job.status,
        episode={
            "path": job.episode_output_path,
            "url": _episode_public_url(job.episode_output_path),
            "format": "mp4",
            "is_placeholder": is_placeholder,
        } if job.episode_output_path else None,
        report={
            "path": job.report_output_path,
            "summary": report_summary,
        } if job.report_output_path else None,
        started_at=job.started_at,
        finished_at=job.finished_at,
    )
