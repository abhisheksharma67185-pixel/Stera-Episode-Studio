import { Navigate, Route, Routes } from "react-router-dom";

import { AppShell } from "./components/AppShell";
import { JobProgress } from "./pages/JobProgress";
import { JobsIndex } from "./pages/JobsIndex";
import { RecordingsDashboard } from "./pages/RecordingsDashboard";
import { ResultReview } from "./pages/ResultReview";

export function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<RecordingsDashboard />} />
        <Route path="/jobs" element={<JobsIndex />} />
        <Route path="/jobs/:jobId" element={<JobProgress />} />
        <Route path="/results/:jobId" element={<ResultReview />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
