import { motion } from "framer-motion";
import { Activity, CheckCircle2, FileVideo, Play, RefreshCw, Upload, XCircle } from "lucide-react";
import { useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

import type { Recording } from "../api/client";
import { getApiErrorMessage } from "../api/client";
import { PrimaryButton, SecondaryButton } from "../components/Buttons";
import { EmptyState, ErrorState } from "../components/StateBlocks";
import { MetricCard } from "../components/MetricCard";
import { PageHeader } from "../components/PageHeader";
import { StatusBadge } from "../components/StatusBadge";
import { useCreateJob, useJobs } from "../hooks/useJobs";
import { useRecordings } from "../hooks/useRecordings";

function formatBytes(bytes: number) {
  if (bytes === 0) return "0 B";
  const units = ["B", "KB", "MB", "GB", "TB"];
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  const value = bytes / 1024 ** index;
  return `${value.toFixed(value >= 10 ? 0 : 1)} ${units[index]}`;
}

function formatTime(value: string) {
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(value));
}

function RecordingCard({ recording }: { recording: Recording }) {
  const navigate = useNavigate();
  const createJob = useCreateJob();

  async function startProcessing() {
    const job = await createJob.mutateAsync(recording.id);
    navigate(`/jobs/${job.job_id}`);
  }

  return (
    <motion.article
      className="recording-card"
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -2 }}
      transition={{ duration: 0.22, ease: "easeOut" }}
    >
      <div className="recording-main">
        <span className="recording-icon">
          <FileVideo size={20} />
        </span>
        <div>
          <h2>{recording.filename}</h2>
          <p>{recording.filepath}</p>
        </div>
      </div>
      <div className="recording-meta">
        <span>{formatBytes(recording.size_bytes)}</span>
        <span>Updated {formatTime(recording.updated_at)}</span>
      </div>
      <div className="recording-action-stack">
        <div className="recording-actions">
          <StatusBadge status={recording.status} />
          <PrimaryButton onClick={startProcessing} disabled={createJob.isPending}>
            <Play size={16} />
            {createJob.isPending ? "Starting" : "Process"}
          </PrimaryButton>
        </div>
        {createJob.isError ? <p className="inline-error">{getApiErrorMessage(createJob.error)}</p> : null}
      </div>
    </motion.article>
  );
}

function RecordingIntakeCard() {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);

  function stageFiles(files: FileList | null) {
    if (!files) return;
    setSelectedFiles(Array.from(files).filter((file) => file.name.toLowerCase().endsWith(".mcap")));
  }

  return (
    <section className="intake-card">
      <div className="intake-copy">
        <span className="recording-icon">
          <Upload size={20} />
        </span>
        <div>
          <h2>Add recordings</h2>
          <p>Select `.mcap` files here to review names before placing them in the local recordings folder.</p>
        </div>
      </div>
      <label className="intake-dropzone">
        <input
          type="file"
          accept=".mcap"
          multiple
          onChange={(event) => stageFiles(event.target.files)}
        />
        <Upload size={16} />
        <span>Choose .mcap files</span>
      </label>
      {selectedFiles.length > 0 ? (
        <div className="staged-recordings-list">
          {selectedFiles.map((file) => (
            <article className="recording-card staged-recording-card" key={`${file.name}-${file.size}`}>
              <div className="recording-main">
                <span className="recording-icon">
                  <FileVideo size={20} />
                </span>
                <div>
                  <h2>{file.name}</h2>
                  <p>Selected in browser. Copy this file into the local recordings folder, then refresh.</p>
                </div>
              </div>
              <div className="recording-meta">
                <span>{formatBytes(file.size)}</span>
                <span>Pending discovery</span>
              </div>
              <div className="recording-action-stack">
                <div className="recording-actions">
                  <StatusBadge status="selected" />
                  <button className="button secondary-button" disabled>
                    Not added yet
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      ) : null}
    </section>
  );
}

export function RecordingsDashboard() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const recordingsQuery = useRecordings();
  const jobsQuery = useJobs();
  const recordings = recordingsQuery.data ?? [];
  const jobs = jobsQuery.data ?? [];
  const readyRecordings = recordings.filter((recording) => recording.status === "ready");
  const activeRecordingFilter = searchParams.get("recordingStatus") ?? "all";
  const visibleRecordings = activeRecordingFilter === "ready" ? readyRecordings : recordings;
  const completedJobs = jobs.filter((job) => job.status === "completed").length;
  const failedJobs = jobs.filter((job) => job.status === "failed").length;

  if (recordingsQuery.isError) {
    return (
      <ErrorState title="Could not load recordings">
        Check that the backend is running and the API base URL points to it.
      </ErrorState>
    );
  }

  return (
    <>
      <PageHeader
        eyebrow="Local review pipeline"
        title="Stera Episode Studio"
        description="Browse local robotics recordings, launch privacy-safe processing jobs, and review generated episode artifacts."
        action={
          <SecondaryButton onClick={() => recordingsQuery.refetch()}>
            <RefreshCw size={16} />
            Refresh
          </SecondaryButton>
        }
      />

      <section className="metrics-row">
        <MetricCard
          label="Recordings"
          value={recordings.length}
          icon={FileVideo}
          onClick={() => navigate("/")}
        />
        <MetricCard
          label="Ready"
          value={readyRecordings.length}
          icon={Activity}
          tone="lavender"
          onClick={() => navigate("/?recordingStatus=ready")}
        />
        <MetricCard
          label="Completed jobs"
          value={completedJobs}
          icon={CheckCircle2}
          tone="green"
          onClick={() => navigate("/jobs?status=completed")}
        />
        <MetricCard
          label="Failed jobs"
          value={failedJobs}
          icon={XCircle}
          tone="red"
          onClick={() => navigate("/jobs?status=failed")}
        />
      </section>

      <RecordingIntakeCard />

      {recordings.length === 0 && !recordingsQuery.isLoading ? (
        <EmptyState title="No recordings found">
          Add supported .mcap files to the configured recordings directory, then refresh this dashboard.
        </EmptyState>
      ) : visibleRecordings.length === 0 && !recordingsQuery.isLoading ? (
        <EmptyState title={`No ${activeRecordingFilter} recordings`}>
          Choose another dashboard metric or refresh after adding recordings.
        </EmptyState>
      ) : (
        <section className="content-section">
          <div className="section-heading">
            <h2>{activeRecordingFilter === "ready" ? "Ready recordings" : "Recordings"}</h2>
            <span>{recordingsQuery.isLoading ? "Scanning" : `${visibleRecordings.length} shown`}</span>
          </div>
          <div className="recordings-list">
            {visibleRecordings.map((recording) => (
              <RecordingCard recording={recording} key={recording.id} />
            ))}
          </div>
        </section>
      )}
    </>
  );
}
