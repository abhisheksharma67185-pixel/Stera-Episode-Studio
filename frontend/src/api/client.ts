export type Recording = {
  id: number;
  recording_key: string;
  filename: string;
  filepath: string;
  size_bytes: number;
  duration_seconds: number | null;
  status: string;
  created_at: string;
  updated_at: string;
};

export type Job = {
  job_id: string;
  recording_id: number;
  status: "queued" | "running" | "completed" | "failed" | string;
  progress_percent: number;
  progress_stage: string;
  started_at: string | null;
  finished_at: string | null;
  error_code: string | null;
  error_message: string | null;
  episode_output_path: string | null;
  report_output_path: string | null;
  created_at: string;
  updated_at: string;
};

export type Result = {
  job_id: string;
  recording_id: number;
  status: string;
  episode: {
    path: string;
    url?: string | null;
    format: string;
    is_placeholder?: boolean;
  } | null;
  report: {
    path: string;
    summary: Record<string, unknown>;
  } | null;
  started_at: string | null;
  finished_at: string | null;
};

export type ApiError = Error & {
  status?: number;
  detail?: unknown;
};

type ErrorDetail = {
  detail?: string | {
    code?: string;
    message?: string;
    job_id?: string;
  };
};

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";
const API_PREFIX = "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${API_PREFIX}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
    ...init,
  });

  if (!response.ok) {
    let detail: unknown;
    try {
      detail = await response.json();
    } catch {
      detail = await response.text();
    }

    const error = new Error(`Request failed with ${response.status}`) as ApiError;
    error.status = response.status;
    error.detail = detail;
    throw error;
  }

  return response.json() as Promise<T>;
}

export const api = {
  getRecordings: () => request<Recording[]>("/recordings"),
  getJobs: () => request<Job[]>("/jobs"),
  createJob: (recordingId: number) =>
    request<Job>("/jobs", {
      method: "POST",
      body: JSON.stringify({ recording_id: recordingId }),
    }),
  getJob: (jobId: string) => request<Job>(`/jobs/${jobId}`),
  retryJob: (jobId: string) =>
    request<Job>(`/jobs/${jobId}/retry`, {
      method: "POST",
    }),
  getResult: (jobId: string) => request<Result>(`/results/${jobId}`),
};

export function getApiErrorMessage(error: unknown) {
  const apiError = error as ApiError;
  const detail = (apiError.detail as ErrorDetail | undefined)?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (detail?.message) {
    return detail.job_id ? `${detail.message} Current job: ${detail.job_id}` : detail.message;
  }

  return apiError.message || "Request failed.";
}
