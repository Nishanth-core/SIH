import { useState, useEffect, useRef } from "react";
import AIAvatar from "../components/AIAvatar";
import { interviewTopics, interviewHistory } from "../data/demo";

type Stage = "setup" | "live" | "complete" | "report";
type AvatarState = "idle" | "speaking" | "listening" | "thinking";
type Difficulty = "Adaptive" | "Beginner" | "Intermediate" | "Advanced";
type InterviewType = "Technical Interview" | "Conceptual Assessment" | "Practical Interview" | "Career Preparation";

const LIVE_QUESTIONS = [
  "Explain the difference between supervised and unsupervised learning and give one practical example of each.",
  "What is the bias-variance tradeoff and why does it matter in model selection?",
  "Describe gradient descent and how learning rate affects convergence.",
  "When would you prefer precision over recall? Give a real-world example.",
  "Explain cross-validation and why it is used instead of a single train/test split.",
];

const DIFFICULTY_LEVELS: Difficulty[] = ["Adaptive", "Beginner", "Intermediate", "Advanced"];
const INTERVIEW_TYPES: InterviewType[] = ["Technical Interview", "Conceptual Assessment", "Practical Interview", "Career Preparation"];
const DURATIONS = ["5 minutes", "10 minutes", "15 minutes", "Custom"];

const difficultyColor: Record<string, string> = {
  Beginner: "#34d399",
  Intermediate: "#818cf8",
  Advanced: "#f472b6",
  Adaptive: "#fbbf24",
};

