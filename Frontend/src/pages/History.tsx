import { useState } from "react";
import { interviewHistory } from "../data/demo";

type FilterKey = "all" | "high" | "medium" | "low";

const scoreColor = (score: number) =>
  score >= 8 ? "#34d399" : score >= 6.5 ? "#818cf8" : "#fbbf24";

const levelColor: Record<string, string> = {
  Advanced: "#f472b6",
  Intermediate: "#818cf8",
  Beginner: "#34d399",
};

export default function History() {
  const [selected, setSelected] = useState<typeof interviewHistory[0] | null>(null);
  const [filter, setFilter] = useState<FilterKey>("all");
  const [topicFilter, setTopicFilter] = useState("All");

  const topics = ["All", ...Array.from(new Set(interviewHistory.map((i) => i.topic)))];

  const filtered = interviewHistory.filter((i) => {
    const topicOk = topicFilter === "All" || i.topic === topicFilter;
    const scoreOk =
      filter === "all" ? true : filter === "high" ? i.score >= 8 : filter === "medium" ? i.score >= 6.5 && i.score < 8 : i.score < 6.5;
    return topicOk && scoreOk;
  });

  if (selected) return (
    <div className="py-6 px-6 max-w-3xl mx-auto flex flex-col gap-6 anim-fade-up">
      <div className="flex items-center gap-4">
        <button className="btn-ghost text-sm" onClick={() => setSelected(null)}>← Back</button>
        <div>
          <p style={{ color: "#475569", fontSize: "0.72rem", textTransform: "uppercase", letterSpacing: "0.07em" }}>Interview Report · {selected.date}</p>
          <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.7rem", color: "#f1f5f9", margin: 0 }}>{selected.topic}</h1>
        </div>
      </div>

      {/* Score card */}
      <div className="card p-5 flex flex-wrap gap-6 items-center">
        <div>
          <p style={{ color: "#475569", fontSize: "0.7rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 4 }}>Score</p>
          <div className="flex items-baseline gap-1">
            <span style={{ fontFamily: "DM Mono, monospace", fontSize: "3rem", fontWeight: 700, color: scoreColor(selected.score), lineHeight: 1 }}>{selected.score}</span>
            <span style={{ fontFamily: "DM Mono, monospace", color: "#334155", fontSize: "1.2rem" }}>/10</span>
          </div>
        </div>
        <div className="w-px self-stretch" style={{ background: "rgba(255,255,255,0.06)" }} />
        {[
          { label: "Level", value: selected.level },
          { label: "Questions", value: selected.questions },
          { label: "Duration", value: selected.duration },
          { label: "Date", value: selected.date },
        ].map((s) => (
          <div key={s.label}>
            <p style={{ color: "#475569", fontSize: "0.68rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 4 }}>{s.label}</p>
            <p style={{ color: "#e2e8f0", fontWeight: 600, fontSize: "0.9rem", margin: 0 }}>{s.value}</p>
          </div>
        ))}
      </div>

      {/* Question breakdown */}
      <div className="card p-5">
        <h3 style={{ color: "#94a3b8", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 16 }}>Question Breakdown</h3>
        <div className="flex flex-col gap-3">
          {selected.questions_detail.map((q, i) => (
            <div key={i} className="flex items-start gap-3">
              <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.7rem", color: "#334155", flexShrink: 0, width: 22, paddingTop: 2 }}>Q{i + 1}</span>
              <p style={{ color: "#64748b", fontSize: "0.82rem", flex: 1, margin: 0, lineHeight: 1.4 }}>{q.q}</p>
              <div className="flex items-center gap-2 flex-shrink-0">
                <span className="chip" style={{ fontSize: "0.62rem" }}>{q.difficulty}</span>
                <span style={{ fontFamily: "DM Mono, monospace", fontWeight: 700, fontSize: "0.85rem", color: scoreColor(q.score / 10 * 10), minWidth: 36, textAlign: "right" }}>
                  {q.score}/10
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Strengths + Gaps */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="card p-5">
          <h3 style={{ color: "#34d399", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12 }}>✓ Strengths</h3>
          <ul className="flex flex-col gap-2">
            {selected.strengths.map((s) => (
              <li key={s} className="flex items-start gap-2">
                <div style={{ width: 5, height: 5, borderRadius: "50%", background: "#34d399", marginTop: 7, flexShrink: 0 }} />
                <span style={{ color: "#94a3b8", fontSize: "0.85rem" }}>{s}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="card p-5">
          <h3 style={{ color: "#fb7185", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12 }}>↑ Areas to Improve</h3>
          <ul className="flex flex-col gap-2">
            {selected.gaps.map((g) => (
              <li key={g} className="flex items-start gap-2">
                <div style={{ width: 5, height: 5, borderRadius: "50%", background: "#fb7185", marginTop: 7, flexShrink: 0 }} />
                <span style={{ color: "#94a3b8", fontSize: "0.85rem" }}>{g}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* AI Suggestion */}
      <div className="rounded-xl p-5" style={{ background: "rgba(129,140,248,0.07)", border: "1px solid rgba(129,140,248,0.18)" }}>
        <h3 style={{ color: "#818cf8", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 10 }}>🤖 AI Recommendation</h3>
        <p style={{ color: "#94a3b8", fontSize: "0.88rem", lineHeight: 1.6, margin: 0 }}>{selected.aiSuggestion}</p>
        <div className="flex flex-wrap gap-2 mt-4">
          {selected.tags.map((tag) => <span key={tag} className="chip">{tag}</span>)}
        </div>
      </div>
    </div>
  );

  return (
    <div className="py-6 px-6 max-w-[1200px] mx-auto flex flex-col gap-6">
      <div className="anim-fade-up">
        <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.9rem", color: "#f1f5f9", margin: 0 }}>Interview History</h1>
        <p style={{ color: "#64748b", marginTop: 6, fontSize: "0.9rem" }}>
          {interviewHistory.length} interviews completed · click any to view full report
        </p>
      </div>

      {/* Filters */}
      <div className="anim-fade-up delay-50 flex flex-wrap gap-3 items-center">
        <div className="flex gap-2 flex-wrap">
          {(["all", "high", "medium", "low"] as FilterKey[]).map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className="px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
              style={{
                background: filter === f ? "rgba(129,140,248,0.15)" : "rgba(255,255,255,0.04)",
                border: `1px solid ${filter === f ? "rgba(129,140,248,0.4)" : "rgba(255,255,255,0.08)"}`,
                color: filter === f ? "#818cf8" : "#64748b",
                cursor: "pointer",
                fontFamily: "DM Sans, sans-serif",
              }}
            >
              {f === "all" ? "All Scores" : f === "high" ? "High (≥8)" : f === "medium" ? "Mid (6.5–8)" : "Low (<6.5)"}
            </button>
          ))}
        </div>
        <div className="w-px self-stretch" style={{ background: "rgba(255,255,255,0.06)" }} />
        <div className="flex gap-2 flex-wrap">
          {topics.map((t) => (
            <button
              key={t}
              onClick={() => setTopicFilter(t)}
              className="px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
              style={{
                background: topicFilter === t ? "rgba(52,211,153,0.12)" : "rgba(255,255,255,0.04)",
                border: `1px solid ${topicFilter === t ? "rgba(52,211,153,0.3)" : "rgba(255,255,255,0.08)"}`,
                color: topicFilter === t ? "#34d399" : "#64748b",
                cursor: "pointer",
                fontFamily: "DM Sans, sans-serif",
              }}
            >
              {t}
            </button>
          ))}
        </div>
      </div>

      {/* History list */}
      <div className="anim-fade-up delay-100 flex flex-col gap-3">
        {filtered.length === 0 && (
          <div className="card p-10 text-center">
            <p style={{ color: "#334155" }}>No interviews match the current filters.</p>
          </div>
        )}
        {filtered.map((interview) => (
          <div
            key={interview.id}
            className="card p-5 cursor-pointer hover:border-white/12 transition-all hover:-translate-y-0.5 flex items-center gap-5"
            onClick={() => setSelected(interview)}
          >
            {/* Score circle */}
            <div
              className="flex items-center justify-center rounded-xl flex-shrink-0"
              style={{
                width: 56, height: 56,
                background: `${scoreColor(interview.score)}14`,
                border: `1.5px solid ${scoreColor(interview.score)}30`,
              }}
            >
              <span style={{ fontFamily: "DM Mono, monospace", fontSize: "1.1rem", fontWeight: 700, color: scoreColor(interview.score) }}>
                {interview.score}
              </span>
            </div>

            {/* Info */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 flex-wrap mb-1">
                <h3 className="font-semibold text-sm" style={{ color: "#e2e8f0" }}>{interview.topic}</h3>
                <span style={{ color: levelColor[interview.level] || "#818cf8", fontSize: "0.72rem", fontWeight: 600 }}>
                  {interview.level}
                </span>
              </div>
              <div className="flex flex-wrap gap-3 text-xs" style={{ color: "#475569" }}>
                <span>{interview.questions} questions</span>
                <span>·</span>
                <span>{interview.duration}</span>
                <span>·</span>
                <span>{interview.date}</span>
              </div>
              <div className="flex flex-wrap gap-1.5 mt-2">
                {interview.tags.slice(0, 3).map((t) => <span key={t} className="chip" style={{ fontSize: "0.62rem" }}>{t}</span>)}
              </div>
            </div>

            {/* Arrow */}
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#334155" strokeWidth="2" className="flex-shrink-0">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </div>
        ))}
      </div>
    </div>
  );
}
