import { ArrowLeft, BarChart3, FileVideo, FolderOpen, Info, ShieldCheck } from "lucide-react";
import { Link, useParams } from "react-router-dom";

import { ErrorState } from "../components/StateBlocks";
import { PageHeader } from "../components/PageHeader";
import { StatusBadge } from "../components/StatusBadge";
import { useResult } from "../hooks/useResult";

function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value) ? value as Record<string, unknown> : {};
}

function valueFrom(summary: Record<string, unknown>, key: string, fallback = "Unavailable") {
  const value = summary[key];
  if (value === null || value === undefined) return fallback;
  if (Array.isArray(value)) return value.length === 0 ? "None" : value.join(", ");
  if (typeof value === "object") return JSON.stringify(value, null, 2);
  return String(value);
}

function displayArtifactPath(path: string | undefined) {
  if (!path) return "No episode path returned";

  const normalized = path.replace(/\\/g, "/");
  const relativeMatch = normalized.match(/\/(episodes\/.+)$/);
  if (relativeMatch) return relativeMatch[1];

  return normalized.length > 72 ? `...${normalized.slice(-69)}` : normalized;
}

function implementationStatusCopy(status: string, exportMode: string) {
  if (status === "available") {
    return exportMode === "preview"
      ? "Verified SDK path is active. Preview mode exports a blurred browser-playable rgb.mp4 and skips the heavier full bundle/report for a faster local demo."
      : "Verified SDK path is active. Full mode runs the SDK episode export and quality report flow.";
  }

  return "Adapter boundary is active. Processing reports a blocked state when SDK runtime dependencies are missing, instead of pretending a real artifact was generated.";
}

export function ResultReview() {
  const { jobId } = useParams();
  const resultQuery = useResult(jobId);
  const result = resultQuery.data;
  const summary = result?.report?.summary ?? {};
  const recordingMetadata = asRecord(summary.recording_metadata ?? summary.recording);
  const sdkIntegration = asRecord(summary.sdk_integration);
  const exportManifest = asRecord(summary.export_manifest);
  const sdkStatus = valueFrom(sdkIntegration, "status", "blocked");
  const exportMode = valueFrom(sdkIntegration, "export_mode", "preview");
  const savedArtifacts = Array.isArray(exportManifest.saved) ? exportManifest.saved.length : 0;
  const skippedArtifacts = Array.isArray(exportManifest.skipped) ? exportManifest.skipped.length : 0;
  const episodeUrl = result?.episode?.url ? `${import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000"}${result.episode.url}` : null;
  const canPreviewVideo = Boolean(episodeUrl && result?.episode?.format === "mp4" && !result.episode.is_placeholder);

  if (resultQuery.isError) {
    return (
      <ErrorState title="Result unavailable">
        Results are available only after a job reaches completed state.
      </ErrorState>
    );
  }

  if (!result) {
    return (
      <section className="large-card">
        <p className="eyebrow">Loading result</p>
        <h1>Opening review workspace</h1>
      </section>
    );
  }

  return (
    <>
      <PageHeader
        eyebrow="Result review"
        title="Processed episode output"
        description="Review artifact paths, generated report metadata, and current SDK integration state."
        action={<StatusBadge status={result.status} />}
      />

      <section className="results-grid">
        <article className="large-card result-card">
          <span className="card-icon">
            <FileVideo size={20} />
          </span>
          <h2>Episode artifact</h2>
          <p className="muted-text artifact-path" title={result.episode?.path ?? undefined}>
            {displayArtifactPath(result.episode?.path)}
          </p>
          {canPreviewVideo && episodeUrl ? (
            <video className="artifact-video" src={episodeUrl} controls preload="metadata" />
          ) : (
            <div className="artifact-preview" title={episodeUrl ?? undefined}>
              <ShieldCheck size={28} />
              <span>
                {result.episode?.is_placeholder
                  ? "SDK-blocked placeholder artifact"
                  : "Privacy-safe review output"}
              </span>
              <small>
                {result.episode?.is_placeholder
                  ? "Real video preview appears here when SDK export is available."
                  : "Artifact preview appears here when a browser-playable file is available."}
              </small>
            </div>
          )}
          <div className="detail-grid single-column">
            <div>
              <span>Format</span>
              <strong>{result.episode?.format ?? "Unknown"}</strong>
            </div>
            <div>
              <span>Finished</span>
              <strong>{result.finished_at ? new Date(result.finished_at).toLocaleString() : "Unknown"}</strong>
            </div>
          </div>
        </article>

        <article className="large-card result-card">
          <span className="card-icon">
            <BarChart3 size={20} />
          </span>
          <h2>Report summary</h2>
          <p className="summary-context">
            {valueFrom(sdkIntegration, "export_mode", "full")} SDK run · {savedArtifacts} saved · {skippedArtifacts} skipped
          </p>
          <div className="summary-stats">
            <div>
              <strong>{valueFrom(summary, "frames_processed", "0")}</strong>
              <span>Frames processed</span>
            </div>
            <div>
              <strong>{valueFrom(summary, "faces_blurred", "0")}</strong>
              <span>Faces blurred</span>
            </div>
            <div>
              <strong>{Array.isArray(summary.warnings) ? summary.warnings.length : 0}</strong>
              <span>Warnings</span>
            </div>
          </div>
          <div className="summary-footnote">
            <span>Metadata source</span>
            <strong>{valueFrom(recordingMetadata, "metadata_source", "filesystem")}</strong>
          </div>
          <div className="summary-output-strip">
            <div>
              <span>Saved outputs</span>
              <strong>{savedArtifacts}</strong>
            </div>
            <div>
              <span>Skipped outputs</span>
              <strong>{skippedArtifacts}</strong>
            </div>
          </div>
        </article>

        <article className="large-card result-card sdk-status-card">
          <span className="card-icon">
            <Info size={20} />
          </span>
          <h2>Implementation status</h2>
          <div className="sdk-note">
            <strong>SDK integration: {sdkStatus}</strong>
            <span>{implementationStatusCopy(sdkStatus, exportMode)}</span>
          </div>
        </article>

        <article className="large-card result-card metadata-card">
          <span className="card-icon">
            <FolderOpen size={20} />
          </span>
          <h2>Metadata</h2>
          <dl>
            <div>
              <dt>Job ID</dt>
              <dd>{result.job_id}</dd>
            </div>
            <div>
              <dt>Recording ID</dt>
              <dd>{result.recording_id}</dd>
            </div>
            <div>
              <dt>Metadata source</dt>
              <dd>{valueFrom(recordingMetadata, "metadata_source", "filesystem")}</dd>
            </div>
            <div>
              <dt>SDK metadata</dt>
              <dd>{valueFrom(recordingMetadata, "sdk_metadata_available", "false")}</dd>
            </div>
          </dl>
        </article>
      </section>

      <div className="action-row">
        <Link to="/" className="button secondary-button">
          <ArrowLeft size={16} />
          Back to recordings
        </Link>
      </div>
    </>
  );
}
