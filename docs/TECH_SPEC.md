# Stera Episode Studio - Technical Specification

## 1. System Overview

Stera Episode Studio is a two-tier local web application with lightweight persistence. It is optimized for a complete end-to-end processing workflow: discover local robotics recordings, process a selected recording asynchronously through the Stera SDK, apply privacy protection, export an episode, generate a report, and persist job state.

## 2. Stack

- Frontend: React + TypeScript + Vite
- Styling: local CSS design system in `frontend/src/styles.css`
- Server state: TanStack Query
- Backend: FastAPI + Python
- Persistence: SQLite
- Processing: Stera SDK behind an adapter
- File storage:
  - `recordings/` for source inputs
  - `episodes/` for processed episode outputs
  - `reports/` for generated reports
  - `data/app.db` for SQLite persistence

## 3. Design Principles

- End-to-end first: prioritize a working processing spine over feature breadth.
- Streaming over bulk loading: iterate over frames or samples incrementally where the SDK allows.
- Clear operational state: every job has explicit status, progress, timestamps, and failure details.
- Privacy by default: browser-visible artifacts must be privacy-safe.
- Explainable simplicity: prefer polling, SQLite, local storage, and a thread-backed worker for v1.

## 4. Frontend Architecture

### Pages

- `RecordingsPage`: list recordings, show metadata, and expose the process action.
- `JobPage`: show queued/running progress and poll status.
- `ResultPage`: show completed output summary, report summary, and output metadata.

### Components

- `AppShell`
- `RecordingList`
- `RecordingCard`
- `MetadataPanel`
- `ProcessButton`
- `JobStatusCard`
- `ProgressBar`
- `FailureState`
- `ResultSummary`
- `ReportPanel`

### State Strategy

Use TanStack Query for server state:

- Recording discovery queries
- Job creation mutation
- Job status polling
- Result and history queries

Use local component state only for UI selection and view toggles.

### API Wrapper

Create a small frontend API layer with:

- `getRecordings()`
- `startProcessing(recordingId)`
- `getJob(jobId)`
- `getResult(jobId)`
- `getJobHistory()`

## 5. Backend Architecture

### Modules

```text
backend/
  app/
    api/
      recordings.py
      jobs.py
      results.py
    core/
      config.py
    db/
      database.py
      models.py
      schemas.py
    services/
      recording_service.py
      job_service.py
      processing_service.py
      report_service.py
    utils/
      paths.py
    main.py
  requirements.txt
  .env.example
```

### Processing Strategy

When a recording is submitted:

1. Validate that the recording exists and belongs to the configured recordings directory.
2. Create a job row in SQLite.
3. Mark status as `queued`.
4. Launch processing in a background worker.
5. Update status, progress percentage, and progress stage incrementally.
6. Persist episode and report output metadata on success.
7. Persist a classified failure reason on failure.

### Background Job Approach

Use a thread-backed in-process worker for v1. This keeps the project easy to understand, supports blocking SDK calls, and is enough for a single-machine demo. `asyncio.to_thread` is acceptable where the API needs an async bridge around blocking work.

## 6. Processing Pipeline Stages

Use these internal progress stages:

1. `validating_input`
2. `opening_session`
3. `reading_metadata`
4. `processing_frames`
5. `blurring_faces`
6. `exporting_episode`
7. `generating_report`
8. `persisting_outputs`
9. `completed`

Numeric progress can be approximate. If exact progress is unavailable, stage-based visibility is still required.

## 7. Failure Model

Classify failures where possible:

- `FILE_NOT_FOUND`
- `UNSUPPORTED_FORMAT`
- `MISSING_REQUIRED_STREAM`
- `PROCESSING_ERROR`
- `EXPORT_ERROR`
- `REPORT_ERROR`
- `UNKNOWN_ERROR`

The UI should show a friendly summary. Logs may preserve diagnostic detail, but must not include raw frame data or sensitive visual content.

## 8. Storage Layout

```text
project-root/
  backend/
    app/
  frontend/
  recordings/
  episodes/
  reports/
  data/
    app.db
```

Output naming:

```text
episodes/{recording_stem}/{job_id}/episode.*
reports/{recording_stem}/{job_id}/report.json
```

This prevents collisions and keeps manual debugging straightforward.

## 9. Privacy Controls

- Do not serve raw source recordings through the UI.
- Only expose safe output artifacts.
- Validate filesystem paths to avoid path traversal.
- Restrict processing to configured directories.
- Apply face blurring before writing previewable or exported visual artifacts.
- Do not report partial outputs as complete.

## 10. Testing Strategy

Backend:

- Happy path processing
- Nonexistent recording
- Corrupt recording
- Missing stream
- Failed export
- Job persistence across restarts where feasible

Frontend:

- Recordings list renders
- Start processing action works
- Polling updates status
- Completed state renders
- Failure state renders

Manual demo:

- One small valid recording
- One malformed recording
- One longer recording

## 11. Stretch Goals

Only after the core works:

- Retry failed jobs
- Richer report visualization
- Batch processing queue
- Side-by-side metadata compare
- Health dashboard
- Cancellation support
