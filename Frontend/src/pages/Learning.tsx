import { useState } from "react";
import { allCourses, recommendedCourse } from "../data/demo";

const CATEGORIES = ["All", "Programming", "Data Science", "AI / ML", "Databases", "Cloud", "Interview Preparation"];

const diffColor: Record<string, string> = {
  Beginner: "#34d399",
  Intermediate: "#818cf8",
  Advanced: "#f472b6",
};

function ModuleList({ modules }: { modules: { title: string; status: string; progress?: number }[] }) {
  return (
    <div className="flex flex-col gap-2 mt-4">
      {modules.map((m, i) => (
        <div key={i} className="flex items-center gap-3">
          {m.status === "done" && (
            <div className="flex items-center justify-center rounded-full flex-shrink-0" style={{ width: 20, height: 20, background: "rgba(52,211,153,0.15)", border: "1.5px solid rgba(52,211,153,0.4)" }}>
              <svg width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="#34d399" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            </div>
          )}
          {m.status === "active" && (
            <div className="flex items-center justify-center rounded-full flex-shrink-0" style={{ width: 20, height: 20, background: "rgba(129,140,248,0.15)", border: "1.5px solid #818cf8" }}>
              <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#818cf8" }} />
            </div>
          )}
          {m.status === "upcoming" && (
            <div className="flex items-center justify-center rounded-full flex-shrink-0" style={{ width: 20, height: 20, background: "rgba(255,255,255,0.04)", border: "1.5px solid rgba(255,255,255,0.1)" }}>
              <div style={{ width: 5, height: 5, borderRadius: "50%", background: "rgba(255,255,255,0.18)" }} />
            </div>
          )}
          <span style={{ fontSize: "0.82rem", color: m.status === "done" ? "#475569" : m.status === "active" ? "#e2e8f0" : "#334155", textDecoration: m.status === "done" ? "line-through" : "none", fontWeight: m.status === "active" ? 600 : 400 }}>
            {m.title}
          </span>
          {m.status === "active" && m.progress && (
            <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.68rem", color: "#818cf8", marginLeft: "auto" }}>{m.progress}%</span>
          )}
        </div>
      ))}
    </div>
  );
}

function CourseDetailModal({ course, onClose }: { course: typeof allCourses[0]; onClose: () => void }) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      style={{ background: "rgba(0,0,0,0.7)", backdropFilter: "blur(6px)" }}
      onClick={onClose}
    >
      <div
        className="card w-full max-w-lg max-h-[80vh] overflow-y-auto anim-scale-in"
        style={{ padding: 24 }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between mb-4">
          <div>
            <span className="chip text-xs mb-2 inline-block">{course.category}</span>
            <h2 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.35rem", color: "#f1f5f9", margin: 0 }}>{course.title}</h2>
          </div>
          <button onClick={onClose} className="btn-ghost" style={{ padding: "4px 8px", flexShrink: 0 }}>✕</button>
        </div>

        <p style={{ color: "#64748b", fontSize: "0.85rem", lineHeight: 1.6, marginBottom: 16 }}>{course.description}</p>

        <div className="flex flex-wrap gap-3 mb-4">
          <div className="flex items-center gap-1.5">
            <span style={{ color: diffColor[course.difficulty] || "#818cf8", fontSize: "0.78rem", fontWeight: 600 }}>⬥</span>
            <span style={{ color: "#94a3b8", fontSize: "0.78rem" }}>{course.difficulty}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#64748b" strokeWidth="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
            <span style={{ color: "#94a3b8", fontSize: "0.78rem" }}>{course.duration}</span>
          </div>
          {course.progress > 0 && (
            <div style={{ fontFamily: "DM Mono, monospace", fontSize: "0.78rem", color: "#818cf8", fontWeight: 600 }}>
              {course.progress}% complete
            </div>
          )}
        </div>

        <div className="flex flex-wrap gap-1.5 mb-5">
          {course.tags.map((t) => <span key={t} className="chip text-xs">{t}</span>)}
        </div>

        {course.modules.length > 0 && (
          <div className="mb-5">
            <p style={{ color: "#475569", fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 8 }}>Modules</p>
            <ModuleList modules={course.modules} />
          </div>
        )}

        {course.progress > 0 && (
          <div className="mb-5">
            <div className="flex items-center justify-between mb-1">
              <span style={{ color: "#475569", fontSize: "0.75rem" }}>Progress</span>
              <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.75rem", color: "#818cf8" }}>{course.progress}%</span>
            </div>
            <div className="progress-track">
              <div className="progress-fill" style={{ width: `${course.progress}%` }} />
            </div>
          </div>
        )}

        <button className="btn-primary w-full justify-center" style={{ width: "100%", justifyContent: "center" }}>
          {course.progress > 0 ? "Continue Learning →" : "Start Course →"}
        </button>
      </div>
    </div>
  );
}

