import React from "react";
import { currentUser, notifications } from "../data/demo";

type Page = "dashboard" | "interview" | "learning" | "progress" | "history" | "settings";

const navItems: { id: Page; label: string; icon: React.ReactNode }[] = [
  {
    id: "dashboard",
    label: "Dashboard",
    icon: (
      <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.75" viewBox="0 0 24 24">
        <rect x="3" y="3" width="7" height="7" rx="1.5"/>
        <rect x="14" y="3" width="7" height="7" rx="1.5"/>
        <rect x="3" y="14" width="7" height="7" rx="1.5"/>
        <rect x="14" y="14" width="7" height="7" rx="1.5"/>
      </svg>
    ),
  },
  {
    id: "interview",
    label: "AI Interview",
    icon: (
      <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.75" viewBox="0 0 24 24">
        <path d="M12 2a5 5 0 0 1 5 5v3a5 5 0 0 1-10 0V7a5 5 0 0 1 5-5z"/>
        <path d="M19 11a7 7 0 0 1-14 0"/>
        <line x1="12" y1="19" x2="12" y2="22"/>
        <line x1="8" y1="22" x2="16" y2="22"/>
      </svg>
    ),
  },
  {
    id: "learning",
    label: "Learning",
    icon: (
      <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.75" viewBox="0 0 24 24">
        <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
        <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
      </svg>
    ),
  },
  {
    id: "progress",
    label: "Progress",
    icon: (
      <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.75" viewBox="0 0 24 24">
        <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
      </svg>
    ),
  },
  {
    id: "history",
    label: "Interview History",
    icon: (
      <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.75" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10"/>
        <polyline points="12 6 12 12 16 14"/>
      </svg>
    ),
  },
  {
    id: "settings",
    label: "Settings",
    icon: (
      <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.75" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="3"/>
        <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
      </svg>
    ),
  },
];

interface SidebarProps {
  current: Page;
  onChange: (page: Page) => void;
  collapsed: boolean;
  onToggle: () => void;
}

export default function Sidebar({ current, onChange, collapsed, onToggle }: SidebarProps) {
  const unread = notifications.filter((n) => !n.read).length;

  return (
    <aside
      className={`flex flex-col h-full transition-all duration-300 ease-in-out flex-shrink-0 ${
        collapsed ? "w-[60px]" : "w-[220px]"
      }`}
      style={{ background: "#0c1120", borderRight: "1px solid rgba(255,255,255,0.06)" }}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 py-5" style={{ borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
        <div
          className="flex items-center justify-center flex-shrink-0 rounded-xl"
          style={{
            width: 34, height: 34,
            background: "linear-gradient(135deg, #818cf8, #a78bfa)",
            boxShadow: "0 0 16px rgba(129,140,248,0.4)",
          }}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
            <path d="M12 2a5 5 0 0 1 5 5v3a5 5 0 0 1-10 0V7a5 5 0 0 1 5-5z"/>
            <path d="M19 11a7 7 0 0 1-14 0" stroke="white" strokeWidth="2" fill="none"/>
          </svg>
        </div>
        {!collapsed && (
          <div className="flex flex-col min-w-0">
            <span style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.05rem", color: "#f1f5f9", lineHeight: 1.2 }}>
              VoiceBench
            </span>
            <span style={{ fontSize: "0.65rem", color: "#475569", letterSpacing: "0.08em", textTransform: "uppercase" }}>
              AI Interview
            </span>
          </div>
        )}
        <button
          onClick={onToggle}
          className="ml-auto flex-shrink-0 rounded-md p-1 transition-colors"
          style={{ color: "#475569", background: "transparent", border: "none", cursor: "pointer" }}
          aria-label="Toggle sidebar"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            {collapsed ? <polyline points="9 18 15 12 9 6"/> : <polyline points="15 18 9 12 15 6"/>}
          </svg>
        </button>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-2 py-4 flex flex-col gap-1 overflow-y-auto">
        {navItems.map((item) => (
          <button
            key={item.id}
            onClick={() => onChange(item.id)}
            className={`nav-link w-full text-left ${current === item.id ? "active" : ""} ${collapsed ? "justify-center" : ""}`}
            title={collapsed ? item.label : undefined}
          >
            <span className="flex-shrink-0" style={{ opacity: current === item.id ? 1 : 0.7 }}>
              {item.icon}
            </span>
            {!collapsed && <span>{item.label}</span>}
            {!collapsed && item.id === "history" && unread > 0 && (
              <span
                className="ml-auto text-xs font-semibold rounded-full px-1.5 py-0.5"
                style={{ background: "rgba(129,140,248,0.2)", color: "#818cf8", fontSize: "0.65rem" }}
              >
                {unread}
              </span>
            )}
          </button>
        ))}
      </nav>

      {/* User profile */}
      <div
        className="px-3 py-4"
        style={{ borderTop: "1px solid rgba(255,255,255,0.06)" }}
      >
        <div className={`flex items-center gap-3 ${collapsed ? "justify-center" : ""}`}>
          <div
            className="flex items-center justify-center flex-shrink-0 rounded-full text-xs font-semibold"
            style={{
              width: 32, height: 32,
              background: "linear-gradient(135deg, #818cf8, #34d399)",
              color: "#07090f",
            }}
          >
            {currentUser.avatar}
          </div>
          {!collapsed && (
            <div className="min-w-0 flex-1">
              <p className="text-sm font-medium truncate" style={{ color: "#e2e8f0" }}>
                {currentUser.name}
              </p>
              <p className="text-xs truncate" style={{ color: "#475569" }}>
                {currentUser.careerGoal}
              </p>
            </div>
          )}
        </div>
      </div>
    </aside>
  );
}
