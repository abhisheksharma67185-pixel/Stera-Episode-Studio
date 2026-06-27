import { Link, useSearchParams } from "react-router-dom";
import { ChevronRight } from "lucide-react";

import { ErrorState, EmptyState } from "../components/StateBlocks";
import { PageHeader } from "../components/PageHeader";
import { StatusBadge } from "../components/StatusBadge";
import { useJobs } from "../hooks/useJobs";

export function JobsIndex() {
  const [searchParams] = useSearchParams();
  const jobsQuery = useJobs();
  const jobs = jobsQuery.data ?? [];
  const statusFilter = searchParams.get("status") ?? "all";
  const filteredJobs = statusFilter === "all" ? jobs : jobs.filter((job) => job.status === statusFilter);

  if (jobsQuery.isError) {
    return (
      <ErrorState title="Could not load jobs">
        Check that the backend is running and reachable.
      </ErrorState>
    );
  }

  return (
    <>
      <PageHeader
        eyebrow="Job history"
        title="Processing jobs"
        description="Recent backend jobs, their terminal state, and review links when outputs are ready."
      />
      <div className="filter-tabs" aria-label="Job status filters">
        <Link className={`filter-tab ${statusFilter === "all" ? "active" : ""}`} to="/jobs">
          All
        </Link>
        <Link className={`filter-tab ${statusFilter === "completed" ? "active" : ""}`} to="/jobs?status=completed">
          Completed
        </Link>
        <Link className={`filter-tab ${statusFilter === "failed" ? "active" : ""}`} to="/jobs?status=failed">
          Failed
        </Link>
        <Link className={`filter-tab ${statusFilter === "running" ? "active" : ""}`} to="/jobs?status=running">
          Running
        </Link>
      </div>
      {jobs.length === 0 ? (
        <EmptyState title="No jobs yet">Start processing from the recordings dashboard.</EmptyState>
      ) : filteredJobs.length === 0 ? (
        <EmptyState title={`No ${statusFilter} jobs`}>
          Choose another status filter or start a new processing job.
        </EmptyState>
      ) : (
        <section className="content-section">
          <div className="section-heading">
            <h2>{statusFilter === "all" ? "All jobs" : `${statusFilter} jobs`}</h2>
            <span>{filteredJobs.length} shown</span>
          </div>
          <div className="job-list">
            {filteredJobs.map((job) => (
              <Link to={`/jobs/${job.job_id}`} className="job-row" key={job.job_id}>
                <div>
                  <h2>{job.job_id}</h2>
                  <p>Recording #{job.recording_id}</p>
                </div>
                <span>{job.progress_percent}%</span>
                <StatusBadge status={job.status} />
                <ChevronRight size={18} className="job-row-arrow" />
              </Link>
            ))}
          </div>
        </section>
      )}
    </>
  );
}
