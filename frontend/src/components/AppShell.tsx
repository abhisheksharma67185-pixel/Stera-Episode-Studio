import { Activity, Database, FolderOpen } from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";

export function AppShell() {
  return (
    <div className="app-shell">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />
      <header className="top-nav">
        <NavLink to="/" className="brand-mark" aria-label="Stera Episode Studio home">
          <span className="brand-icon">
            <Activity size={19} />
          </span>
          <span>Stera Episode Studio</span>
        </NavLink>
        <nav className="nav-links" aria-label="Primary navigation">
          <NavLink to="/" end>
            <FolderOpen size={16} />
            Recordings
          </NavLink>
          <NavLink to="/jobs">
            <Database size={16} />
            Jobs
          </NavLink>
        </nav>
      </header>
      <main className="page-shell">
        <Outlet />
      </main>
    </div>
  );
}
