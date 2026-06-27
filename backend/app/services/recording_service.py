from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Recording
from app.utils.paths import ensure_directory

SUPPORTED_EXTENSIONS = {".mcap"}


def recording_stem(filename: str) -> str:
    return Path(filename).stem.replace(" ", "_")


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def sync_recordings_from_disk(db: Session) -> None:
    recordings_dir = ensure_directory(settings.resolve_path(settings.recordings_dir))
    discovered_keys: set[str] = set()

    for file_path in recordings_dir.iterdir():
        if not file_path.is_file():
            continue
        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        discovered_keys.add(file_path.name)

        existing = (
            db.query(Recording)
            .filter(Recording.recording_key == file_path.name)
            .first()
        )

        if existing:
            existing.filepath = str(file_path)
            existing.size_bytes = file_path.stat().st_size
            existing.status = "ready"
            continue

        db.add(
            Recording(
                recording_key=file_path.name,
                filename=file_path.name,
                filepath=str(file_path),
                size_bytes=file_path.stat().st_size,
                duration_seconds=None,
                status="ready",
            )
        )

    existing_recordings = db.query(Recording).all()
    for recording in existing_recordings:
        if recording.recording_key not in discovered_keys:
            recording.status = "missing"

    db.commit()


def list_recordings(db: Session):
    sync_recordings_from_disk(db)
    return (
        db.query(Recording)
        .filter(Recording.status != "missing")
        .order_by(Recording.created_at.desc())
        .all()
    )


def get_recording(db: Session, recording_id: int) -> Recording | None:
    return db.query(Recording).filter(Recording.id == recording_id).first()


def serialize_recording(recording: Recording) -> dict:
    return {
        "id": recording.id,
        "recording_key": recording.recording_key,
        "filename": recording.filename,
        "filepath": recording.filepath,
        "size_bytes": recording.size_bytes,
        "duration_seconds": recording.duration_seconds,
        "status": recording.status,
        "created_at": _iso(recording.created_at),
        "updated_at": _iso(recording.updated_at),
    }
