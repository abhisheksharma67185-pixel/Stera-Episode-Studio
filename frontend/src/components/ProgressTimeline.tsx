import { CheckCircle2, Circle, Loader2 } from "lucide-react";

import { humanizeToken } from "../utils/format";

const stages = [
  "validating_input",
  "opening_session",
  "processing_frames",
  "blurring_faces",
  "exporting_episode",
  "generating_report",
];

type ProgressTimelineProps = {
  currentStage: string;
  status: string;
};

export function ProgressTimeline({ currentStage, status }: ProgressTimelineProps) {
  const currentIndex = stages.indexOf(currentStage);
  const complete = status === "completed";

  return (
    <section className="timeline-grid">
      {stages.map((stage, index) => {
        const isActive = stage === currentStage && status === "running";
        const isDone = complete || (currentIndex >= 0 && index < currentIndex);
        const stateClass = isActive ? "active" : isDone ? "done" : "upcoming";
        const Icon = isActive ? Loader2 : isDone ? CheckCircle2 : Circle;

        return (
          <article className={`timeline-item ${stateClass}`} key={stage}>
            <Icon size={17} className={isActive ? "spin" : ""} />
            <span>{humanizeToken(stage)}</span>
          </article>
        );
      })}
    </section>
  );
}
