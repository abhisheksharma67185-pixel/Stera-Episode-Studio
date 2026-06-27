# Stera Episode Studio - Test Plan

## Goal

Verify that the system works end to end, remains understandable under failure, and handles representative operational cases.

## 1. Recording Discovery

### Case 1.1 - Valid Recordings Directory

Steps:

- Place one or more supported recordings in the configured directory.
- Start the backend.
- Open the frontend.

Expected:

- Recordings appear in the dashboard.
- Metadata renders without crashing.

### Case 1.2 - Empty Directory

Expected:

- Clean empty state.
- No crash.
- Clear message such as "No recordings found".

### Case 1.3 - Unreadable or Missing Directory

Expected:

- Backend returns a clear failure.
- Frontend surfaces an understandable message.

## 2. Job Creation

### Case 2.1 - Create Job for Valid Recording

Expected:

- `POST /api/jobs` returns a job ID.
- Job status starts as `queued` or `running`.

### Case 2.2 - Create Job for Nonexistent Recording

Expected:

- API returns `404 NOT_FOUND`.

### Case 2.3 - Duplicate Active Job

Expected:

- The API returns `409 CONFLICT`.
- The response includes `DUPLICATE_ACTIVE_JOB` and the active job ID.

## 3. Happy Path Processing

### Case 3.1 - Small Valid Recording

Expected:

- Job advances through stages.
- Job finishes as `completed`.
- Episode output path is persisted.
- Report output path is persisted.
- Result page renders.

### Case 3.2 - Longer Valid Recording

Expected:

- System remains responsive.
- Progress updates continue.
- Job eventually completes or fails clearly.

## 4. Failure Handling

### Case 4.1 - Corrupt Recording

Expected:

- Job ends as `failed`.
- Error code and message are persisted.
- UI shows understandable failure state.

### Case 4.2 - Missing Required Stream

Expected:

- Structured failure such as `MISSING_REQUIRED_STREAM`.

### Case 4.3 - Export Failure

Expected:

- Job ends as `failed`.
- No false completed state.
- Partial output is not presented as successful result.

### Case 4.4 - Report Generation Failure

Expected:

- Job ends as `failed`, or partial success behavior is clearly documented if supported.

## 5. Persistence

### Case 5.1 - Refresh During Running Job

Expected:

- Frontend re-fetches job status successfully.

### Case 5.2 - Refresh After Completed Job

Expected:

- Completed result remains accessible.

### Case 5.3 - Application Restart

Expected:

- Job and result metadata remain in SQLite.

## 6. UI Behavior

### Case 6.1 - Loading States

Expected:

- Skeleton, spinner, or loading text appears where appropriate.

### Case 6.2 - Empty States

Expected:

- Clean messages for no recordings and no results.

### Case 6.3 - Failure States

Expected:

- Errors are readable and actionable.

## 7. Privacy Validation

### Case 7.1 - Browser-Visible Output

Expected:

- Only processed privacy-safe output is shown.
- Raw source recording is not exposed in browser routes.

## 8. Required Checklist Coverage

- Happy path processing.
- Malformed file path.
- Missing stream.
- Long recording.
- Repeated processing.
- Failure visibility.
- Persistence after refresh.

## 9. Manual Demo Checklist

Before screen recording:

- One valid recording completes successfully.
- One failure case is available or documented.
- Timestamps and status labels look clean.
- Output folders are generated correctly.
- README setup steps are verified from scratch.
