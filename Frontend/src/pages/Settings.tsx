import { useState } from "react";
import { currentUser } from "../data/demo";

const careerGoals = ["Data Scientist", "Data Analyst", "ML Engineer", "AI Engineer", "Data Engineer", "Software Developer", "Custom"];
const skillLevels = ["Beginner", "Intermediate", "Advanced"];
const topics = ["Python", "Machine Learning", "SQL", "Statistics", "Data Structures", "Deep Learning", "NLP", "Cloud"];

export default function Settings() {
  const [name, setName] = useState(currentUser.name);
  const [email, setEmail] = useState(currentUser.email);
  const [goal, setGoal] = useState(currentUser.careerGoal);
  const [level, setLevel] = useState(currentUser.currentLevel);
  const [dailyGoal, setDailyGoal] = useState(currentUser.dailyGoal);
  const [preferredTopics, setPreferredTopics] = useState(["Python", "Machine Learning", "Statistics"]);
  const [darkMode, setDarkMode] = useState(true);
  const [notificationsEnabled, setNotificationsEnabled] = useState(true);
  const [saved, setSaved] = useState(false);

  const toggleTopic = (t: string) =>
    setPreferredTopics((prev) => prev.includes(t) ? prev.filter((x) => x !== t) : [...prev, t]);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2500);
  };

  return (
    <div className="py-6 px-6 max-w-2xl mx-auto flex flex-col gap-8">
      <div className="anim-fade-up">
        <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.9rem", color: "#f1f5f9", margin: 0 }}>Settings</h1>
        <p style={{ color: "#64748b", marginTop: 6, fontSize: "0.9rem" }}>Manage your profile and preferences.</p>
      </div>

      {/* Profile */}
      <section className="anim-fade-up delay-50 card p-6 flex flex-col gap-5">
        <h2 className="text-sm font-semibold uppercase tracking-widest" style={{ color: "#475569", margin: 0 }}>Profile</h2>

        <div className="flex items-center gap-4 pb-4" style={{ borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
          <div
            className="flex items-center justify-center rounded-full text-lg font-bold flex-shrink-0"
            style={{ width: 56, height: 56, background: "linear-gradient(135deg, #818cf8, #34d399)", color: "#07090f" }}
          >
            {currentUser.avatar}
          </div>
          <div>
            <p className="font-semibold" style={{ color: "#e2e8f0" }}>{name}</p>
            <p style={{ color: "#475569", fontSize: "0.82rem" }}>{email}</p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-medium" style={{ color: "#64748b" }}>Full Name</label>
            <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-medium" style={{ color: "#64748b" }}>Email</label>
            <input className="input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          </div>
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-xs font-medium" style={{ color: "#64748b" }}>Career Goal</label>
          <div className="flex flex-wrap gap-2">
            {careerGoals.map((g) => (
              <button
                key={g}
                onClick={() => setGoal(g)}
                className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
                style={{
                  background: goal === g ? "rgba(129,140,248,0.18)" : "rgba(255,255,255,0.04)",
                  border: `1.5px solid ${goal === g ? "#818cf8" : "rgba(255,255,255,0.08)"}`,
                  color: goal === g ? "#818cf8" : "#64748b",
                  cursor: "pointer",
                  fontFamily: "DM Sans, sans-serif",
                }}
              >
                {g}
              </button>
            ))}
          </div>
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-xs font-medium" style={{ color: "#64748b" }}>Skill Level</label>
          <div className="flex gap-2 flex-wrap">
            {skillLevels.map((l) => (
              <button
                key={l}
                onClick={() => setLevel(l)}
                className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
                style={{
                  background: level === l ? "rgba(52,211,153,0.14)" : "rgba(255,255,255,0.04)",
                  border: `1.5px solid ${level === l ? "rgba(52,211,153,0.4)" : "rgba(255,255,255,0.08)"}`,
                  color: level === l ? "#34d399" : "#64748b",
                  cursor: "pointer",
                  fontFamily: "DM Sans, sans-serif",
                }}
              >
                {l}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Preferences */}
      <section className="anim-fade-up delay-100 card p-6 flex flex-col gap-5">
        <h2 className="text-sm font-semibold uppercase tracking-widest" style={{ color: "#475569", margin: 0 }}>Preferences</h2>

        <div className="flex flex-col gap-2">
          <label className="text-xs font-medium" style={{ color: "#64748b" }}>
            Daily Learning Goal: <span style={{ color: "#818cf8", fontFamily: "DM Mono, monospace" }}>{dailyGoal} min</span>
          </label>
          <input
            type="range" min={10} max={120} step={5}
            value={dailyGoal}
            onChange={(e) => setDailyGoal(Number(e.target.value))}
            style={{
              accentColor: "#818cf8",
              width: "100%", cursor: "pointer",
              background: "transparent",
            }}
          />
          <div className="flex justify-between text-xs" style={{ color: "#334155", fontFamily: "DM Mono, monospace" }}>
            <span>10 min</span><span>120 min</span>
          </div>
        </div>

        <div className="flex flex-col gap-2">
          <label className="text-xs font-medium" style={{ color: "#64748b" }}>Preferred Topics</label>
          <div className="flex flex-wrap gap-2">
            {topics.map((t) => (
              <button
                key={t}
                onClick={() => toggleTopic(t)}
                className="px-3 py-1.5 rounded-lg text-sm font-medium transition-all"
                style={{
                  background: preferredTopics.includes(t) ? "rgba(129,140,248,0.15)" : "rgba(255,255,255,0.04)",
                  border: `1px solid ${preferredTopics.includes(t) ? "rgba(129,140,248,0.4)" : "rgba(255,255,255,0.08)"}`,
                  color: preferredTopics.includes(t) ? "#818cf8" : "#64748b",
                  cursor: "pointer",
                  fontFamily: "DM Sans, sans-serif",
                }}
              >
                {t}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Appearance */}
      <section className="anim-fade-up delay-150 card p-6 flex flex-col gap-4">
        <h2 className="text-sm font-semibold uppercase tracking-widest" style={{ color: "#475569", margin: 0 }}>Appearance</h2>

        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium" style={{ color: "#94a3b8" }}>Dark Mode</p>
            <p style={{ color: "#334155", fontSize: "0.78rem" }}>Use dark background (recommended)</p>
          </div>
          <input type="checkbox" className="toggle" checked={darkMode} onChange={() => setDarkMode((v) => !v)} />
        </div>

        <div style={{ height: 1, background: "rgba(255,255,255,0.06)" }} />

        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium" style={{ color: "#94a3b8" }}>Notifications</p>
            <p style={{ color: "#334155", fontSize: "0.78rem" }}>Interview reports, streaks, recommendations</p>
          </div>
          <input type="checkbox" className="toggle" checked={notificationsEnabled} onChange={() => setNotificationsEnabled((v) => !v)} />
        </div>
      </section>

      {/* Account */}
      <section className="anim-fade-up delay-200 card p-6 flex flex-col gap-4">
        <h2 className="text-sm font-semibold uppercase tracking-widest" style={{ color: "#475569", margin: 0 }}>Account</h2>

        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium" style={{ color: "#94a3b8" }}>Change Password</p>
            <p style={{ color: "#334155", fontSize: "0.78rem" }}>Update your account password</p>
          </div>
          <button className="btn-ghost text-sm">Update →</button>
        </div>

        <div style={{ height: 1, background: "rgba(255,255,255,0.06)" }} />

        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium" style={{ color: "#fb7185" }}>Sign Out</p>
            <p style={{ color: "#334155", fontSize: "0.78rem" }}>Log out of your account</p>
          </div>
          <button
            className="px-4 py-2 rounded-lg text-sm font-medium transition-all"
            style={{
              background: "rgba(251,113,133,0.1)",
              border: "1px solid rgba(251,113,133,0.25)",
              color: "#fb7185",
              cursor: "pointer",
              fontFamily: "DM Sans, sans-serif",
            }}
          >
            Sign Out
          </button>
        </div>
      </section>

      {/* Save */}
      <div className="anim-fade-up delay-250 flex items-center gap-3 pb-4">
        <button className="btn-primary btn-primary-lg" onClick={handleSave}>
          {saved ? "✓ Saved!" : "Save Changes"}
        </button>
        {saved && (
          <span className="chip-emerald chip anim-fade-in">Changes saved successfully</span>
        )}
      </div>
    </div>
  );
}
