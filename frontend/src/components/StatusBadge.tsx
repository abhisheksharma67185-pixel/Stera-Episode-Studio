import { AlertCircle, CheckCircle2, Clock3, Loader2 } from "lucide-react";

import { humanizeToken } from "../utils/format";

type StatusBadgeProps = {
  status: string;
};

const statusIcon = {
  queued: Clock3,
  running: Loader2,
  completed: CheckCircle2,
  failed: AlertCircle,
};

export function StatusBadge({ status }: StatusBadgeProps) {
  const normalized = status.toLowerCase();
  const Icon = statusIcon[normalized as keyof typeof statusIcon] ?? Clock3;

  return (
    <span className={`status-badge status-${normalized}`}>
      <Icon size={14} className={normalized === "running" ? "spin" : ""} />
      {humanizeToken(status)}
    </span>
  );
}
