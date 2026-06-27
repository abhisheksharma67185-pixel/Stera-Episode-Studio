# Stera Episode Studio - Known Issues

This project intentionally prioritizes a reliable end-to-end v1 over advanced system breadth.

## Current Limitations

### 1. Polling Instead of Push Updates

Job progress is fetched by polling rather than WebSockets. This keeps the design simple, but progress is not truly real-time.

### 2. Progress Precision May Be Approximate

Depending on available SDK metadata, percentage progress may be estimated. Stage-based progress is treated as the more reliable signal.

### 3. Local-Machine Scope

The system is optimized for a local or single-environment workflow and does not yet target multi-user distributed operation.

### 4. No Browser Upload for Very Large Recordings

The application expects source recordings in a configured local directory. This is intentional for reliability, but less flexible than upload-based ingestion.

### 5. Cancellation May Not Be Implemented in v1

A running job may not be cancelable depending on the final implementation.

### 6. Limited Concurrency Controls

If multiple jobs are allowed simultaneously, contention and resource usage are not yet deeply optimized. The preferred v1 behavior is to optimize for one active job.

### 7. SDK Runtime Dependencies Must Be Present

The adapter has a real SDK path for the verified `stera-sdk` APIs. Real local execution requires the package to be installed in the active backend environment. Video export uses system `ffmpeg` when available or the packaged `imageio-ffmpeg` fallback.

### 8. Report Richness Depends on Available SDK Data

The quality and richness of generated reports may vary depending on what the SDK exposes cleanly.

## Implementation Risks

- Full SDK export has been locally validated, but it is slower than preview mode on larger recordings.
- Some malformed recordings may surface generic SDK errors before they are classified more precisely.
- Face detection quality depends on the detector and recording quality.
- Duration and stream metadata may be expensive or unavailable for some formats.
- Partial output cleanup needs careful handling so failed outputs are not mistaken for completed results.

## Future Improvements

- WebSocket or SSE progress streaming
- Retry and cancellation controls
- Batch processing
- Richer report UI
- Stronger concurrency management
- Cloud or object storage support
- Authentication and role-based access
