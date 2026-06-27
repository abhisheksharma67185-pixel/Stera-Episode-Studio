# Stera Episode Studio - Architecture

## 1. High-Level Architecture

Stera Episode Studio is a local two-tier web application. The React frontend communicates with a FastAPI backend over HTTP. The backend discovers recordings from local storage, manages jobs in SQLite, and dispatches processing work to a thread-backed worker that uses the Stera SDK.

```mermaid
flowchart TD
  UI["React + TypeScript Frontend"] -->|HTTP| API["FastAPI Backend"]
  API --> RecSvc["Recording Discovery Service"]
  API --> JobSvc["Job Service"]
  API --> ResultSvc["Result Service"]
  JobSvc --> DB[("SQLite")]
  RecSvc --> Recordings["recordings/"]
  JobSvc --> Worker["Thread-backed Processing Worker"]
  Worker --> ProcSvc["Processing Service"]
  ProcSvc --> SDK["Stera SDK"]
  ProcSvc --> Episodes["episodes/"]
  ProcSvc --> Reports["reports/"]
  Worker --> DB
  ResultSvc --> Episodes
  ResultSvc --> Reports
  ResultSvc --> DB
```

## 2. Core Components

### Frontend

Responsibilities:

- Render recording discovery results.
- Show selected recording metadata.
- Start processing jobs.
- Poll running jobs through TanStack Query.
- Render completed results and report summaries.
- Render friendly failure states.

Primary pages:

- `RecordingsPage`
- `JobPage`
- `ResultPage`

Primary components:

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

### Backend API

Responsibilities:

- Register routes for recordings, jobs, and results.
- Validate request payloads.
- Enforce filesystem boundaries.
- Create and query jobs.
- Dispatch background processing.
- Return structured errors.

### Recording Discovery Service

Responsibilities:

- Scan `recordings/` or the configured recordings directory.
- Filter supported formats.
- Produce stable recording identifiers.
- Capture basic file metadata.
- Optionally derive duration and stream metadata through the Stera SDK.

### Job Service

Responsibilities:

- Create queued jobs.
- Prevent duplicate active jobs for the same recording.
- Update job progress and timestamps.
- Persist terminal success or failure state.
- Return job history.

### Processing Service

Responsibilities:

- Open the selected recording through the Stera SDK.
- Process frames or samples incrementally.
- Apply face blurring before writing browser-visible artifacts.
- Export processed episode output.
- Generate report output.
- Update progress stages.

### Result Service

Responsibilities:

- Return completed job output metadata.
- Ensure only privacy-safe artifacts are exposed.
- Refuse result access for queued, running, or failed jobs.

## 3. Data Flow

1. Frontend calls `GET /api/recordings`.
2. Backend scans the recordings directory and returns discovered metadata.
3. User selects a recording and calls `POST /api/jobs`.
4. Backend validates the recording, creates a queued job, and returns immediately.
5. Worker marks the job `running`.
6. Processing service opens the recording, processes frames incrementally, blurs faces, exports the episode, and generates a report.
7. Worker persists output paths and marks the job `completed`.
8. Frontend polls `GET /api/jobs/{job_id}` until the job reaches a terminal state.
9. Frontend calls `GET /api/results/{job_id}` for completed output metadata.

## 4. Job State Machine

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> running
  queued --> failed
  running --> completed
  running --> failed
  completed --> [*]
  failed --> [*]
```

Rules:

- `completed` requires successful export, report generation, and persistence.
- `failed` must include a safe error message and classified error code where possible.
- Partial outputs must not be presented as completed results.

## 5. Storage Layout

```text
stera-episode-studio/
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
  frontend/
    # left for later
  recordings/
  episodes/
  reports/
  data/
    app.db
  docs/
```

Current repository documentation may live at the repository root until implementation begins. If docs move under `docs/`, root links in `README.md` should be updated in the same change.

## 6. Output Naming

```text
episodes/{recording_stem}/{job_id}/episode.*
reports/{recording_stem}/{job_id}/report.json
```

This naming scheme avoids collisions, keeps artifacts easy to inspect, and makes it clear which job produced each output.

## 7. Security and Privacy Boundaries

- Raw recordings are source inputs only and must not be served to the frontend.
- Result APIs expose only completed, privacy-safe artifacts.
- All filesystem access must be constrained to configured roots.
- Path traversal attempts must be rejected.
- Logs should contain operational metadata, not raw frame data.

## 8. Engineering Decisions to Defend

- Local recordings directory instead of browser upload.
- Polling instead of WebSockets.
- SQLite for simplicity and persistence.
- Background job execution instead of synchronous request processing.
- Incremental processing to avoid memory blowups.
- Explicit job states and failure reasons.
- Privacy-safe review only.