export default function Learning() {
  const [category, setCategory] = useState("All");
  const [selectedCourse, setSelectedCourse] = useState<typeof allCourses[0] | null>(null);

  const inProgress = allCourses.filter((c) => c.progress > 0 && c.progress < 100);
  const filtered = category === "All" ? allCourses : allCourses.filter((c) => c.category === category);

  return (
    <div className="py-6 px-6 max-w-[1200px] mx-auto flex flex-col gap-8">
      {selectedCourse && <CourseDetailModal course={selectedCourse} onClose={() => setSelectedCourse(null)} />}

      <div className="anim-fade-up">
        <h1 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.9rem", color: "#f1f5f9", margin: 0 }}>My Learning</h1>
        <p style={{ color: "#64748b", marginTop: 6, fontSize: "0.9rem" }}>Track your courses and discover what's next.</p>
      </div>

      {/* Continue Learning */}
      {inProgress.length > 0 && (
        <section className="anim-fade-up delay-50">
          <h2 className="text-sm font-semibold uppercase tracking-widest mb-4" style={{ color: "#475569" }}>Continue Learning</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {inProgress.map((course) => (
              <div
                key={course.id}
                className="card p-5 flex flex-col gap-3 cursor-pointer hover:border-white/12 transition-all hover:-translate-y-0.5"
                onClick={() => setSelectedCourse(course)}
              >
                <div className="flex items-start justify-between gap-2">
                  <span className="chip text-xs">{course.category}</span>
                  <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.9rem", fontWeight: 700, color: "#818cf8" }}>{course.progress}%</span>
                </div>
                <h3 className="font-semibold text-sm" style={{ color: "#e2e8f0" }}>{course.title}</h3>
                <div>
                  <div className="progress-track mb-1.5">
                    <div className="progress-fill" style={{ width: `${course.progress}%` }} />
                  </div>
                  <p style={{ color: "#475569", fontSize: "0.72rem" }}>
                    {course.currentModule} · {course.lastActivity}
                  </p>
                </div>
                <button className="btn-secondary text-xs self-start mt-auto">Continue →</button>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Recommended */}
      <section className="anim-fade-up delay-100">
        <h2 className="text-sm font-semibold uppercase tracking-widest mb-4" style={{ color: "#475569" }}>✨ Recommended For You</h2>
        <div
          className="rounded-xl p-5 flex flex-col sm:flex-row gap-5 items-start sm:items-center"
          style={{ background: "linear-gradient(135deg, rgba(129,140,248,0.1), rgba(52,211,153,0.05))", border: "1px solid rgba(129,140,248,0.2)" }}
        >
          <div className="flex-1">
            <div className="flex items-center gap-2 mb-1">
              <span className="chip-amber chip text-xs">Recommended</span>
              <span className="chip text-xs">{recommendedCourse.category}</span>
            </div>
            <h3 style={{ fontFamily: "Instrument Serif, serif", fontSize: "1.2rem", color: "#f1f5f9", margin: "4px 0" }}>
              {recommendedCourse.title}
            </h3>
            <p style={{ color: "#64748b", fontSize: "0.82rem", marginTop: 4 }}>{recommendedCourse.whyText}</p>
            <div className="flex flex-wrap gap-1.5 mt-3">
              {recommendedCourse.tags.map((t) => <span key={t} className="chip text-xs">{t}</span>)}
            </div>
          </div>
          <div className="flex gap-2 flex-shrink-0">
            <button className="btn-primary">Start Course</button>
            <button className="btn-secondary" onClick={() => setSelectedCourse({ ...recommendedCourse, currentModule: "Not started", lastActivity: "", description: recommendedCourse.whyText, modules: recommendedCourse.modules as any })}>
              View
            </button>
          </div>
        </div>
      </section>

      {/* Explore */}
      <section className="anim-fade-up delay-150">
        <div className="flex items-center justify-between mb-4 flex-wrap gap-3">
          <h2 className="text-sm font-semibold uppercase tracking-widest" style={{ color: "#475569" }}>Explore Courses</h2>
          <div className="flex flex-wrap gap-2">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                onClick={() => setCategory(cat)}
                className="px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
                style={{
                  background: category === cat ? "rgba(129,140,248,0.15)" : "rgba(255,255,255,0.04)",
                  border: `1px solid ${category === cat ? "rgba(129,140,248,0.4)" : "rgba(255,255,255,0.08)"}`,
                  color: category === cat ? "#818cf8" : "#64748b",
                  cursor: "pointer",
                  fontFamily: "DM Sans, sans-serif",
                }}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {filtered.map((course) => (
            <div
              key={course.id}
              className="card p-4 flex flex-col gap-3 cursor-pointer hover:border-white/12 transition-all hover:-translate-y-0.5"
              onClick={() => setSelectedCourse(course)}
            >
              <div className="flex items-center justify-between">
                <span className="chip text-xs">{course.category}</span>
                <span style={{ color: diffColor[course.difficulty] || "#818cf8", fontSize: "0.7rem", fontWeight: 600 }}>
                  {course.difficulty}
                </span>
              </div>
              <h3 className="font-semibold text-sm" style={{ color: "#e2e8f0", lineHeight: 1.4 }}>{course.title}</h3>
              <div className="flex items-center gap-3 text-xs" style={{ color: "#475569" }}>
                <span style={{ fontFamily: "DM Mono, monospace" }}>⏱ {course.duration}</span>
              </div>
              {course.progress > 0 && (
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span style={{ color: "#475569", fontSize: "0.68rem" }}>Progress</span>
                    <span style={{ fontFamily: "DM Mono, monospace", fontSize: "0.68rem", color: "#818cf8" }}>{course.progress}%</span>
                  </div>
                  <div className="progress-track" style={{ height: 4 }}>
                    <div className="progress-fill" style={{ width: `${course.progress}%`, height: 4 }} />
                  </div>
                </div>
              )}
              <div className="flex flex-wrap gap-1 mt-auto pt-1">
                {course.tags.slice(0, 2).map((t) => <span key={t} className="chip" style={{ fontSize: "0.62rem" }}>{t}</span>)}
              </div>
              <button className="btn-secondary text-xs self-start">
                {course.progress === 100 ? "Review" : course.progress > 0 ? "Continue →" : "Start →"}
              </button>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
