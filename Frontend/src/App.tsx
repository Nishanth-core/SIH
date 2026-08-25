import { useState } from "react";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import Interview from "./pages/Interview";
import Learning from "./pages/Learning";
import Progress from "./pages/Progress";
import History from "./pages/History";
import Settings from "./pages/Settings";
import { notifications } from "./data/demo";

type Page = "dashboard" | "interview" | "learning" | "progress" | "history" | "settings";

const PAGE_TITLES: Record<Page, string> = {
  dashboard: "Dashboard",
  interview: "AI Interview",
  learning: "My Learning",
  progress: "Your Progress",
  history: "Interview History",
  settings: "Settings",
};

function NotificationPanel({ onClose }: { onClose: () => void }) {
  return (
    <div
      className="absolute right-0 top-12 w-80 z-50 card anim-scale-in"
      style={{ boxShadow: "0 16px 48px rgba(0,0,0,0.4)" }}
    >
      <div className="px-4 py-3" style={{ borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
        <p className="text-sm font-semibold" style={{ color: "#e2e8f0" }}>Notifications</p>
      </div>
      <div className="flex flex-col"
        style={{ borderTop: "1px solid rgba(255,255,255,0.04)" }}>
        {notifications.map((n) => (
          <div key={n.id} className="px-4 py-3 flex items-start gap-3 hover:bg-white/[0.02] transition-colors cursor-pointer">
            <div
              style={{
                width: 8, height: 8, borderRadius: "50%", flexShrink: 0, marginTop: 5,
                background: n.read ? "#334155" : "#818cf8",
                boxShadow: n.read ? "none" : "0 0 6px rgba(129,140,248,0.5)",
              }}
            />
            <div>
              <p style={{ color: n.read ? "#64748b" : "#94a3b8", fontSize: "0.82rem", lineHeight: 1.4 }}>{n.text}</p>
              <p style={{ color: "#334155", fontSize: "0.72rem", marginTop: 2 }}>{n.time}</p>
            </div>
          </div>
        ))}
      </div>
      <div className="px-4 py-3 flex justify-end" style={{ borderTop: "1px solid rgba(255,255,255,0.06)" }}>
        <button className="text-xs" style={{ color: "#475569", background: "none", border: "none", cursor: "pointer" }} onClick={onClose}>
          Mark all read
        </button>
      </div>
    </div>
  );
}

export default function App() {
  const [page, setPage] = useState<Page>("dashboard");
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [showNotifs, setShowNotifs] = useState(false);

  const unread = notifications.filter((n) => !n.read).length;

  const navigate = (p: string) => {
    setPage(p as Page);
    setMobileOpen(false);
  };

  return (
    <div className="flex h-screen overflow-hidden" style={{ background: "#07090f" }}>
      {/* Mobile overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-30 lg:hidden"
          style={{ background: "rgba(0,0,0,0.6)", backdropFilter: "blur(4px)" }}
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Sidebar — desktop: always shown, mobile: drawer */}
      <div
        className={`
          fixed lg:static z-40 h-full flex-shrink-0
          transition-transform duration-300 ease-in-out
          ${mobileOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}
        `}
      >
        <Sidebar
          current={page}
          onChange={navigate}
          collapsed={sidebarCollapsed}
          onToggle={() => setSidebarCollapsed((v) => !v)}
        />
      </div>

      {/* Main */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Topbar */}
        <header
          className="flex items-center justify-between px-5 py-3 flex-shrink-0"
          style={{
            background: "rgba(7,9,15,0.85)",
            backdropFilter: "blur(12px)",
            borderBottom: "1px solid rgba(255,255,255,0.06)",
            position: "sticky", top: 0, zIndex: 20,
          }}
        >
          <div className="flex items-center gap-3">
            {/* Mobile hamburger */}
            <button
              className="lg:hidden p-1.5 rounded-lg transition-colors"
              style={{ background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.08)", color: "#64748b", cursor: "pointer" }}
              onClick={() => setMobileOpen(true)}
              aria-label="Open menu"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="3" y1="6" x2="21" y2="6"/>
                <line x1="3" y1="12" x2="21" y2="12"/>
                <line x1="3" y1="18" x2="21" y2="18"/>
              </svg>
            </button>
            <h2 className="text-sm font-semibold" style={{ color: "#e2e8f0" }}>{PAGE_TITLES[page]}</h2>
          </div>

          <div className="flex items-center gap-2">
            {/* Demo badge */}
            <span
              className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium"
              style={{ background: "rgba(251,191,36,0.1)", border: "1px solid rgba(251,191,36,0.2)", color: "#fbbf24" }}
            >
              <span style={{ width: 5, height: 5, borderRadius: "50%", background: "#fbbf24", display: "inline-block" }} />
              Demo Mode
            </span>

            {/* Notifications */}
            <div className="relative">
              <button
                className="p-2 rounded-lg transition-colors relative"
                style={{
                  background: showNotifs ? "rgba(129,140,248,0.12)" : "rgba(255,255,255,0.04)",
                  border: `1px solid ${showNotifs ? "rgba(129,140,248,0.3)" : "rgba(255,255,255,0.08)"}`,
                  color: "#64748b", cursor: "pointer",
                }}
                onClick={() => setShowNotifs((v) => !v)}
                aria-label="Notifications"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75">
                  <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
                  <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
                </svg>
                {unread > 0 && (
                  <span
                    style={{
                      position: "absolute", top: 4, right: 4,
                      width: 7, height: 7, borderRadius: "50%",
                      background: "#818cf8",
                      boxShadow: "0 0 6px rgba(129,140,248,0.6)",
                    }}
                  />
                )}
              </button>
              {showNotifs && (
                <>
                  <div className="fixed inset-0 z-40" onClick={() => setShowNotifs(false)} />
                  <div className="relative z-50">
                    <NotificationPanel onClose={() => setShowNotifs(false)} />
                  </div>
                </>
              )}
            </div>

            {/* Avatar */}
            <div
              className="flex items-center justify-center rounded-full text-xs font-bold cursor-pointer"
              style={{
                width: 32, height: 32,
                background: "linear-gradient(135deg, #818cf8, #34d399)",
                color: "#07090f",
                flexShrink: 0,
              }}
              onClick={() => setPage("settings")}
              title="Settings"
            >
              AS
            </div>
          </div>
        </header>

        {/* Page content */}
        <main
          key={page}
          className="flex-1 overflow-y-auto"
          style={{ background: "#07090f" }}
        >
          {page === "dashboard"  && <Dashboard onNavigate={navigate} />}
          {page === "interview"  && <Interview />}
          {page === "learning"   && <Learning />}
          {page === "progress"   && <Progress />}
          {page === "history"    && <History />}
          {page === "settings"   && <Settings />}
        </main>
      </div>
    </div>
  );
}
