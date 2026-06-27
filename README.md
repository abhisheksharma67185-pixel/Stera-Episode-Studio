# Stera Episode Studio

Stera Episode Studio is a full-stack web application for browsing local robotics recordings, creating asynchronous processing jobs, tracking progress, and reviewing privacy-safe output artifacts and reports.

The project is intentionally optimized for a reliable, explainable end-to-end workflow over feature breadth. It focuses on strong engineering judgment, clear operational state, graceful failure handling, and a UI that feels polished without becoming overly flashy.

## Why This Project Exists

Robotics and embodied-AI workflows often produce large local recordings that are operationally difficult to inspect and may contain privacy-sensitive visual data.

A practical internal tool should make it easy to:

- discover available recordings
- start processing safely
- observe progress without blocking the UI
- review outputs and reports
- persist job and result metadata
- fail clearly when inputs are malformed or incomplete

Stera Episode Studio is designed around those goals.

## Core Capabilities

- Browse local `.mcap` recordings from a configured recordings directory
- Create asynchronous processing jobs
- Track job progress and current stage
- Review completed result artifacts and report summaries
- Persist job metadata and output references in SQLite
- Prevent duplicate active jobs for the same recording
- Retry failed jobs
- Surface clear error and empty states
- Keep the processing integration honest by using only verified SDK APIs

## Product Philosophy

This project intentionally prioritizes:

- end-to-end correctness
- clarity of architecture
- operational transparency
- defensible technical tradeoffs
- live interview explainability

It intentionally does not prioritize feature overload, decorative complexity, or invented SDK behavior.

## Tech Stack

Frontend:

- React
- TypeScript
- Vite
- CSS-based design system with warm ivory / pastel premium styling

Backend:

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Stera SDK adapter using verified `stera-sdk` APIs when runtime dependencies are available

Testing:

- Pytest
- FastAPI TestClient

## Project Structure

```text
stera-episode-studio/
  backend/
    app/
      adapters/
      api/
      core/
      db/
      services/
      utils/
      main.py
    tests/
    requirements.txt
    requirements-dev.txt
  frontend/
    src/
      api/
      components/
      hooks/
      pages/
      utils/
      styles.css
  recordings/
  episodes/
  reports/
  data/
  docs/
    PRD.md
    ARCHITECTURE.md
    API_SPEC.md
    DATABASE.md
    DECISIONS.md
    TEST_PLAN.md
    KNOWN_ISSUES.md
    SCREEN_RECORDING_SCRIPT.md
    TASKS.md
  README.md
```

## Architecture Summary

```text
Frontend (React)
    |
    | HTTP
    v
FastAPI Backend
    |
    +--> Recording discovery
    +--> Job creation / status
    +--> Processing service
    +--> Result retrieval
    |
    v
SQLite + Local filesystem
```

The backend uses a background-thread job flow for local v1 processing. This keeps the UI responsive while maintaining a simple architecture that is easy to explain and test.

## Main User Flow

1. Open the dashboard.
2. View discovered recordings from the local recordings directory.
3. Start processing a recording.
4. Watch progress updates on the job page.
5. Open the completed result page.
6. Review artifact paths, report summary, and metadata.

## Frontend Experience

The frontend is designed as a premium product-style internal tool inspired by modern AI software interfaces.

It includes:

- Recordings dashboard
- Jobs index
- Job progress view
- Result review view
- warm ivory / pastel visual language
- subtle hierarchy and clear status handling

The interface aims to feel calm, polished, and trustworthy.

## Backend Behavior

The backend supports:

- health check endpoint
- recordings discovery
- job creation
- job listing
- job polling
- result retrieval
- retry of failed jobs
- duplicate active job prevention

The processing path is intentionally built behind an adapter boundary. The current adapter uses verified Stera SDK APIs for MCAP traversal, face blurring, and `rgb.mp4` export, while still failing honestly when SDK runtime dependencies are unavailable.

## API Overview

Health:

- `GET /api/health`

Recordings:

- `GET /api/recordings`

Jobs:

- `GET /api/jobs`
- `POST /api/jobs`
- `GET /api/jobs/{job_key}`
- `POST /api/jobs/{job_key}/retry`

Results:

- `GET /api/results/{job_key}`

See [docs/API_SPEC.md](docs/API_SPEC.md) for full request and response shapes.

## Local Setup

Prerequisites:

- Python 3.11+
- Node.js 20.19+ or 22.12+ for the Vite frontend toolchain

### Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
cp .env.example .env
```

Start backend:

```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Optional production build check:

```bash
npm run build
```

Frontend expects:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

Open:

```text
http://localhost:5173
```

## Running Tests

From the repo root:

```bash
PYTHONPATH=backend pytest backend/tests
```

Verified result at the current project state:

```text
8 passed, 1 warning
```

The remaining warning is related to the Starlette/httpx TestClient compatibility layer, not the application logic itself.

## What The Tests Cover

The backend test suite covers:

- health endpoint
- recordings discovery
- job creation and lifecycle
- duplicate active job prevention
- result retrieval rules
- retry conflict and retry success paths

The tests use temporary directories and a temporary SQLite database to keep behavior isolated and deterministic.

## Manual Verification Flow

Recommended browser verification flow:

1. Open the dashboard.
2. Confirm recordings are listed or empty state appears cleanly.
3. Click `Process` on a recording.
4. Confirm navigation to the job progress page.
5. Wait for progress to reach completion.
6. Open the result page.
7. Confirm artifact path, report summary, and metadata render correctly.
8. Attempt duplicate processing to confirm the inline duplicate-job error state.
9. Visit `/jobs` and verify job history entries link back to their progress pages.

## Important Note About Stera SDK Integration

The project does not invent Stera SDK calls.

This was a deliberate decision. The backend adapter now uses only SDK APIs that were verified from the `stera-sdk` package source:

- `MCAPReader`
- `FaceBlurrer(model="mediapipe")`
- `session.frames()`
- `session.add_rgb_frame(...)`
- `session.export(...)`
- `Evaluate(session).export(...)`

The active local Python runtime needs `stera-sdk[mediapipe]` installed. For `rgb.mp4` export, the backend uses either system `ffmpeg` or the packaged `imageio-ffmpeg` fallback. If required runtime dependencies are missing, the adapter reports SDK processing as blocked instead of pretending that a real video was generated.

By default, `STERA_EXPORT_MODE=preview` is used for faster local demos. Preview mode still uses the real SDK to traverse frames, blur RGB frames, and produce a browser-playable `rgb.mp4`, but skips the heavier full episode bundle and `Evaluate` HTML report. Set `STERA_EXPORT_MODE=full` to run the complete SDK episode export and quality report path.

Current adapter behavior:

- validates recording presence and supported extension
- extracts SDK metadata when `stera-sdk` is importable, otherwise safe filesystem metadata
- uses the real SDK processing/export/report path when dependencies are available
- writes an explicit blocked report when `stera-sdk`, MediaPipe assets, or `ffmpeg` are unavailable

This keeps the implementation honest while still providing a real integration path for the verified SDK surface.

## Current Limitations

- Real Stera SDK execution requires `stera-sdk[mediapipe]`; video export uses system `ffmpeg` or the included `imageio-ffmpeg` fallback
- Processing is thread-based for local v1 usage
- SQLite is appropriate for local/demo scope, not multi-user production scale
- Progress is stage-based rather than frame-accurate
- Browser-level visual QA should still be performed before final submission screenshots

See [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) for a fuller list.

## Key Engineering Decisions

Some of the main choices in this project:

- Use a configured local recordings directory instead of large browser uploads
- Use background job execution instead of synchronous processing
- Use polling instead of WebSockets for simple, explainable status updates
- Use SQLite for lightweight local persistence
- Keep a strict adapter boundary around SDK integration
- Prefer a small, strong product over a wide but fragile one

See [docs/DECISIONS.md](docs/DECISIONS.md) for detailed rationale and tradeoffs.

## What I Would Build Next

With more time, the next steps would be:

- tune frame-level progress based on SDK iteration counts
- align the displayed report schema with any final SDK evaluator expectations
- make full SDK export mode configurable from the UI

Beyond that:

- richer artifact previews
- improved progress fidelity
- cancellation support
- batch processing
- stronger concurrency handling
- cloud/object storage support
- authentication and multi-user support

## Submission Posture

This project is designed to present well in both code review and live discussion.

It aims to communicate:

- honest engineering judgment
- clear boundaries between verified and blocked functionality
- confidence in architecture
- a polished, product-minded UI
- strong full-stack execution for a local v1 system

## Run Summary

Backend:

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Tests:

```bash
PYTHONPATH=backend pytest backend/tests
```

## Final Note

The most important principle in this project was to build a reliable, explainable, submission-grade system without inventing behavior that cannot be grounded in real code or documentation.

That principle shaped both the backend adapter strategy and the frontend product experience.
