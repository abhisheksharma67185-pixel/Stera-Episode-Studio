# Stera Episode Studio - Database Design

## Storage Model

The application uses SQLite for persistent application state and the local filesystem for large artifacts.

Database responsibilities:

- Store recording references
- Store processing jobs
- Store progress state
- Store output metadata
- Store error information

Filesystem responsibilities:

- Source recordings
- Exported episodes
- Generated reports

## Table: `recordings`

Purpose: stores metadata for discovered recordings.

Fields:

- `id`: primary key
- `recording_key`: stable unique identifier
- `filename`: source filename
- `filepath`: absolute or normalized relative path
- `size_bytes`: file size
- `duration_seconds`: nullable duration
- `status`: discovery or availability status
- `created_at`: creation timestamp
- `updated_at`: update timestamp

Example schema:

```sql
CREATE TABLE recordings (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  recording_key TEXT NOT NULL UNIQUE,
  filename TEXT NOT NULL,
  filepath TEXT NOT NULL,
  size_bytes INTEGER NOT NULL,
  duration_seconds REAL,
  status TEXT NOT NULL DEFAULT 'ready',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

## Table: `jobs`

Purpose: tracks each processing attempt.

Fields:

- `id`: primary key
- `job_key`: stable public identifier
- `recording_id`: foreign key to `recordings`
- `status`: `queued`, `running`, `completed`, or `failed`
- `progress_percent`: integer from 0 to 100
- `progress_stage`: current processing stage
- `error_code`: nullable structured failure code
- `error_message`: nullable human-readable message
- `episode_output_path`: nullable output path
- `report_output_path`: nullable report path
- `report_summary_json`: nullable JSON summary
- `started_at`: nullable start timestamp
- `finished_at`: nullable finish timestamp
- `created_at`: creation timestamp
- `updated_at`: update timestamp

Example schema:

```sql
CREATE TABLE jobs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  job_key TEXT NOT NULL UNIQUE,
  recording_id INTEGER NOT NULL,
  status TEXT NOT NULL,
  progress_percent INTEGER NOT NULL DEFAULT 0,
  progress_stage TEXT NOT NULL DEFAULT 'queued',
  error_code TEXT,
  error_message TEXT,
  episode_output_path TEXT,
  report_output_path TEXT,
  report_summary_json TEXT,
  started_at TEXT,
  finished_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (recording_id) REFERENCES recordings (id)
);
```

## Relationships

- One recording can have many jobs.
- Each job belongs to exactly one recording.
- Repeated processing creates separate job rows and separate output folders.

```text
recordings.id 1 ---- * jobs.recording_id
```

## State Conventions

Recording status:

- `ready`: discovered and processable.
- `missing`: previously known but no longer present.
- `unsupported`: present but not supported by the processing pipeline.

Job status:

- `queued`: job has been created and is waiting to run.
- `running`: worker is processing the recording.
- `completed`: episode output and report output were created and persisted.
- `failed`: processing stopped and error fields explain why.

## Output Layout Conventions

```text
episodes/{recording_stem}/{job_key}/episode.*
reports/{recording_stem}/{job_key}/report.json
```

This keeps artifacts grouped by source recording and job.

## Persistence Rules

- A job row is created before processing starts.
- A job must not be marked completed until both episode export and report generation succeed.
- A failed job should retain `error_code` and `error_message`.
- Partial output paths should not be presented as valid completed results.
- Output paths should be normalized relative paths rather than arbitrary user-provided paths.

## Suggested Indexes

```sql
CREATE INDEX idx_recordings_recording_key ON recordings(recording_key);
CREATE INDEX idx_jobs_job_key ON jobs(job_key);
CREATE INDEX idx_jobs_recording_id ON jobs(recording_id);
CREATE INDEX idx_jobs_status ON jobs(status);
```
