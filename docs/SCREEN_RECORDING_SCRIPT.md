# Stera Episode Studio - Screen Recording Script

## Target Length

2 to 4 minutes.

## 0:00 - Intro

"This is Stera Episode Studio, a local web app for browsing robotics recordings, processing them through the Stera pipeline, and reviewing privacy-safe episode outputs and reports."

## 0:20 - Problem Solved

"Robotics recordings can be large, malformed, and unsafe to preview directly because visual streams may contain faces. I optimized for a reliable, explainable end-to-end processing pipeline rather than feature breadth."

## 0:45 - Quick Architecture

Show the app and, if useful, briefly show the docs or folder structure.

"The frontend is React, TypeScript, Vite, and a small CSS design system. The backend is FastAPI with SQLite. Processing runs asynchronously in a background worker, and the UI polls job status. Source recordings stay local, while processed episodes and reports are written to separate output folders."

## 1:15 - Process One Recording

Open the recordings dashboard.

"The dashboard scans the local recordings directory and shows basic metadata. I select one recording and start processing. The API creates a job immediately, then processing continues in the background."

Click the process button.

## 1:45 - Show Progress

Open the job progress screen.

"The job has explicit state: queued, running, completed, or failed. Progress can be a percentage when available, but stage-based progress is still useful when the SDK cannot provide exact totals."

Show current stage, progress bar, start time, and status.

## 2:20 - Show Result

Open the result review screen.

"When processing completes, the app persists the blurred `rgb.mp4` output path, report path, timestamps, and report summary. The review surface only exposes privacy-safe outputs."

Show output summary, report summary, and timestamps.

## 2:55 - Decisions and Tradeoffs

"The architecture is intentionally simple: local folder discovery instead of browser upload, polling instead of WebSockets, SQLite instead of a heavier database, and one active job optimized for v1. That keeps the core path reliable and easy to explain."

## 3:30 - Close

"With more time, I would add cancellation, richer report visualization, batch processing, and stronger multi-user controls. For v1, the important piece is the complete processing spine with clear state, persistence, SDK-backed face blurring, and privacy-safe review."

## Demo Checklist

- [ ] Recordings dashboard is visible.
- [ ] Basic metadata and status badges are visible.
- [ ] Process button is used.
- [ ] Job progress screen shows status, progress, stage, and start time.
- [ ] Result review screen shows output path, report summary, and timestamps.
- [ ] Privacy-safe review is mentioned.
- [ ] Decisions and limitations are mentioned.