export default function Interview() {
  const [stage, setStage] = useState<Stage>("setup");

  // Setup state
  const [topic, setTopic] = useState("Machine Learning");
  const [difficulty, setDifficulty] = useState<Difficulty>("Adaptive");
  const [interviewType, setInterviewType] = useState<InterviewType>("Technical Interview");
  const [duration, setDuration] = useState("10 minutes");

  // Live state
  const [avatarState, setAvatarState] = useState<AvatarState>("idle");
  const [currentQ, setCurrentQ] = useState(0);
  const [elapsed, setElapsed] = useState(0);
  const [currentLevel, setCurrentLevel] = useState<"Beginner" | "Intermediate" | "Advanced">("Intermediate");
  const [prevLevel, setPrevLevel] = useState<string | null>(null);
  const [levelChanged, setLevelChanged] = useState(false);
  const [manualDiff, setManualDiff] = useState<string | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const sequenceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const demoReport = interviewHistory[0];

  const startInterview = () => {
    setStage("live");
    setCurrentQ(0);
    setElapsed(0);
    setAvatarState("speaking");
    setCurrentLevel("Intermediate");
    setPrevLevel(null);
    setLevelChanged(false);
  };

  // Timer
  useEffect(() => {
    if (stage !== "live") return;
    timerRef.current = setInterval(() => setElapsed((e) => e + 1), 1000);
    return () => { if (timerRef.current) clearInterval(timerRef.current); };
  }, [stage]);

  // Simulate conversation cycle: speaking → listening → thinking → next question
  useEffect(() => {
    if (stage !== "live") return;
    const cycle = () => {
      setAvatarState("speaking");
      sequenceRef.current = setTimeout(() => {
        setAvatarState("listening");
        sequenceRef.current = setTimeout(() => {
          setAvatarState("thinking");
          sequenceRef.current = setTimeout(() => {
            setCurrentQ((q) => {
              if (q + 1 >= LIVE_QUESTIONS.length) {
                setStage("complete");
                return q;
              }
              // Simulate adaptive level change
              if (q === 1) {
                setPrevLevel("Intermediate");
                setCurrentLevel("Advanced");
                setLevelChanged(true);
                setTimeout(() => setLevelChanged(false), 4000);
              }
              return q + 1;
            });
            setAvatarState("speaking");
          }, 3000);
        }, 6000);
      }, 4000);
    };
    cycle();
    return () => { if (sequenceRef.current) clearTimeout(sequenceRef.current); };
  }, [stage]); // eslint-disable-line

  const formatTime = (s: number) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;

  const stateLabel: Record<AvatarState, string> = {
    idle: "Ready to start",
    speaking: "🔊  AI is speaking...",
    listening: "🎙  Listening...",
    thinking: "🧠  Analyzing your answer...",
  };

  // ── SETUP ───────────────────────────────────────────────────────────────────
  if (stage === "setup") return (
    <div className="py-8 px-6 max-w-2xl mx-auto flex flex-col gap-6 anim-fade-up">
      <div>
        <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "2rem", color: "#f1f5f9", margin: 0 }}>
          AI Interview
        </h1>
        <p style={{ color: "#64748b", marginTop: 6, fontSize: "0.9rem" }}>
          Configure your adaptive voice interview session.
        </p>
      </div>

      <div className="card p-6 flex flex-col gap-6">
        {/* Topic */}
        <div>
          <label className="block text-sm font-medium mb-2" style={{ color: "#94a3b8" }}>Choose Topic</label>
          <div className="flex flex-wrap gap-2">
            {interviewTopics.map((t) => (
              <button
                key={t}
                onClick={() => setTopic(t)}
                className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
                style={{
                  background: topic === t ? "rgba(129,140,248,0.2)" : "rgba(255,255,255,0.04)",
                  border: `1.5px solid ${topic === t ? "#818cf8" : "rgba(255,255,255,0.08)"}`,
                  color: topic === t ? "#818cf8" : "#64748b",
                  cursor: "pointer",
                  fontFamily: "DM Sans, sans-serif",
                }}
              >
                {t}
              </button>
            ))}
          </div>
        </div>

        {/* Difficulty */}
        <div>
          <label className="block text-sm font-medium mb-2" style={{ color: "#94a3b8" }}>Difficulty</label>
          <div className="flex flex-wrap gap-2">
            {DIFFICULTY_LEVELS.map((d) => (
              <button
                key={d}
                onClick={() => setDifficulty(d)}
                className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all flex items-center gap-1.5"
                style={{
                  background: difficulty === d ? `${difficultyColor[d]}18` : "rgba(255,255,255,0.04)",
                  border: `1.5px solid ${difficulty === d ? difficultyColor[d] : "rgba(255,255,255,0.08)"}`,
                  color: difficulty === d ? difficultyColor[d] : "#64748b",
                  cursor: "pointer",
                  fontFamily: "DM Sans, sans-serif",
                }}
              >
                {d === "Adaptive" && <span>⭐</span>}
                {d}
              </button>
            ))}
          </div>
        </div>

        {/* Interview Type */}
        <div>
          <label className="block text-sm font-medium mb-2" style={{ color: "#94a3b8" }}>Interview Type</label>
          <div className="flex flex-wrap gap-2">
            {INTERVIEW_TYPES.map((t) => (
              <button
                key={t}
                onClick={() => setInterviewType(t)}
                className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
                style={{
                  background: interviewType === t ? "rgba(129,140,248,0.15)" : "rgba(255,255,255,0.04)",
                  border: `1.5px solid ${interviewType === t ? "rgba(129,140,248,0.5)" : "rgba(255,255,255,0.08)"}`,
                  color: interviewType === t ? "#a5b4fc" : "#64748b",
                  cursor: "pointer",
                  fontFamily: "DM Sans, sans-serif",
                }}
              >
                {t}
              </button>
            ))}
          </div>
        </div>

        {/* Duration */}
        <div>
          <label className="block text-sm font-medium mb-2" style={{ color: "#94a3b8" }}>Duration</label>
          <div className="flex flex-wrap gap-2">
            {DURATIONS.map((d) => (
              <button
                key={d}
                onClick={() => setDuration(d)}
                className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
                style={{
                  background: duration === d ? "rgba(129,140,248,0.15)" : "rgba(255,255,255,0.04)",
                  border: `1.5px solid ${duration === d ? "rgba(129,140,248,0.5)" : "rgba(255,255,255,0.08)"}`,
                  color: duration === d ? "#a5b4fc" : "#64748b",
                  cursor: "pointer",
                  fontFamily: "DM Sans, sans-serif",
                }}
              >
                {d}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Summary + Start */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex flex-wrap gap-2">
          <span className="chip">{topic}</span>
          <span className="chip-amber chip">{difficulty}</span>
          <span className="chip">{interviewType}</span>
          <span className="chip">{duration}</span>
        </div>
        <button className="btn-primary btn-primary-lg" onClick={startInterview}>
          <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <polygon points="5 3 19 12 5 21 5 3" fill="currentColor"/>
          </svg>
          Start Interview
        </button>
      </div>
    </div>
  );

  // ── LIVE ────────────────────────────────────────────────────────────────────
  if (stage === "live") return (
    <div className="min-h-full flex flex-col items-center py-8 px-6 gap-6 anim-fade-in">
      {/* Header */}
      <div className="w-full max-w-3xl flex items-center justify-between">
        <div>
          <p style={{ color: "#475569", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>
            {interviewType}
          </p>
          <h2 className="text-lg font-semibold" style={{ color: "#e2e8f0", margin: 0 }}>{topic}</h2>
        </div>
        <div className="flex items-center gap-4">
          {/* Timer */}
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg" style={{ background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.08)" }}>
            <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#34d399", boxShadow: "0 0 6px #34d399", animation: "orb-listen 1s ease-in-out infinite" }} />
            <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.9rem", color: "#94a3b8" }}>{formatTime(elapsed)}</span>
          </div>
          <button className="btn-ghost text-xs" onClick={() => setStage("complete")}>End Session</button>
        </div>
      </div>

      {/* Progress */}
      <div className="w-full max-w-3xl flex items-center gap-4">
        <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.8rem", color: "#475569", flexShrink: 0 }}>
          Q {currentQ + 1} / {LIVE_QUESTIONS.length}
        </span>
        <div className="flex-1 progress-track">
          <div className="progress-fill" style={{ width: `${((currentQ + 1) / LIVE_QUESTIONS.length) * 100}%` }} />
        </div>
        <span className="chip" style={{ fontSize: "0.7rem" }}>
          {difficulty === "Adaptive" ? currentLevel : difficulty}
        </span>
      </div>

      {/* Adaptive level change notification */}
      {levelChanged && (
        <div
          className="anim-fade-up rounded-xl px-4 py-3 flex items-center gap-3"
          style={{ background: "rgba(251,191,36,0.1)", border: "1px solid rgba(251,191,36,0.25)", width: "100%", maxWidth: 672 }}
        >
          <span>⚡</span>
          <div>
            <p style={{ color: "#fbbf24", fontSize: "0.82rem", fontWeight: 600, margin: 0 }}>
              Adaptive Level: {prevLevel} → {currentLevel} ↑
            </p>
            <p style={{ color: "#78716c", fontSize: "0.75rem", margin: 0 }}>Difficulty increased based on your performance.</p>
          </div>
        </div>
      )}

      {/* AI Avatar */}
      <AIAvatar state={avatarState} size="lg" />

      {/* State label */}
      <p style={{ color: "#94a3b8", fontSize: "0.9rem", fontWeight: 500, textAlign: "center" }}>
        {stateLabel[avatarState]}
      </p>

      {/* Question */}
      <div
        className="card p-6 w-full max-w-3xl"
        style={{ border: "1px solid rgba(129,140,248,0.2)", background: "rgba(17,24,39,0.9)" }}
      >
        <div className="flex items-center justify-between mb-4">
          <span style={{ color: "#475569", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            Question {currentQ + 1}
          </span>
          <span className="chip" style={{ fontSize: "0.68rem" }}>{currentLevel}</span>
        </div>
        <p style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.2rem", color: "#f1f5f9", lineHeight: 1.6, margin: 0 }}>
          {LIVE_QUESTIONS[currentQ]}
        </p>
      </div>

      {/* Manual difficulty controls */}
      <div className="flex flex-wrap items-center justify-center gap-2">
        <span style={{ color: "#334155", fontSize: "0.75rem" }}>Adjust difficulty:</span>
        {["Make it harder", "Keep current", "Make it easier"].map((opt) => (
          <button
            key={opt}
            onClick={() => setManualDiff(opt)}
            className="btn-ghost text-xs"
            style={{
              background: manualDiff === opt ? "rgba(129,140,248,0.1)" : undefined,
              borderColor: manualDiff === opt ? "rgba(129,140,248,0.3)" : undefined,
              color: manualDiff === opt ? "#818cf8" : undefined,
            }}
          >
            {opt}
          </button>
        ))}
      </div>
    </div>
  );

  // ── COMPLETE ─────────────────────────────────────────────────────────────────
  if (stage === "complete") return (
    <div className="py-8 px-6 max-w-2xl mx-auto flex flex-col items-center gap-6 anim-scale-in text-center">
      <div style={{ fontSize: "3rem" }}>🎉</div>
      <div>
        <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "2.2rem", color: "#f1f5f9", margin: 0 }}>
          Interview Complete
        </h1>
        <p style={{ color: "#64748b", marginTop: 6 }}>Here's how you performed</p>
      </div>

      {/* Score */}
      <div
        className="rounded-2xl p-8 w-full"
        style={{ background: "linear-gradient(135deg, rgba(129,140,248,0.12), rgba(52,211,153,0.06))", border: "1px solid rgba(129,140,248,0.2)" }}
      >
        <p style={{ color: "#64748b", fontSize: "0.8rem", textTransform: "uppercase", letterSpacing: "0.1em", marginBottom: 8 }}>Overall Score</p>
        <div className="flex items-end justify-center gap-1 mb-2">
          <span style={{ fontFamily: "DM Mono, monospace", fontSize: "5rem", fontWeight: 600, color: "#818cf8", lineHeight: 1 }}>
            {demoReport.score}
          </span>
          <span style={{ fontFamily: "DM Mono, monospace", fontSize: "2rem", color: "#334155", marginBottom: 8 }}>/ 10</span>
        </div>
        <span className="chip-emerald chip">Advanced</span>
      </div>

      {/* Quick stats */}
      <div className="grid grid-cols-3 gap-4 w-full">
        {[
          { label: "Questions", value: demoReport.questions },
          { label: "Strong Answers", value: demoReport.strengths.length },
          { label: "To Improve", value: demoReport.gaps.length },
        ].map((s) => (
          <div key={s.label} className="card p-4">
            <p style={{ fontFamily: "DM Mono, monospace", fontSize: "1.8rem", fontWeight: 600, color: "#e2e8f0", margin: 0 }}>{s.value}</p>
            <p style={{ color: "#475569", fontSize: "0.75rem", marginTop: 4 }}>{s.label}</p>
          </div>
        ))}
      </div>

      <div className="flex gap-3 flex-wrap justify-center">
        <button className="btn-primary btn-primary-lg" onClick={() => setStage("report")}>
          View Full Report
        </button>
        <button className="btn-secondary" onClick={() => setStage("setup")}>
          New Interview
        </button>
      </div>
    </div>
  );

  // ── REPORT ───────────────────────────────────────────────────────────────────
  return (
    <div className="py-8 px-6 max-w-3xl mx-auto flex flex-col gap-6 anim-fade-up">
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <p style={{ color: "#475569", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.07em" }}>Interview Report</p>
          <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.8rem", color: "#f1f5f9", margin: 0 }}>
            {demoReport.topic}
          </h1>
        </div>
        <button className="btn-ghost text-sm" onClick={() => setStage("setup")}>← New Interview</button>
      </div>

      {/* Overall */}
      <div className="card p-5 flex flex-wrap gap-6 items-center">
        <div className="flex flex-col">
          <span style={{ color: "#475569", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.06em" }}>Score</span>
          <span style={{ fontFamily: "DM Mono, monospace", fontSize: "3rem", fontWeight: 600, color: "#818cf8", lineHeight: 1.1 }}>{demoReport.score}</span>
          <span style={{ color: "#334155", fontFamily: "DM Mono, monospace" }}>/ 10</span>
        </div>
        <div className="w-px self-stretch" style={{ background: "rgba(255,255,255,0.06)" }} />
        {[
          { label: "Level", value: demoReport.level },
          { label: "Questions", value: demoReport.questions },
          { label: "Duration", value: demoReport.duration },
          { label: "Date", value: demoReport.date },
        ].map((s) => (
          <div key={s.label}>
            <p style={{ color: "#475569", fontSize: "0.7rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 4 }}>{s.label}</p>
            <p style={{ color: "#e2e8f0", fontWeight: 600, fontSize: "0.9rem", margin: 0 }}>{s.value}</p>
          </div>
        ))}
      </div>

      {/* Question breakdown */}
      <div className="card p-5">
        <h3 className="font-semibold text-sm mb-4" style={{ color: "#94a3b8", textTransform: "uppercase", letterSpacing: "0.06em" }}>
          Question Performance
        </h3>
        <div className="flex flex-col gap-3">
          {demoReport.questions_detail.map((q, i) => (
            <div key={i} className="flex items-center gap-4">
              <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.72rem", color: "#334155", flexShrink: 0, width: 24 }}>
                Q{i + 1}
              </span>
              <p style={{ color: "#64748b", fontSize: "0.82rem", flex: 1, margin: 0, lineHeight: 1.4 }}>{q.q}</p>
              <div className="flex items-center gap-2 flex-shrink-0">
                <span className="chip" style={{ fontSize: "0.62rem" }}>{q.difficulty}</span>
                <span style={{ fontFamily: "DM Mono, monospace", fontWeight: 600, fontSize: "0.85rem", color: q.score >= 8 ? "#34d399" : q.score >= 6 ? "#818cf8" : "#fb7185" }}>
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
          <h3 className="font-semibold text-sm mb-3" style={{ color: "#34d399", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            ✓ Your Strengths
          </h3>
          <ul className="flex flex-col gap-2">
            {demoReport.strengths.map((s) => (
              <li key={s} className="flex items-start gap-2">
                <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#34d399", marginTop: 6, flexShrink: 0 }} />
                <span style={{ color: "#94a3b8", fontSize: "0.85rem" }}>{s}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="card p-5">
          <h3 className="font-semibold text-sm mb-3" style={{ color: "#fb7185", textTransform: "uppercase", letterSpacing: "0.06em" }}>
            ↑ Areas to Improve
          </h3>
          <ul className="flex flex-col gap-2">
            {demoReport.gaps.map((g) => (
              <li key={g} className="flex items-start gap-2">
                <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#fb7185", marginTop: 6, flexShrink: 0 }} />
                <span style={{ color: "#94a3b8", fontSize: "0.85rem" }}>{g}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* AI Recommendation */}
      <div
        className="rounded-xl p-5"
        style={{ background: "rgba(129,140,248,0.07)", border: "1px solid rgba(129,140,248,0.18)" }}
      >
        <h3 className="font-semibold text-sm mb-3" style={{ color: "#818cf8" }}>🤖 AI Recommendations</h3>
        <p style={{ color: "#94a3b8", fontSize: "0.88rem", lineHeight: 1.6, margin: 0 }}>{demoReport.aiSuggestion}</p>
        <div className="flex flex-wrap gap-2 mt-4">
          {demoReport.tags.map((tag) => (
            <span key={tag} className="chip">{tag}</span>
          ))}
        </div>
      </div>
    </div>
  );
}
