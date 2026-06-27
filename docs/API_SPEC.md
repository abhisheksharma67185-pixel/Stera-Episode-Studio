# Stera Episode Studio - API Specification

## Conventions

- Base URL: backend API prefix, for example `http://localhost:8000/api`
- Body format: JSON
- Time format: ISO 8601 strings
- Recordings use integer IDs.
- Jobs use public string keys such as `job_a1b2c3d4e5f6`.
- Terminal job states: `completed`, `failed`
- Non-terminal job states: `queued`, `running`

## Error Shape

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Recording does not exist.",
    "details": {}
  }
}
```

## 1. `GET /api/recordings`

Purpose: returns the list of discovered recordings from the configured recordings directory.

Request params: none.

Request body: none.

Response `200`:

```json
[
  {
    "id": 1,
    "recording_key": "session_a_abc123def456",
    "filename": "session_a.mcap",
    "filepath": "../recordings/session_a.mcap",
    "size_bytes": 184392910,
    "duration_seconds": 3672,
    "status": "ready",
    "created_at": "2026-06-25T10:00:00Z",
    "updated_at": "2026-06-25T10:00:00Z"
  }
]
```

Error cases:

- `500 INTERNAL_SERVER_ERROR` if the recordings directory cannot be read.

## 2. `POST /api/jobs`

Purpose: creates a new processing job for a selected recording.

Request params: none.

Request body:

```json
{
  "recording_id": 1
}
```

Success response `201`:

```json
{
  "job_id": "job_a1b2c3d4e5f6",
  "recording_id": 1,
  "status": "queued",
  "progress_percent": 0,
  "progress_stage": "queued",
  "created_at": "2026-06-25T10:03:00Z"
}
```

Error cases:

- `404 NOT_FOUND` if recording does not exist.
- `409 CONFLICT` with `DUPLICATE_ACTIVE_JOB` if a queued or running job already exists for the recording.
- `500 INTERNAL_SERVER_ERROR` if job creation fails.

## 3. `GET /api/jobs/{job_id}`

Purpose: returns current job status, progress, timestamps, and failure information if applicable.

Path params:

- `job_id`: public job key returned by `POST /api/jobs`.

Request body: none.

Running response `200`:

```json
{
  "job_id": "job_a1b2c3d4e5f6",
  "recording_id": 1,
  "status": "running",
  "progress_percent": 58,
  "progress_stage": "processing_frames",
  "started_at": "2026-06-25T10:03:01Z",
  "finished_at": null,
  "error_code": null,
  "error_message": null,
  "episode_output_path": null,
  "report_output_path": null,
  "created_at": "2026-06-25T10:03:00Z",
  "updated_at": "2026-06-25T10:05:14Z"
}
```

Completed response `200`:

```json
{
  "job_id": "job_a1b2c3d4e5f6",
  "recording_id": 1,
  "status": "completed",
  "progress_percent": 100,
  "progress_stage": "completed",
  "started_at": "2026-06-25T10:03:01Z",
  "finished_at": "2026-06-25T10:12:55Z",
  "error_code": null,
  "error_message": null,
  "episode_output_path": "../episodes/session_a/job_a1b2c3d4e5f6/rgb.mp4",
  "report_output_path": "../reports/session_a/job_a1b2c3d4e5f6/report.json",
  "created_at": "2026-06-25T10:03:00Z",
  "updated_at": "2026-06-25T10:12:55Z"
}
```

Failed response `200`:

```json
{
  "job_id": "job_a1b2c3d4e5f6",
  "recording_id": 1,
  "status": "failed",
  "progress_percent": 22,
  "progress_stage": "opening_session",
  "started_at": "2026-06-25T10:03:01Z",
  "finished_at": "2026-06-25T10:04:10Z",
  "error_code": "MISSING_REQUIRED_STREAM",
  "error_message": "Depth stream missing from recording.",
  "episode_output_path": null,
  "report_output_path": null,
  "created_at": "2026-06-25T10:03:00Z",
  "updated_at": "2026-06-25T10:04:10Z"
}
```

Error cases:

- `404 NOT_FOUND` if job does not exist.

## 4. `GET /api/results/{job_id}`

Purpose: returns result metadata for a completed job.

Path params:

- `job_id`: public job key for a completed job.

Request body: none.

Success response `200`:

```json
{
  "job_id": "job_a1b2c3d4e5f6",
  "recording_id": 1,
  "status": "completed",
  "episode": {
    "path": "../episodes/session_a/job_a1b2c3d4e5f6/rgb.mp4",
    "url": "/artifacts/episodes/session_a/job_a1b2c3d4e5f6/rgb.mp4",
    "format": "mp4",
    "is_placeholder": false
  },
  "report": {
    "path": "../reports/session_a/job_a1b2c3d4e5f6/report.json",
    "summary": {
      "frames_processed": 128340,
      "faces_blurred": 497,
      "warnings": []
    }
  },
  "started_at": "2026-06-25T10:03:01Z",
  "finished_at": "2026-06-25T10:12:55Z"
}
```

Error cases:

- `404 NOT_FOUND` if job does not exist.
- `409 CONFLICT` if job is not yet completed.

## 5. `GET /api/jobs`

Purpose: returns recent job history for the dashboard.

## 6. `POST /api/jobs/{job_id}/retry`

Purpose: retries a failed job by creating a new job for the same recording.

Error cases:

- `404 NOT_FOUND` if job does not exist.
- `409 CONFLICT` if the job is not failed.
- `409 CONFLICT` with `DUPLICATE_ACTIVE_JOB` if a queued or running job already exists for the recording.

## Status Enums

Job status:

- `queued`
- `running`
- `completed`
- `failed`

Progress stages:

- `queued`
- `validating_input`
- `opening_session`
- `reading_metadata`
- `processing_frames`
- `blurring_faces`
- `exporting_episode`
- `generating_report`
- `persisting_outputs`
- `completed`

Error codes:

- `FILE_NOT_FOUND`
- `UNSUPPORTED_FORMAT`
- `MISSING_REQUIRED_STREAM`
- `PROCESSING_ERROR`
- `EXPORT_ERROR`
- `REPORT_ERROR`
- `UNKNOWN_ERROR`
