import { ArrowLeft, FileVideo, RotateCcw } from "lucide-react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { PrimaryButton } from "../components/Buttons";
import { ErrorState } from "../components/StateBlocks";
import { PageHeader } from "../components/PageHeader";
import { ProgressBar } from "../components/ProgressBar";
import { ProgressTimeline } from "../components/ProgressTimeline";
import { StatusBadge } from "../components/StatusBadge";
import { useRetryJob } from "../hooks/useJobs";
import { useJobPolling } from "../hooks/useJobPolling";
import { humanizeToken } from "../utils/format";

function formatDate(value: string | null) {
  if (!value) return "Not started";
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
    second: "2-digit",
  }).format(new Date(value));
}

export function JobProgress() {
  const { jobId } = useParams();
  const navigate = useNavigate();
  const retryJob = useRetryJob();
  const jobQuery = useJobPolling(jobId);
  const job = jobQuery.data;

  if (jobQuery.isError) {
    return (
      <ErrorState title="Job not found">
        This job may not exist, or the backend may be unavailable.
      </ErrorState>
    );
  }

  if (!job) {
    return (
      <section className="large-card">
        <p className="eyebrow">Loading job</p>
        <h1>Preparing progress view</h1>
      </section>
    );
  }

  async function retry() {
    if (!jobId) return;
    const nextJob = await retryJob.mutateAsync(jobId);
    navigate(`/jobs/${nextJob.job_id}`);
  }

  return (
    <>
      <PageHeader
        eyebrow="Processing job"
        title="Episode processing"
        description={`Recording #${job.recording_id} · ${job.job_id}`}
        action={<StatusBadge status={job.status} />}
      />

      <section className="progress-card">
        <div className="progress-card-top">
          <span className="recording-icon">
            <FileVideo size={22} />
          </span>
          <div>
            <p>Recording #{job.recording_id}</p>
            <h2>{job.progress_percent}%</h2>
          </div>
        </div>
        <ProgressBar value={job.progress_percent} />
        <div className="progress-details">
          <span>Current stage</span>
          <strong>{humanizeToken(job.progress_stage)}</strong>
        </div>
        <div className="detail-grid">
          <div>
            <span>Started</span>
            <strong>{formatDate(job.started_at)}</strong>
          </div>
          <div>
            <span>Updated</span>
            <strong>{formatDate(job.updated_at)}</strong>
          </div>
          <div>
            <span>Finished</span>
            <strong>{formatDate(job.finished_at)}</strong>
          </div>
        </div>
        {job.status === "failed" ? (
          <div className="failure-note">
            <strong>{job.error_code ?? "Processing failed"}</strong>
            <span>{job.error_message ?? "No error details were returned."}</span>
          </div>
        ) : null}
      </section>

      <ProgressTimeline currentStage={job.progress_stage} status={job.status} />

      <div className="action-row">
        <Link to="/" className="button secondary-button">
          <ArrowLeft size={16} />
          Back
        </Link>
        {job.status === "completed" ? (
          <Link to={`/results/${job.job_id}`} className="button primary-button">
            View result
          </Link>
        ) : null}
        {job.status === "failed" ? (
          <PrimaryButton onClick={retry} disabled={retryJob.isPending}>
            <RotateCcw size={16} />
            {retryJob.isPending ? "Retrying" : "Retry"}
          </PrimaryButton>
        ) : null}
      </div>
    </>
  );
}
