from pathlib import Path

from app.core.config import settings
from app.db.database import database_path


def ensure_directories() -> None:
    settings.resolve_path(settings.recordings_dir).mkdir(parents=True, exist_ok=True)
    settings.resolve_path(settings.episodes_dir).mkdir(parents=True, exist_ok=True)
    settings.resolve_path(settings.reports_dir).mkdir(parents=True, exist_ok=True)
    database_path().parent.mkdir(parents=True, exist_ok=True)


def get_episode_output_path(recording_stem: str, job_key: str) -> Path:
    return settings.resolve_path(settings.episodes_dir) / recording_stem / job_key / "rgb.mp4"


def get_report_output_path(recording_stem: str, job_key: str) -> Path:
    return settings.resolve_path(settings.reports_dir) / recording_stem / job_key / "report.json"


def resolve_from_base(base_dir: Path | str, candidate: Path | str) -> Path:
    base = Path(base_dir).resolve()
    path = Path(candidate).resolve()
    if path != base and base not in path.parents:
        raise ValueError(f"Path {path} is outside allowed directory {base}")
    return path


def ensure_directory(path: Path | str) -> Path:
    resolved = Path(path)
    resolved.mkdir(parents=True, exist_ok=True)
    return resolved


def recording_stem(filename: str) -> str:
    return Path(filename).stem.replace(" ", "_")
