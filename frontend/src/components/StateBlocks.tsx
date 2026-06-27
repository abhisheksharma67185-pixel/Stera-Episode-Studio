import { AlertCircle, FolderOpen } from "lucide-react";
import type { ReactNode } from "react";

type StateProps = {
  title: string;
  children: ReactNode;
};

export function EmptyState({ title, children }: StateProps) {
  return (
    <section className="state-card">
      <FolderOpen size={24} />
      <h2>{title}</h2>
      <p>{children}</p>
    </section>
  );
}

export function ErrorState({ title, children }: StateProps) {
  return (
    <section className="state-card error-state">
      <AlertCircle size={24} />
      <h2>{title}</h2>
      <p>{children}</p>
    </section>
  );
}
