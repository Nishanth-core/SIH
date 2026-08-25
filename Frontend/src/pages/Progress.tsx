import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, RadarChart, Radar, PolarGrid,
  PolarAngleAxis, PolarRadiusAxis,
} from "recharts";
import { metrics, topicPerformance, skillGrowth, learningActivity } from "../data/demo";

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload?.length) {
    return (
      <div className="glass rounded-lg px-3 py-2">
        <p style={{ color: "#94a3b8", fontSize: "0.75rem", marginBottom: 4 }}>{label}</p>
        {payload.map((p: any) => (
          <p key={p.name} style={{ color: p.color || "#818cf8", fontSize: "0.82rem", fontWeight: 600, margin: "2px 0", fontFamily: "DM Mono, monospace" }}>
            {p.name}: {p.value}{p.name === "minutes" ? " min" : "%"}
          </p>
        ))}
      </div>
    );
  }
  return null;
};

const radarData = topicPerformance.map((t) => ({ subject: t.topic, score: t.score, fullMark: 100 }));

export default function Progress() {
  return (
    <div className="py-6 px-6 max-w-[1200px] mx-auto flex flex-col gap-8">
      <div className="anim-fade-up">
        <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.9rem", color: "#f1f5f9", margin: 0 }}>Your Progress</h1>
        <p style={{ color: "#64748b", marginTop: 6, fontSize: "0.9rem" }}>Deep dive into your learning and interview performance.</p>
      </div>

      {/* Summary metrics */}
      <div className="anim-fade-up delay-50 grid grid-cols-2 lg:grid-cols-5 gap-4">
        {[
          { label: "Overall Score", value: "78%", color: "#818cf8", mono: true },
          { label: "Skill Level", value: metrics.currentLevel, color: "#34d399", mono: false },
          { label: "Total Interviews", value: metrics.interviews, color: "#fbbf24", mono: true },
          { label: "Learning Hours", value: `${metrics.learningHours}h`, color: "#f472b6", mono: true },
          { label: "Current Streak", value: `${metrics.streak}d 🔥`, color: "#fb923c", mono: false },
        ].map((s) => (
          <div key={s.label} className="card p-4">
            <p style={{ color: "#475569", fontSize: "0.7rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 6 }}>{s.label}</p>
            <p style={{ fontFamily: s.mono ? "DM Mono, monospace" : "DM Sans, sans-serif", fontSize: "1.6rem", fontWeight: 700, color: s.color, margin: 0, lineHeight: 1 }}>{s.value}</p>
          </div>
        ))}
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        {/* Skill Growth */}
        <div className="anim-fade-up delay-100 card p-5">
          <h3 className="font-semibold text-sm mb-1" style={{ color: "#e2e8f0" }}>Skill Growth Over Time</h3>
          <p style={{ color: "#475569", fontSize: "0.78rem", marginBottom: 16 }}>Score % by month</p>
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={skillGrowth} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="month" tick={{ fill: "#475569", fontSize: 11, fontFamily: "DM Mono, monospace" }} axisLine={false} tickLine={false} />
              <YAxis domain={[30, 100]} tick={{ fill: "#475569", fontSize: 11, fontFamily: "DM Mono, monospace" }} axisLine={false} tickLine={false} />
              <Tooltip content={<CustomTooltip />} cursor={{ stroke: "rgba(255,255,255,0.06)", strokeWidth: 1 }} />
              <Line type="monotone" dataKey="Python" stroke="#818cf8" strokeWidth={2} dot={{ fill: "#818cf8", r: 3, strokeWidth: 0 }} activeDot={{ r: 5 }} />
              <Line type="monotone" dataKey="ML" stroke="#34d399" strokeWidth={2} dot={{ fill: "#34d399", r: 3, strokeWidth: 0 }} activeDot={{ r: 5 }} />
              <Line type="monotone" dataKey="Statistics" stroke="#fbbf24" strokeWidth={2} dot={{ fill: "#fbbf24", r: 3, strokeWidth: 0 }} activeDot={{ r: 5 }} />
            </LineChart>
          </ResponsiveContainer>
          <div className="flex gap-4 mt-3 flex-wrap">
            {[["Python", "#818cf8"], ["ML", "#34d399"], ["Statistics", "#fbbf24"]].map(([name, color]) => (
              <div key={name} className="flex items-center gap-1.5">
                <div style={{ width: 8, height: 8, borderRadius: "50%", background: color }} />
                <span style={{ color: "#64748b", fontSize: "0.75rem" }}>{name}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Radar */}
        <div className="anim-fade-up delay-150 card p-5">
          <h3 className="font-semibold text-sm mb-1" style={{ color: "#e2e8f0" }}>Topic Performance Radar</h3>
          <p style={{ color: "#475569", fontSize: "0.78rem", marginBottom: 8 }}>Overall mastery by subject</p>
          <ResponsiveContainer width="100%" height={240}>
            <RadarChart data={radarData}>
              <PolarGrid stroke="rgba(255,255,255,0.06)" />
              <PolarAngleAxis dataKey="subject" tick={{ fill: "#475569", fontSize: 10, fontFamily: "DM Mono, monospace" }} />
              <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: "#334155", fontSize: 9 }} axisLine={false} />
              <Radar name="Score" dataKey="score" stroke="#818cf8" fill="#818cf8" fillOpacity={0.15} strokeWidth={2} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Topic performance bars */}
      <div className="anim-fade-up delay-200 card p-5">
        <h3 className="font-semibold text-sm mb-4" style={{ color: "#e2e8f0" }}>Topic Performance</h3>
        <div className="flex flex-col gap-4">
          {topicPerformance.map((t) => (
            <div key={t.topic} className="flex items-center gap-4">
              <div style={{ width: 120, flexShrink: 0 }}>
                <p style={{ color: "#94a3b8", fontSize: "0.85rem", fontWeight: 500, margin: 0 }}>{t.topic}</p>
                <p style={{ color: "#334155", fontSize: "0.7rem" }}>{t.interviews} interview{t.interviews !== 1 ? "s" : ""}</p>
              </div>
              <div className="flex-1 progress-track">
                <div
                  className="progress-fill"
                  style={{
                    width: `${t.score}%`,
                    background: t.score >= 80 ? "linear-gradient(90deg, #34d399, #6ee7b7)" : t.score >= 70 ? "linear-gradient(90deg, #818cf8, #a5b4fc)" : "linear-gradient(90deg, #fbbf24, #fde68a)",
                  }}
                />
              </div>
              <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.85rem", fontWeight: 700, color: t.score >= 80 ? "#34d399" : t.score >= 70 ? "#818cf8" : "#fbbf24", width: 36, textAlign: "right", flexShrink: 0 }}>
                {t.score}%
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Learning hours bar chart */}
      <div className="anim-fade-up delay-250 card p-5">
        <h3 className="font-semibold text-sm mb-1" style={{ color: "#e2e8f0" }}>Weekly Learning Activity</h3>
        <p style={{ color: "#475569", fontSize: "0.78rem", marginBottom: 16 }}>Minutes per day this week</p>
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={learningActivity} margin={{ top: 4, right: 4, left: -20, bottom: 0 }} barSize={28}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="day" tick={{ fill: "#475569", fontSize: 11, fontFamily: "DM Mono, monospace" }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: "#475569", fontSize: 11, fontFamily: "DM Mono, monospace" }} axisLine={false} tickLine={false} />
            <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(255,255,255,0.03)" }} />
            <Bar dataKey="minutes" fill="#818cf8" radius={[4, 4, 0, 0]} fillOpacity={0.85} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Learning stats row */}
      <div className="anim-fade-up delay-300 grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: "Courses Completed", value: metrics.coursesCompleted, icon: "✓", color: "#34d399" },
          { label: "In Progress", value: metrics.coursesInProgress, icon: "●", color: "#818cf8" },
          { label: "Recommended", value: 1, icon: "★", color: "#fbbf24" },
          { label: "Learning Hours", value: `${metrics.learningHours}h`, icon: "⏱", color: "#f472b6" },
        ].map((s) => (
          <div key={s.label} className="card p-4 flex items-center gap-4">
            <div className="flex items-center justify-center rounded-xl flex-shrink-0" style={{ width: 40, height: 40, background: `${s.color}14`, fontSize: "1.1rem", color: s.color }}>
              {s.icon}
            </div>
            <div>
              <p style={{ fontFamily: "DM Mono, monospace", fontSize: "1.4rem", fontWeight: 700, color: s.color, margin: 0, lineHeight: 1 }}>{s.value}</p>
              <p style={{ color: "#475569", fontSize: "0.72rem", marginTop: 3 }}>{s.label}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
