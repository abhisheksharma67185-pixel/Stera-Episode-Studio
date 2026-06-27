from enum import Enum


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ProgressStage(str, Enum):
    QUEUED = "queued"
    VALIDATING_INPUT = "validating_input"
    OPENING_SESSION = "opening_session"
    READING_METADATA = "reading_metadata"
    PROCESSING_FRAMES = "processing_frames"
    BLURRING_FACES = "blurring_faces"
    EXPORTING_EPISODE = "exporting_episode"
    GENERATING_REPORT = "generating_report"
    PERSISTING_OUTPUTS = "persisting_outputs"
    COMPLETED = "completed"


class ErrorCode(str, Enum):
    FILE_NOT_FOUND = "FILE_NOT_FOUND"
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    MISSING_REQUIRED_STREAM = "MISSING_REQUIRED_STREAM"
    PROCESSING_ERROR = "PROCESSING_ERROR"
    EXPORT_ERROR = "EXPORT_ERROR"
    REPORT_ERROR = "REPORT_ERROR"
    DUPLICATE_ACTIVE_JOB = "DUPLICATE_ACTIVE_JOB"
    UNKNOWN_ERROR = "UNKNOWN_ERROR"
