# Stera Episode Studio - Product Requirements Document

## 1. Overview

Stera Episode Studio is a web-based internal tool for browsing robotics recordings, processing them through the Stera SDK, and reviewing the resulting privacy-safe exported episodes and quality reports.

The product is designed for research and engineering workflows where recordings may be large, malformed, or incomplete, and where reliability, explainability, and operational judgment matter more than visual polish.

The system enables a user to:

- Browse available local recordings
- Inspect recording metadata
- Trigger processing for a selected recording
- Track job progress asynchronously
- Review the processed episode and generated report
- Persist outputs and job history for later access

## 2. Problem Statement

Robotics and embodied-AI workflows often produce large sensor recordings that are difficult to inspect manually and unsafe to expose directly because they may contain personally identifiable visual data such as faces.

A usable internal processing tool should:

- Provide a simple way to select and process recordings
- Safely transform raw recordings into privacy-safe exported artifacts
- Avoid crashing on large or malformed data
- Provide visibility into progress, failures, and outputs
- Make engineering tradeoffs explicit and easy to explain

## 3. Goals

### Primary Goals

- Build a working end-to-end pipeline from recording selection to processed output review.
- Process recordings asynchronously without blocking the UI.
- Blur faces before preview or export.
- Export an episode artifact and generate a report artifact.
- Persist job state and output metadata.
- Handle large recordings in a streaming-friendly, failure-tolerant way.

### Secondary Goals

- Provide a clean, minimal, professional UI.
- Make failure states understandable.
- Keep implementation simple, reviewable, and demo-friendly.

## 4. Non-Goals

The following are explicitly out of scope for v1 unless there is remaining time:

- Multi-user authentication and authorization
- Cloud storage integration
- Browser upload for very large recordings
- Real-time collaborative review
- Advanced analytics dashboards
- 3D scene reconstruction or viewer
- Distributed job queues
- Full production deployment hardening

## 5. Target Users

### Primary User

Research engineer or robotics engineer who needs to process a local recording and review the result.

### Secondary User

Hiring reviewer or interviewer evaluating engineering quality, system design, and code clarity.

## 6. User Stories

- As a user, I want to see which recordings are available so I can select one quickly.
- As a user, I want to inspect basic metadata before processing so I know what I am running.
- As a user, I want to start processing with one click so I can get a result without manual scripting.
- As a user, I want progress updates so I know the system is not stuck.
- As a user, I want clear error states so I can understand failures.
- As a user, I want to view the processed output safely, without exposing raw unblurred faces.
- As a user, I want the generated report saved for later access.
- As a user, I want previous job results persisted so I do not lose track of completed work.

## 7. Core Workflow

1. User opens the app.
2. App lists recordings from a configured local recordings directory.
3. User selects a recording.
4. User reviews metadata and clicks Process.
5. Backend creates a processing job and returns a job ID.
6. Frontend polls for job status.
7. Backend processes the recording using the Stera SDK:
   - Reads frames incrementally
   - Detects and blurs faces
   - Performs optional extra processing if enabled
   - Exports the episode
   - Generates a report
8. Job completes or fails with structured status.
9. User opens the result page.
10. User reviews processed video, episode metadata, and report.

## 8. Functional Requirements

### 8.1 Recording Discovery

- The system must scan a configured local directory for supported recordings.
- The system must list recordings with stable identifiers.
- The system should display useful metadata when available:
  - File name
  - Size
  - Created or modified time
  - Duration if derivable
  - Stream availability summary

### 8.2 Recording Selection

- The user must be able to select exactly one recording to process.
- The system should prevent duplicate simultaneous processing of the same recording unless explicitly allowed.

### 8.3 Job Creation

- The system must provide an action to start processing a recording.
- Processing must occur asynchronously.
- The response to job creation must return immediately with a job ID and initial status.

### 8.4 Processing Pipeline

- The processing pipeline must use the Stera SDK.
- The system must blur detected faces before preview or export.
- The system must export an episode artifact.
- The system must generate a report artifact.
- The implementation should stream work incrementally rather than loading the full recording into memory.

### 8.5 Progress Reporting

- The frontend must show live-ish progress via polling.
- Job states must include at least:
  - `queued`
  - `running`
  - `completed`
  - `failed`
- The system should expose a progress percentage or progress stage label.

### 8.6 Result Persistence

- The system must save:
  - Job metadata
  - Output paths
  - Report metadata
  - Timestamps
  - Failure reason if any
- The system should support reopening previous results after refresh.

### 8.7 Review Experience

- The user must be able to open a completed result.
- The user must be able to inspect:
  - Processed output reference
  - Report summary
  - Job metadata
  - Completion status

### 8.8 Failure Handling

- The system must fail gracefully for:
  - Corrupt files
  - Unsupported recordings
  - Missing streams
  - Partial outputs
- The UI must display understandable failure messages.

## 9. Privacy and Safety Requirements

- Raw unblurred visual output must not be shown in the browser preview.
- Output artifacts exposed through the UI must be privacy-safe.
- Logs should avoid leaking sensitive content or unnecessary raw frame data.

## 10. Performance Requirements

- The UI should remain responsive during processing.
- The job creation API should respond quickly.
- The system should be able to process long recordings without attempting to materialize all frames in memory.
- The system should support at least one active processing job reliably on a developer machine.

## 11. Reliability Requirements

- Failures should be explicit and recoverable.
- Partial output should not be reported as complete.
- Reprocessing behavior should be deterministic and documented.
- The system should maintain consistent job state after refresh.

## 12. UX Principles

- Minimal and professional, not flashy.
- Fast to understand in a demo.
- Clear status labels and empty states.
- Strong emphasis on confidence, clarity, and error visibility.

## 13. Success Criteria

The project is successful if:

- A reviewer can clone and run the project from README.
- A user can browse, select, and process a recording end to end.
- Face blurring is applied before review.
- Episode export and report generation both complete successfully.
- Progress is visible in the UI.
- Outputs and metadata persist.
- Malformed recordings fail gracefully with clear messaging.
- Engineering decisions are clearly documented.

## 14. Risks

- SDK method ambiguity or missing examples
- Performance issues on very large recordings
- Malformed inputs with inconsistent metadata
- Long processing times in local-only environments
- Difficulty estimating progress precisely if the SDK does not expose total work

## 15. SDK Integration Status

- Resolved: MCAP traversal uses verified `MCAPReader` and `session.frames()` APIs.
- Resolved: face privacy uses verified `FaceBlurrer(model="mediapipe")`.
- Resolved: browser-visible output is a blurred `rgb.mp4` generated from SDK frame traversal.
- Resolved: full mode supports `session.export(...)` and `Evaluate(session).export(...)`.
- Remaining refinement: if the evaluation team expects a stricter report schema, align the UI summary fields to that schema.
- Remaining refinement: tune progress from stage-based updates toward frame-level percentages.

## 16. v1 Deliverable Definition

A successful v1 submission includes:

- Working frontend and backend
- End-to-end processing flow
- Persisted job and result metadata
- Clear documentation
- Screen recording
- Code that is understandable in a live follow-up session
