import time
from pathlib import Path

from sqlalchemy.orm import Session

from app.adapters.stera_adapter import SteraProcessingAdapter
from app.core.constants import ErrorCode, JobStatus, ProgressStage
from app.core.logging import get_logger
from app.db.database import SessionLocal
from app.services.job_service import (
    get_job_by_key,
    mark_job_completed,
    mark_job_failed,
    update_job_progress,
)
from app.utils.paths import get_episode_output_path, get_report_output_path

logger = get_logger(__name__)
adapter = SteraProcessingAdapter()


def run_processing_job(job_key: str) -> None:
    db: Session = SessionLocal()

    try:
        job = get_job_by_key(db, job_key)
        if not job:
            logger.error("Job not found: %s", job_key)
            return

        recording = job.recording
        if not recording:
            logger.error("Recording missing for job: %s", job_key)
            return

        recording_path = Path(recording.filepath)
        recording_stem = recording_path.stem

        update_job_progress(
            db,
            job,
            status=JobStatus.RUNNING.value,
            progress_percent=5,
            progress_stage=ProgressStage.VALIDATING_INPUT.value,
        )

        try:
            adapter.validate_recording(recording_path)
        except FileNotFoundError as exc:
            mark_job_failed(
                db,
                job,
                error_code=ErrorCode.FILE_NOT_FOUND.value,
                error_message=str(exc),
            )
            return
        except ValueError as exc:
            mark_job_failed(
                db,
                job,
                error_code=ErrorCode.UNSUPPORTED_FORMAT.value,
                error_message=str(exc),
            )
            return

        time.sleep(0.3)
        update_job_progress(
            db,
            job,
            status=JobStatus.RUNNING.value,
            progress_percent=15,
            progress_stage=ProgressStage.OPENING_SESSION.value,
        )

        time.sleep(0.3)
        update_job_progress(
            db,
            job,
            status=JobStatus.RUNNING.value,
            progress_percent=35,
            progress_stage=ProgressStage.PROCESSING_FRAMES.value,
        )

        time.sleep(0.3)
        update_job_progress(
            db,
            job,
            status=JobStatus.RUNNING.value,
            progress_percent=60,
            progress_stage=ProgressStage.BLURRING_FACES.value,
        )

        episode_output_path = get_episode_output_path(recording_stem, job.job_key)
        report_output_path = get_report_output_path(recording_stem, job.job_key)

        update_job_progress(
            db,
            job,
            status=JobStatus.RUNNING.value,
            progress_percent=80,
            progress_stage=ProgressStage.EXPORTING_EPISODE.value,
        )

        report_summary = adapter.process_recording(
            recording_path=recording_path,
            episode_output_path=episode_output_path,
            report_output_path=report_output_path,
        )

        update_job_progress(
            db,
            job,
            status=JobStatus.RUNNING.value,
            progress_percent=90,
            progress_stage=ProgressStage.GENERATING_REPORT.value,
        )

        mark_job_completed(
            db,
            job,
            episode_output_path=str(episode_output_path),
            report_output_path=str(report_output_path),
            report_summary=report_summary,
        )

        logger.info("Job completed successfully: %s", job_key)

    except Exception as exc:
        logger.exception("Unhandled processing error for job %s", job_key)
        job = get_job_by_key(db, job_key)
        if job:
            mark_job_failed(
                db,
                job,
                error_code=ErrorCode.UNKNOWN_ERROR.value,
                error_message=str(exc),
            )
    finally:
        db.close()
