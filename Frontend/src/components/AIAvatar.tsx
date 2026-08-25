type AvatarState = "idle" | "speaking" | "listening" | "thinking";

interface AIAvatarProps {
  state: AvatarState;
  size?: "sm" | "md" | "lg";
}

const stateConfig = {
  idle:      { label: "Ready",                    orbClass: "orb-idle",      color: "#818cf8", accent: "rgba(129,140,248,0.6)" },
  speaking:  { label: "AI is speaking...",         orbClass: "orb-speaking",  color: "#818cf8", accent: "rgba(129,140,248,0.8)" },
  listening: { label: "Listening...",              orbClass: "orb-listening", color: "#34d399", accent: "rgba(52,211,153,0.8)" },
  thinking:  { label: "Analyzing your answer...", orbClass: "orb-thinking",  color: "#fbbf24", accent: "rgba(251,191,36,0.8)" },
};

const sizeMap = {
  sm: { orb: 72,  icon: 28, waveH: 32 },
  md: { orb: 120, icon: 44, waveH: 48 },
  lg: { orb: 160, icon: 60, waveH: 64 },
};

export default function AIAvatar({ state, size = "md" }: AIAvatarProps) {
  const cfg  = stateConfig[state];
  const dims = sizeMap[size];

  return (
    <div className="flex flex-col items-center gap-4">
      {/* Orb */}
      <div className="relative flex items-center justify-center" style={{ width: dims.orb, height: dims.orb }}>
        {/* Pulse rings */}
        {state !== "idle" && (
          <>
            <div
              className="absolute rounded-full"
              style={{
                inset: -12,
                border: `1.5px solid ${cfg.accent}`,
                borderRadius: "50%",
                animation: "ring-expand 2s ease-out infinite",
              }}
            />
            <div
              className="absolute rounded-full"
              style={{
                inset: -12,
                border: `1.5px solid ${cfg.accent}`,
                borderRadius: "50%",
                animation: "ring-expand 2s ease-out infinite",
                animationDelay: "1s",
              }}
            />
          </>
        )}

        {/* Main orb */}
        <div
          className={`rounded-full flex items-center justify-center ${cfg.orbClass}`}
          style={{
            width: dims.orb,
            height: dims.orb,
            background: `radial-gradient(circle at 35% 35%, ${cfg.color}22, ${cfg.color}08)`,
            border: `1.5px solid ${cfg.color}40`,
            position: "relative",
            overflow: "hidden",
          }}
        >
          {/* Inner gradient */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: `radial-gradient(circle at 35% 35%, ${cfg.color}30 0%, transparent 65%)`,
              borderRadius: "50%",
            }}
          />

          {/* Icon based on state */}
          {state === "idle" && (
            <svg width={dims.icon * 0.75} height={dims.icon * 0.75} fill="none" stroke={cfg.color} strokeWidth="1.5" viewBox="0 0 24 24" style={{ position: "relative" }}>
              <path d="M12 2a5 5 0 0 1 5 5v3a5 5 0 0 1-10 0V7a5 5 0 0 1 5-5z"/>
              <path d="M19 11a7 7 0 0 1-14 0"/>
              <line x1="12" y1="19" x2="12" y2="22"/>
              <line x1="8" y1="22" x2="16" y2="22"/>
            </svg>
          )}

          {state === "speaking" && (
            <div className="flex items-end gap-1" style={{ height: dims.waveH * 0.6, position: "relative" }}>
              {[0.4, 0.7, 1, 0.8, 0.5, 0.9, 0.6, 0.75].map((h, i) => (
                <div
                  key={i}
                  className="wave-bar rounded-full"
                  style={{
                    width: size === "lg" ? 5 : size === "md" ? 4 : 3,
                    height: `${h * 100}%`,
                    background: cfg.color,
                    animationDuration: `${0.6 + i * 0.1}s`,
                  }}
                />
              ))}
            </div>
          )}

          {state === "listening" && (
            <div className="flex items-end gap-1" style={{ height: dims.waveH * 0.6, position: "relative" }}>
              {[0.3, 0.6, 0.9, 1, 0.7, 0.5, 0.8, 0.4].map((h, i) => (
                <div
                  key={i}
                  className="wave-bar rounded-full"
                  style={{
                    width: size === "lg" ? 5 : size === "md" ? 4 : 3,
                    height: `${h * 100}%`,
                    background: cfg.color,
                    animationDuration: `${0.5 + i * 0.08}s`,
                  }}
                />
              ))}
            </div>
          )}

          {state === "thinking" && (
            <div style={{ position: "relative" }}>
              <svg width={dims.icon * 0.7} height={dims.icon * 0.7} viewBox="0 0 24 24" fill="none" stroke={cfg.color} strokeWidth="1.5">
                <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
                <line x1="12" y1="17" x2="12.01" y2="17" strokeWidth="2.5" strokeLinecap="round"/>
              </svg>
              {/* Rotating dots */}
              {[0, 120, 240].map((deg, i) => (
                <div
                  key={i}
                  style={{
                    position: "absolute",
                    top: "50%",
                    left: "50%",
                    width: 4, height: 4,
                    borderRadius: "50%",
                    background: cfg.color,
                    transform: `rotate(${deg}deg) translateY(-${dims.orb * 0.32}px) translate(-50%, -50%)`,
                    opacity: 0.7,
                    animation: `orb-think 1s ease-in-out ${i * 0.3}s infinite`,
                  }}
                />
              ))}
            </div>
          )}
        </div>
      </div>

      {/* State label */}
      <div
        className="flex items-center gap-2 px-3 py-1.5 rounded-full"
        style={{ background: `${cfg.color}15`, border: `1px solid ${cfg.color}25` }}
      >
        <div
          className="rounded-full"
          style={{
            width: 6, height: 6,
            background: cfg.color,
            boxShadow: `0 0 8px ${cfg.color}`,
            animation: state !== "idle" ? "orb-think 1s ease-in-out infinite" : undefined,
          }}
        />
        <span style={{ color: cfg.color, fontSize: "0.78rem", fontWeight: 500 }}>
          {cfg.label}
        </span>
      </div>
    </div>
  );
}
