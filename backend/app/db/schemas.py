from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class RecordingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    recording_key: str
    filename: str
    filepath: str
    size_bytes: int
    duration_seconds: Optional[float] = None
    status: str
    created_at: datetime
    updated_at: datetime


class CreateJobRequest(BaseModel):
    recording_id: int = Field(..., gt=0)


class JobResponse(BaseModel):
    job_id: str
    recording_id: int
    status: str
    progress_percent: int
    progress_stage: str
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    episode_output_path: Optional[str] = None
    report_output_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class ResultResponse(BaseModel):
    job_id: str
    recording_id: int
    status: str
    episode: Optional[dict[str, Any]] = None
    report: Optional[dict[str, Any]] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None


class HealthResponse(BaseModel):
    status: str
    app_name: str
    environment: str
