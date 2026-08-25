import { useState } from "react";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from "recharts";
import {
  currentUser, metrics, learningActivity, courses, recommendedCourse,
  todaysTasks, roadmaps,
} from "../data/demo";

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload?.length) {
    return (
      <div className="glass rounded-lg px-3 py-2" style={{ fontSize: "0.78rem" }}>
        <p style={{ color: "#94a3b8", marginBottom: 2 }}>{label}</p>
        <p style={{ color: "#818cf8", fontWeight: 600 }}>{payload[0].value} min</p>
      </div>
    );
  }
  return null;
};

export default function Dashboard({ onNavigate }: { onNavigate: (p: string) => void }) {
  const [tasks, setTasks] = useState(todaysTasks);
  const roadmap = roadmaps[currentUser.careerGoal] ?? roadmaps["Data Scientist"];
  const doneCount = tasks.filter((t) => t.done).length;
  const roadmapProgress = Math.round(
    (roadmap.filter((r) => r.status === "done").length / roadmap.length) * 100
  );

  const toggleTask = (id: string) => {
    setTasks((prev) => prev.map((t) => (t.id === id ? { ...t, done: !t.done } : t)));
  };

  const statusIcon = (status: string) => {
    if (status === "done") return (
      <div className="flex items-center justify-center rounded-full" style={{ width: 28, height: 28, background: "rgba(52,211,153,0.15)", border: "1.5px solid rgba(52,211,153,0.4)", flexShrink: 0 }}>
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#34d399" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>
      </div>
    );
    if (status === "active") return (
      <div className="flex items-center justify-center rounded-full" style={{ width: 28, height: 28, background: "rgba(129,140,248,0.15)", border: "1.5px solid rgba(129,140,248,0.5)", flexShrink: 0 }}>
        <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#818cf8" }} />
      </div>
    );
    if (status === "next") return (
      <div className="flex items-center justify-center rounded-full" style={{ width: 28, height: 28, background: "rgba(251,191,36,0.12)", border: "1.5px solid rgba(251,191,36,0.4)", flexShrink: 0 }}>
        <svg width="11" height="11" viewBox="0 0 24 24" fill="#fbbf24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
      </div>
    );
    return (
      <div className="flex items-center justify-center rounded-full" style={{ width: 28, height: 28, background: "rgba(255,255,255,0.04)", border: "1.5px solid rgba(255,255,255,0.1)", flexShrink: 0 }}>
        <div style={{ width: 6, height: 6, borderRadius: "50%", background: "rgba(255,255,255,0.2)" }} />
      </div>
    );
  };

  return (
    <div className="flex flex-col gap-6 py-6 px-6 max-w-[1400px] mx-auto">
      {/* ── Welcome ── */}
      <div className="anim-fade-up flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.9rem", color: "#f1f5f9", lineHeight: 1.2, margin: 0 }}>
            Welcome back, {currentUser.name.split(" ")[0]} 👋
          </h1>
          <p style={{ color: "#64748b", marginTop: 6, fontSize: "0.9rem" }}>
            Continue building your skills and prepare for your next interview.
          </p>
        </div>
        <button
          className="btn-primary btn-primary-lg flex items-center gap-2"
          onClick={() => onNavigate("interview")}
          style={{ alignSelf: "flex-start" }}
        >
          <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <path d="M12 2a5 5 0 0 1 5 5v3a5 5 0 0 1-10 0V7a5 5 0 0 1 5-5z"/>
            <path d="M19 11a7 7 0 0 1-14 0"/>
            <line x1="12" y1="19" x2="12" y2="22"/>
          </svg>
          Start AI Interview
        </button>
      </div>

      {/* ── Core loop banner ── */}
      <div
        className="anim-fade-up delay-50 rounded-xl px-5 py-4 flex flex-wrap items-center justify-between gap-3"
        style={{ background: "linear-gradient(135deg, rgba(129,140,248,0.08) 0%, rgba(52,211,153,0.06) 100%)", border: "1px solid rgba(129,140,248,0.15)" }}
      >
        <p style={{ color: "#94a3b8", fontSize: "0.78rem", fontWeight: 500, letterSpacing: "0.04em" }}>
          YOUR LEARNING LOOP
        </p>
        <div className="flex flex-wrap items-center gap-2">
          {["Assess", "Analyze", "Recommend", "Learn", "Reassess"].map((step, i, arr) => (
            <div key={step} className="flex items-center gap-2">
              <span
                className="px-3 py-1 rounded-full text-xs font-semibold"
                style={{
                  background: i === 0 ? "rgba(129,140,248,0.2)" : i === 4 ? "rgba(52,211,153,0.15)" : "rgba(255,255,255,0.06)",
                  color: i === 0 ? "#818cf8" : i === 4 ? "#34d399" : "#94a3b8",
                  border: `1px solid ${i === 0 ? "rgba(129,140,248,0.3)" : i === 4 ? "rgba(52,211,153,0.25)" : "rgba(255,255,255,0.08)"}`,
                }}
              >
                {step}
              </span>
              {i < arr.length - 1 && (
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#334155" strokeWidth="2"><polyline points="9 18 15 12 9 6"/></svg>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* ── Metrics ── */}
      <div className="anim-fade-up delay-100 grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Interviews", value: metrics.interviews, icon: "🎙", suffix: "", color: "#818cf8" },
          { label: "Average Score", value: metrics.averageScore, icon: "📊", suffix: "%", color: "#34d399" },
          { label: "Current Level", value: metrics.currentLevel, icon: "⚡", suffix: "", color: "#fbbf24" },
          { label: "Learning Streak", value: metrics.streak, icon: "🔥", suffix: " Days", color: "#f472b6" },
        ].map((m) => (
          <div key={m.label} className="card p-5 flex flex-col gap-2 hover:border-white/10 transition-colors">
            <div className="flex items-center justify-between">
              <span style={{ color: "#475569", fontSize: "0.78rem", fontWeight: 500, textTransform: "uppercase", letterSpacing: "0.05em" }}>
                {m.label}
              </span>
              <span style={{ fontSize: "1.2rem" }}>{m.icon}</span>
            </div>
            <p style={{ fontFamily: "DM Mono, monospace", fontSize: typeof m.value === "number" ? "2rem" : "1.35rem", fontWeight: 600, color: m.color, margin: 0, lineHeight: 1 }}>
              {m.value}{m.suffix}
            </p>
          </div>
        ))}
      </div>

      {/* ── Main grid ── */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* Left col: chart + courses */}
        <div className="xl:col-span-2 flex flex-col gap-6">
          {/* Learning Consistency */}
          <div className="anim-fade-up delay-150 card p-5">
            <div className="flex items-center justify-between mb-5">
              <div>
                <h2 className="text-base font-semibold" style={{ color: "#e2e8f0", margin: 0 }}>Learning Consistency</h2>
                <p style={{ color: "#475569", fontSize: "0.8rem", marginTop: 2 }}>Last 7 days</p>
              </div>
              <div
                className="flex items-center gap-2 px-3 py-1.5 rounded-full"
                style={{ background: "rgba(251,191,36,0.1)", border: "1px solid rgba(251,191,36,0.2)" }}
              >
                <span style={{ fontSize: "0.85rem" }}>🔥</span>
                <span style={{ color: "#fbbf24", fontSize: "0.8rem", fontWeight: 600 }}>5 Day Streak</span>
              </div>
            </div>
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={learningActivity} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="day" tick={{ fill: "#475569", fontSize: 11, fontFamily: "DM Mono, monospace" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: "#475569", fontSize: 11, fontFamily: "DM Mono, monospace" }} axisLine={false} tickLine={false} />
                <Tooltip content={<CustomTooltip />} cursor={{ stroke: "rgba(129,140,248,0.15)", strokeWidth: 1 }} />
                <Line
                  type="monotone"
                  dataKey="minutes"
                  stroke="#818cf8"
                  strokeWidth={2.5}
                  dot={{ fill: "#818cf8", r: 4, strokeWidth: 0 }}
                  activeDot={{ r: 6, fill: "#818cf8", stroke: "rgba(129,140,248,0.3)", strokeWidth: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Continue Learning */}
          <div className="anim-fade-up delay-200">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-semibold" style={{ color: "#e2e8f0", margin: 0 }}>Continue Learning</h2>
              <button className="btn-ghost text-xs" onClick={() => onNavigate("learning")}>View all →</button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {courses.filter((c) => c.progress < 100).slice(0, 2).map((course) => (
                <div key={course.id} className="card p-5 flex flex-col gap-3 hover:border-white/12 transition-colors group">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="chip text-xs mb-2 inline-block">{course.category}</span>
                      <h3 className="font-semibold text-sm" style={{ color: "#e2e8f0", margin: 0 }}>{course.title}</h3>
                    </div>
                    <span style={{ fontFamily: "DM Mono, monospace", fontSize: "1.1rem", fontWeight: 600, color: "#818cf8", flexShrink: 0 }}>
                      {course.progress}%
                    </span>
                  </div>
                  <div>
                    <div className="progress-track">
                      <div className="progress-fill" style={{ width: `${course.progress}%` }} />
                    </div>
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <p style={{ color: "#475569", fontSize: "0.72rem" }}>Current module</p>
                      <p style={{ color: "#94a3b8", fontSize: "0.8rem", fontWeight: 500 }}>{course.currentModule}</p>
                    </div>
                    <button
                      className="btn-secondary text-xs"
                      onClick={() => onNavigate("learning")}
                    >
                      Continue →
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* AI Recommendation */}
          <div
            className="anim-fade-up delay-250 rounded-xl p-5"
            style={{ background: "linear-gradient(135deg, rgba(129,140,248,0.1) 0%, rgba(167,139,250,0.06) 100%)", border: "1px solid rgba(129,140,248,0.2)" }}
          >
            <div className="flex items-center gap-2 mb-3">
              <span style={{ fontSize: "1.1rem" }}>✨</span>
              <h2 className="text-sm font-semibold" style={{ color: "#818cf8", margin: 0, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Recommended For You
              </h2>
            </div>
            <div className="flex flex-col sm:flex-row sm:items-center gap-4">
              <div className="flex-1">
                <h3 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.25rem", color: "#f1f5f9", margin: 0 }}>
                  {recommendedCourse.title}
                </h3>
                <p style={{ color: "#64748b", fontSize: "0.8rem", marginTop: 4 }}>{recommendedCourse.whyText}</p>
                <div className="flex flex-wrap gap-2 mt-3">
                  {recommendedCourse.reasons.slice(0, 3).map((r) => (
                    <span key={r} className="chip-emerald chip text-xs">{r}</span>
                  ))}
                </div>
              </div>
              <div className="flex gap-2 flex-shrink-0">
                <button className="btn-primary" onClick={() => onNavigate("learning")}>Start Course</button>
                <button className="btn-secondary" onClick={() => onNavigate("learning")}>View</button>
              </div>
            </div>
          </div>
        </div>

        {/* Right col: tasks + roadmap */}
        <div className="flex flex-col gap-6">
          {/* Today's Tasks */}
          <div className="anim-fade-up delay-150 card p-5">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-semibold" style={{ color: "#e2e8f0", margin: 0 }}>Today's Tasks</h2>
              <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.78rem", color: "#818cf8", fontWeight: 600 }}>
                {doneCount} / {tasks.length}
              </span>
            </div>
            <div className="flex flex-col gap-3">
              {tasks.map((task) => (
                <label key={task.id} className="flex items-center gap-3 cursor-pointer group">
                  <input
                    type="checkbox"
                    className="checkbox"
                    checked={task.done}
                    onChange={() => toggleTask(task.id)}
                  />
                  <span
                    style={{
                      color: task.done ? "#475569" : "#94a3b8",
                      textDecoration: task.done ? "line-through" : "none",
                      fontSize: "0.86rem",
                      transition: "color 0.15s",
                    }}
                  >
                    {task.text}
                  </span>
                </label>
              ))}
            </div>
            <div className="mt-4">
              <div className="progress-track">
                <div className="progress-fill" style={{ width: `${(doneCount / tasks.length) * 100}%`, background: "#34d399" }} />
              </div>
            </div>
          </div>

          {/* Career Roadmap */}
          <div className="anim-fade-up delay-200 card p-5 flex flex-col gap-4">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-semibold" style={{ color: "#e2e8f0", margin: 0 }}>Career Roadmap</h2>
                <p style={{ color: "#475569", fontSize: "0.78rem", marginTop: 2 }}>Goal: {currentUser.careerGoal}</p>
              </div>
              <div
                className="flex flex-col items-center"
                style={{ fontFamily: "DM Mono, monospace", fontSize: "1rem", fontWeight: 600, color: "#818cf8" }}
              >
                {roadmapProgress}%
                <span style={{ fontSize: "0.65rem", color: "#475569", fontFamily: "DM Sans, sans-serif", fontWeight: 400 }}>done</span>
              </div>
            </div>

            {/* Progress */}
            <div className="progress-track">
              <div className="progress-fill" style={{ width: `${roadmapProgress}%` }} />
            </div>

            {/* Nodes */}
            <div className="flex flex-col gap-0 mt-1">
              {roadmap.map((node, i) => (
                <div key={node.skill}>
                  <div className="flex items-center gap-3 py-2">
                    {/* Icon */}
                    {node.status === "done" && (
                      <div className="flex items-center justify-center rounded-full flex-shrink-0" style={{ width: 24, height: 24, background: "rgba(52,211,153,0.15)", border: "1.5px solid rgba(52,211,153,0.4)" }}>
                        <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="#34d399" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>
                      </div>
                    )}
                    {node.status === "active" && (
                      <div className="flex items-center justify-center rounded-full flex-shrink-0" style={{ width: 24, height: 24, background: "rgba(129,140,248,0.15)", border: "1.5px solid #818cf8", boxShadow: "0 0 8px rgba(129,140,248,0.3)" }}>
                        <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#818cf8" }} />
                      </div>
                    )}
                    {node.status === "next" && (
                      <div className="flex items-center justify-center rounded-full flex-shrink-0" style={{ width: 24, height: 24, background: "rgba(251,191,36,0.12)", border: "1.5px solid rgba(251,191,36,0.4)" }}>
                        <svg width="10" height="10" viewBox="0 0 24 24" fill="#fbbf24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                      </div>
                    )}
                    {node.status === "upcoming" && (
                      <div className="flex items-center justify-center rounded-full flex-shrink-0" style={{ width: 24, height: 24, background: "rgba(255,255,255,0.04)", border: "1.5px solid rgba(255,255,255,0.1)" }}>
                        <div style={{ width: 6, height: 6, borderRadius: "50%", background: "rgba(255,255,255,0.2)" }} />
                      </div>
                    )}

                    {/* Label */}
                    <div className="flex-1 min-w-0">
                      <span
                        style={{
                          fontSize: "0.85rem",
                          fontWeight: node.status === "active" || node.status === "next" ? 600 : 400,
                          color: node.status === "done" ? "#475569" : node.status === "active" ? "#e2e8f0" : node.status === "next" ? "#fbbf24" : "#334155",
                        }}
                      >
                        {node.skill}
                      </span>
                      {node.status === "active" && node.progress && (
                        <span style={{ marginLeft: 8, fontFamily: "DM Mono, monospace", fontSize: "0.72rem", color: "#818cf8" }}>
                          {node.progress}%
                        </span>
                      )}
                    </div>

                    {/* Status badge */}
                    {node.status === "done" && <span className="chip-emerald chip" style={{ fontSize: "0.62rem" }}>Done</span>}
                    {node.status === "active" && <span className="chip" style={{ fontSize: "0.62rem" }}>Active</span>}
                    {node.status === "next" && <span className="chip-amber chip" style={{ fontSize: "0.62rem" }}>Next</span>}
                  </div>

                  {/* Connector line */}
                  {i < roadmap.length - 1 && (
                    <div
                      style={{
                        width: 1.5,
                        height: 8,
                        marginLeft: 11,
                        background: node.status === "done"
                          ? "linear-gradient(180deg, rgba(52,211,153,0.4), rgba(52,211,153,0.1))"
                          : "rgba(255,255,255,0.06)",
                      }}
                    />
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* AI Mentor tip */}
          <div
            className="anim-fade-up delay-300 rounded-xl p-4"
            style={{ background: "rgba(17,24,39,0.8)", border: "1px solid rgba(255,255,255,0.07)" }}
          >
            <div className="flex items-center gap-2 mb-2">
              <span style={{ fontSize: "1rem" }}>🤖</span>
              <span style={{ color: "#818cf8", fontSize: "0.72rem", fontWeight: 600, textTransform: "uppercase", letterSpacing: "0.06em" }}>VoiceBench AI</span>
            </div>
            <p style={{ color: "#64748b", fontSize: "0.82rem", lineHeight: 1.5, margin: 0 }}>
              Your Machine Learning score improved by <span style={{ color: "#34d399", fontWeight: 600 }}>12%</span> this month. You've completed Statistics prerequisites — ready for ML Fundamentals?
            </p>
            <button className="btn-secondary mt-3" style={{ fontSize: "0.75rem", padding: "5px 12px" }} onClick={() => onNavigate("learning")}>
              Start ML Fundamentals →
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
