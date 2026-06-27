# Stera Episode Studio - Implementation Tasks

## 1. Repo Setup

- [x] Create `backend/`, `frontend/`, `recordings/`, `episodes/`, `reports/`, and `data/`.
- [x] Scaffold FastAPI backend.
- [x] Scaffold React + TypeScript + Vite frontend.
- [x] Add CSS design system.
- [x] Add TanStack Query.
- [x] Add build and test commands.
- [x] Add environment variable examples.

## 2. Backend Scaffolding

- [x] Implement app bootstrap.
- [x] Implement configuration loading.
- [x] Implement route layer.
- [x] Implement schemas.
- [x] Implement database setup.
- [x] Add structured error handling.

## 3. Recording Discovery

- [x] Implement recording discovery service.
- [x] Scan configured `recordings/` directory.
- [x] Filter supported recording formats.
- [x] Generate stable recording IDs.
- [x] Capture filename, path, size, status, timestamps, and optional duration.
- [x] Validate discovered paths through configured local directories.

## 4. Job Creation

- [x] Implement `POST /api/jobs`.
- [x] Create queued job rows in SQLite.
- [x] Prevent duplicate active jobs for the same recording.
- [x] Start thread-backed background processing.
- [x] Implement `GET /api/jobs`.
- [x] Implement `GET /api/jobs/{job_id}`.
- [x] Implement `POST /api/jobs/{job_id}/retry`.
- [x] Persist job status updates.

## 5. Processing Integration

- [x] Implement processing service.
- [x] Wrap Stera SDK access behind adapter methods.
- [x] Validate input before processing.
- [x] Open recording/session through SDK.
- [x] Process frames incrementally where possible.
- [x] Blur faces before writing browser-visible output.
- [x] Export episode output.
- [x] Generate report output.
- [x] Classify known failures.

## 6. Result Persistence

- [x] Write episode output to `episodes/{recording_stem}/{job_id}/`.
- [x] Write report output to `reports/{recording_stem}/{job_id}/report.json`.
- [x] Persist output paths on completed jobs.
- [x] Persist report summary.
- [x] Ensure partial outputs are not marked complete.
- [x] Implement `GET /api/results/{job_id}`.

## 7. Frontend Views

- [x] Add routing.
- [x] Build API client.
- [x] Build recordings query hook.
- [x] Build job polling hook.
- [x] Build result fetch hook.
- [x] Build reusable status badge.
- [x] Build progress component.
- [x] Build error state component.
- [x] Build recordings dashboard.
- [x] Build job progress screen.
- [x] Build result review screen.

## 8. Documentation

- [x] Keep README updated with setup, run, environment, assumptions, and limitations.
- [x] Keep API spec aligned with implemented endpoints.
- [x] Keep database docs aligned with schema.
- [x] Update decisions when architectural choices change.
- [x] Update known issues honestly before submission.

## 9. Testing

- [x] Happy path processing test.
- [x] Malformed file path test.
- [ ] Missing stream test.
- [x] Long recording manual test.
- [x] Repeated processing test.
- [x] Duplicate active processing test.
- [x] Failure visibility test.
- [x] Persistence after refresh test.
- [ ] Frontend automated render and polling tests.

## 10. Screen Recording Prep

- [x] Choose a non-sensitive sample recording.
- [x] Clear or prepare output folders.
- [x] Start backend and frontend cleanly.
- [x] Follow `docs/SCREEN_RECORDING_SCRIPT.md`.
- [x] Mention decisions and tradeoffs clearly.
- [x] Avoid showing secrets or unrelated local files.
