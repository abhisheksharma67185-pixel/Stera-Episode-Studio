# Stera Episode Studio - Engineering Decisions

This document explains the major design decisions in the project using a simple ADR-style format.

## 1. Use a Configured Local Recordings Directory Instead of Browser Upload

Context: Recordings may be large and are likely to live on disk already.

Decision: The application discovers recordings from a configured local directory instead of requiring browser upload.

Rationale: Large local files are operationally awkward to upload through a browser. Directory-based discovery produces a simpler, more reliable demo flow and better matches an internal tooling workflow.

Tradeoffs: This reduces flexibility for remote use and assumes the runtime has access to the recordings directory.

## 2. Use Asynchronous Background Processing Instead of Synchronous Request Handling

Context: Processing may take a long time and should not block the UI or hold an HTTP request open.

Decision: Job creation returns quickly, and processing runs in the background.

Rationale: This keeps the frontend responsive, makes state observable, and mirrors how production systems usually treat long-running work.

Tradeoffs: Background state management adds complexity compared with a single synchronous endpoint.

## 3. Use Polling Instead of WebSockets for Progress Updates

Context: The user needs progress visibility, but implementation simplicity matters for the assessment.

Decision: The frontend polls the job status endpoint on an interval.

Rationale: Polling is simple, predictable, easy to debug, and fully sufficient for low-frequency job updates in a local-first system.

Tradeoffs: Polling is less real-time and slightly less efficient than push-based updates.

## 4. Use SQLite for Metadata Persistence

Context: The application needs to persist jobs and results, but the system is single-machine and assessment-scoped.

Decision: Use SQLite instead of a larger external database.

Rationale: SQLite is lightweight, easy to set up, stable, and perfectly adequate for a local internal tool.

Tradeoffs: SQLite is not ideal for large concurrent multi-user workloads.

## 5. Prefer Streaming or Incremental Processing Over Bulk Loading

Context: Some recordings may exceed one hour in length.

Decision: Processing should iterate incrementally through the recording rather than materializing all frames into memory.

Rationale: This is safer, more memory-efficient, and better aligned with long-running recording workflows.

Tradeoffs: Progress estimation may be more approximate, and the code may be slightly more involved.

## 6. Do Not Expose Raw Source Recordings Through the Browser

Context: Recordings may contain faces and other sensitive visual content.

Decision: Only privacy-safe processed artifacts should be reviewable through the UI.

Rationale: This enforces privacy by default and reduces the risk of unsafe preview behavior.

Tradeoffs: Debugging raw issues may require local developer tooling rather than browser inspection.

## 7. Use Explicit Stage Labels in Addition to Numeric Progress

Context: Precise percentage progress may not always be available from the underlying SDK.

Decision: Track both `progress_percent` and `progress_stage`.

Rationale: Stage-based progress remains informative even when exact work totals are unknown.

Tradeoffs: Percentages may sometimes be approximate rather than exact.

## 8. Treat Malformed or Partial Recordings as First-Class Failure Cases

Context: Real datasets are messy.

Decision: The backend explicitly handles corruption, missing streams, and unsupported formats with structured failures.

Rationale: A tool that fails clearly is more valuable than one that crashes or silently produces bad output.

Tradeoffs: This adds validation and error-modeling work upfront.

## 9. Optimize for One Strong Path Instead of Many Optional Features

Context: The assessment explicitly values end-to-end quality over breadth.

Decision: Prioritize recording discovery, processing, progress, persistence, and result review over advanced optional features.

Rationale: A small, well-defended system demonstrates stronger engineering judgment than a broad but fragile one.

Tradeoffs: The product may appear less feature-rich at first glance.

## 10. Keep the Architecture Intentionally Simple and Explainable

Context: The project includes a live follow-up discussion without AI assistance.

Decision: Choose a lightweight design that can be explained file-by-file and tradeoff-by-tradeoff.

Rationale: Clarity and maintainability matter for review quality and interview success.

Tradeoffs: Some production-grade optimizations are intentionally deferred.
