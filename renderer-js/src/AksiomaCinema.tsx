import React from "react";
import katex from "katex";
import "katex/dist/katex.min.css";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { AnthologyBundle, BeatBundle, ChapterBundle } from "./types";
import { MathVisuals } from "./components/MathVisuals";

function toRoman(num: number): string {
  const n = Math.max(1, Math.floor(num));
  const table: Array<[number, string]> = [
    [1000, "M"],
    [900, "CM"],
    [500, "D"],
    [400, "CD"],
    [100, "C"],
    [90, "XC"],
    [50, "L"],
    [40, "XL"],
    [10, "X"],
    [9, "IX"],
    [5, "V"],
    [4, "IV"],
    [1, "I"],
  ];
  let rem = n;
  let out = "";
  for (const [val, sym] of table) {
    while (rem >= val) {
      out += sym;
      rem -= val;
    }
  }
  return out;
}

const GOLDEN_RATIO = (1 + Math.sqrt(5)) / 2;
const GOLDEN_SPIRAL_B = (2 * Math.log(GOLDEN_RATIO)) / Math.PI; // exact growth factor: r(theta + pi/2) = phi * r(theta)

const CINEMA_UI: Record<string, { eyebrow: string; chapter: string; outroTitle: string; outroSub: string }> = {
  uk: {
    eyebrow: "АКСІОМА • ВІЗУАЛЬНЕ ЕСЕ",
    chapter: "РОЗДІЛ",
    outroTitle: "Краса, доведена строго",
    outroSub: "Математика — єдина мова нескінченності",
  },
  en: {
    eyebrow: "AXIOM • VISUAL ESSAY",
    chapter: "CHAPTER",
    outroTitle: "Beauty, Proven Rigorously",
    outroSub: "Mathematics is the only language of infinity",
  },
  ru: {
    eyebrow: "АКСИОМА • ВИЗУАЛЬНОЕ ЭССЕ",
    chapter: "ГЛАВА",
    outroTitle: "Красота, доказанная строго",
    outroSub: "Математика — единственный язык бесконечности",
  },
};

const FloatingFormula: React.FC<{ latex: string; opacity: number; yOffset?: number }> = ({
  latex,
  opacity,
  yOffset = 0,
}) => {
  if (!latex) return null;
  let html = "";
  try {
    html = katex.renderToString(latex, { displayMode: true, throwOnError: false, strict: false });
  } catch {
    html = latex;
  }
  return (
    <div
      style={{
        opacity,
        transform: `translateY(${yOffset}px)`,
        color: "#F8F1DC",
        fontSize: 44,
        textShadow: "0 0 28px rgba(245, 196, 81, 0.35), 0 4px 18px rgba(0, 0, 0, 0.9)",
        pointerEvents: "none",
      }}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
};

/* ---------- Ambient Obsidian Backdrop with Hairline Grid & Drifting Dust ---------- */
const ObsidianBackdrop: React.FC<{ frame: number; accent: string }> = ({ frame, accent }) => {
  const driftX = (frame * 0.18) % 80;
  const driftY = (frame * 0.1) % 80;
  const particles = Array.from({ length: 28 }, (_, i) => {
    const seed = (i + 1) * 137.508;
    const x = ((seed * 37) % 1920) + Math.sin(frame * 0.012 + i) * 18;
    const y = (((seed * 73) % 1080) - frame * (0.25 + (i % 4) * 0.12) + 2160) % 1080;
    const r = 1.2 + (i % 3) * 0.9;
    const op = 0.15 + 0.25 * (0.5 + 0.5 * Math.sin(frame * 0.04 + i * 1.7));
    return { x, y, r, op };
  });

  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="obsidianGlow" cx="50%" cy="46%" r="60%">
          <stop offset="0%" stopColor={accent} stopOpacity="0.16" />
          <stop offset="55%" stopColor="#070C14" stopOpacity="0.65" />
          <stop offset="100%" stopColor="#030508" stopOpacity="1" />
        </radialGradient>
        <pattern id="hairlineGrid" width="80" height="80" patternUnits="userSpaceOnUse" x={driftX} y={driftY}>
          <path d="M 80 0 L 0 0 0 80" fill="none" stroke="#94A3B8" strokeWidth="0.6" strokeOpacity="0.09" />
        </pattern>
      </defs>
      <rect width="1920" height="1080" fill="#030508" />
      <rect width="1920" height="1080" fill="url(#hairlineGrid)" />
      <rect width="1920" height="1080" fill="url(#obsidianGlow)" />
      {particles.map((p, idx) => (
        <circle key={idx} cx={p.x} cy={p.y} r={p.r} fill="#F5C451" fillOpacity={p.op} />
      ))}
    </svg>
  );
};

/* ---------- Visual 1: Full-Bleed Golden Phyllotaxis & Logarithmic Spiral ---------- */
const GoldenPhyllotaxisCanvas: React.FC<{ progress: number; frame: number }> = ({ progress, frame }) => {
  const cx = 620;
  const cy = 530;
  const goldenAngle = Math.PI * (3 - Math.sqrt(5)); // ~137.5077 deg
  const totalDots = 240;
  const visibleDots = Math.floor(Math.min(1, progress * 1.15) * totalDots);
  const rot = frame * 0.004;

  // Exact logarithmic golden spiral path: r(theta + pi/2) = phi * r(theta)
  const spiralPts: string[] = [];
  const spiralSteps = Math.floor(Math.min(1, progress * 1.1) * 140);
  for (let i = 0; i <= spiralSteps; i++) {
    const theta = (i / 140) * Math.PI * 4.9;
    const r = 3.2 * Math.exp(GOLDEN_SPIRAL_B * theta);
    const px = cx + r * Math.cos(theta + rot);
    const py = cy + r * Math.sin(theta + rot);
    spiralPts.push(`${i === 0 ? "M" : "L"} ${px.toFixed(1)} ${py.toFixed(1)}`);
  }

  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <filter id="goldGlow" x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="5" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      {/* Subtle compass circles */}
      {[120, 240, 360].map((r) => (
        <circle key={r} cx={cx} cy={cy} r={r} fill="none" stroke="#F5C451" strokeOpacity="0.1" strokeWidth="1" />
      ))}
      <line x1={cx - 420} y1={cy} x2={cx + 420} y2={cy} stroke="#F5C451" strokeOpacity="0.08" strokeWidth="1" />
      <line x1={cx} y1={cy - 420} x2={cx} y2={cy + 420} stroke="#F5C451" strokeOpacity="0.08" strokeWidth="1" />

      {/* Blooming phyllotaxis dots */}
      {Array.from({ length: visibleDots }, (_, n) => {
        const r = 21 * Math.sqrt(n + 1);
        const angle = n * goldenAngle + rot;
        const x = cx + r * Math.cos(angle);
        const y = cy + r * Math.sin(angle);
        const dotR = 2.6 + (n / totalDots) * 4.5;
        const hueMix = n / totalDots;
        const fill = hueMix < 0.5 ? "#F5C451" : "#38BDF8";
        return <circle key={n} cx={x} cy={y} r={dotR} fill={fill} fillOpacity={0.35 + 0.55 * (1 - hueMix * 0.4)} />;
      })}

      {/* Luminous Golden Spiral */}
      {spiralPts.length > 1 && (
        <path
          d={spiralPts.join(" ")}
          fill="none"
          stroke="#F5C451"
          strokeWidth="3.2"
          strokeLinecap="round"
          filter="url(#goldGlow)"
        />
      )}
    </svg>
  );
};

/* ---------- Visual 2: Full-Bleed Rotating Fourier Epicycles ---------- */
const FourierEpicyclesCanvas: React.FC<{ progress: number; frame: number }> = ({ progress, frame }) => {
  const cx = 560;
  const cy = 530;
  const harmonics = [
    { k: 1, r: 210 },
    { k: -3, r: 78 },
    { k: 5, r: 44 },
    { k: -7, r: 26 },
    { k: 9, r: 16 },
  ];
  const tNow = frame * 0.022;

  const evalTip = (t: number) => {
    let x = cx;
    let y = cy;
    for (const h of harmonics) {
      x += h.r * Math.cos(h.k * t);
      y += h.r * Math.sin(h.k * t);
    }
    return [x, y] as [number, number];
  };

  // Current epicycle chain
  const joints: Array<{ cx: number; cy: number; r: number; nx: number; ny: number }> = [];
  let px = cx;
  let py = cy;
  for (const h of harmonics) {
    const nx = px + h.r * Math.cos(h.k * tNow);
    const ny = py + h.r * Math.sin(h.k * tNow);
    joints.push({ cx: px, cy: py, r: h.r, nx, ny });
    px = nx;
    py = ny;
  }

  // Luminous traced curve history
  const trailSamples = Math.max(8, Math.floor(Math.min(1, progress * 1.1) * 280));
  const trailPts: string[] = [];
  for (let i = 0; i <= trailSamples; i++) {
    const tt = tNow - (trailSamples - i) * 0.022;
    const [tx, ty] = evalTip(tt);
    trailPts.push(`${i === 0 ? "M" : "L"} ${tx.toFixed(1)} ${ty.toFixed(1)}`);
  }

  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <filter id="cyanGlow" x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="6" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>

      {/* Orbital circles & rotating arms */}
      {joints.map((j, idx) => (
        <g key={idx}>
          <circle
            cx={j.cx}
            cy={j.cy}
            r={j.r}
            fill="none"
            stroke="#7DD3FC"
            strokeOpacity={0.28 - idx * 0.03}
            strokeWidth={idx === 0 ? 1.8 : 1.2}
          />
          <line
            x1={j.cx}
            y1={j.cy}
            x2={j.nx}
            y2={j.ny}
            stroke="#F8FAFC"
            strokeOpacity={0.65}
            strokeWidth={2}
          />
          <circle cx={j.cx} cy={j.cy} r={3.5} fill="#7DD3FC" />
        </g>
      ))}

      {/* Glowing plasma trace */}
      {trailPts.length > 1 && (
        <path
          d={trailPts.join(" ")}
          fill="none"
          stroke="#F5C451"
          strokeWidth="3.8"
          strokeLinecap="round"
          strokeLinejoin="round"
          filter="url(#cyanGlow)"
        />
      )}

      {/* Active pen tip */}
      <circle cx={px} cy={py} r={9} fill="#FEF08A" filter="url(#cyanGlow)" />
    </svg>
  );
};

/* ---------- Visual 3: Full-Bleed Crystalline Koch Snowflake ---------- */
function kochSubdivide(pts: Array<[number, number]>): Array<[number, number]> {
  const out: Array<[number, number]> = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [x1, y1] = pts[i];
    const [x2, y2] = pts[i + 1];
    const dx = x2 - x1;
    const dy = y2 - y1;
    const ax = x1 + dx / 3;
    const ay = y1 + dy / 3;
    const bx = x1 + (2 * dx) / 3;
    const by = y1 + (2 * dy) / 3;
    const cos60 = 0.5;
    const sin60 = Math.sqrt(3) / 2;
    const vx = (dx / 3) * cos60 - (dy / 3) * sin60;
    const vy = (dx / 3) * sin60 + (dy / 3) * cos60;
    out.push([x1, y1], [ax, ay], [ax + vx, ay + vy], [bx, by]);
  }
  out.push(pts[pts.length - 1]);
  return out;
}

function buildKochSnowflake(order: number, cx: number, cy: number, r: number): string {
  const tri: Array<[number, number]> = [0, 1, 2, 0].map((k) => {
    const ang = -Math.PI / 2 + (k * 2 * Math.PI) / 3;
    return [cx + r * Math.cos(ang), cy + r * Math.sin(ang)];
  });
  let pts = tri;
  for (let o = 0; o < order; o++) {
    pts = kochSubdivide(pts);
  }
  return pts.map(([x, y], idx) => `${idx === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`).join(" ") + " Z";
}

const KochCrystalCanvas: React.FC<{ progress: number; frame: number }> = ({ progress, frame }) => {
  const cx = 600;
  const cy = 530;
  const order = progress < 0.16 ? 0 : progress < 0.34 ? 1 : progress < 0.54 ? 2 : progress < 0.76 ? 3 : 4;
  const scale = 1 + 0.08 * Math.sin(frame * 0.015) + progress * 0.12;
  const rotDeg = frame * 0.12;
  const d = buildKochSnowflake(order, cx, cy, 310);

  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <filter id="iceGlow" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="7" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      <circle cx={cx} cy={cy} r={330} fill="none" stroke="#F5C451" strokeOpacity="0.18" strokeWidth="1.5" strokeDasharray="6 8" />
      <g transform={`translate(${cx}, ${cy}) scale(${scale.toFixed(4)}) rotate(${rotDeg.toFixed(2)}) translate(${-cx}, ${-cy})`}>
        <path
          d={d}
          fill="rgba(56, 189, 248, 0.08)"
          stroke="#7DD3FC"
          strokeWidth={order >= 4 ? 1.8 : 2.8}
          strokeLinejoin="round"
          filter="url(#iceGlow)"
        />
      </g>
      <text
        x={cx}
        y={910}
        textAnchor="middle"
        fill="#94A3B8"
        fontSize="22"
        letterSpacing="5"
        fontFamily="DejaVu Serif, Georgia, serif"
      >
        ИТЕРАЦИЯ {order} • СЕГМЕНТОВ: {3 * Math.pow(4, order)}
      </text>
    </svg>
  );
};

/* ---------- Cinema Intro / Outro ---------- */
const CinemaTitleCard: React.FC<{ eyebrow: string; title: string; subtitle: string; frame: number; totalFrames: number }> = ({
  eyebrow,
  title,
  subtitle,
  frame,
  totalFrames,
}) => {
  const fadeIn = interpolate(frame, [0, 22], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [Math.max(24, totalFrames - 18), totalFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = fadeIn * fadeOut;
  const tracking = interpolate(frame, [0, totalFrames], [8, 16], { extrapolateRight: "clamp" });
  const ringScale = interpolate(frame, [0, totalFrames], [0.92, 1.06], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <ObsidianBackdrop frame={frame} accent="#F5C451" />
      <svg
        width="760"
        height="760"
        viewBox="0 0 760 760"
        style={{ position: "absolute", opacity: opacity * 0.35, transform: `scale(${ringScale})` }}
      >
        <circle cx="380" cy="380" r="310" fill="none" stroke="#F5C451" strokeWidth="1.2" />
        <circle cx="380" cy="380" r="240" fill="none" stroke="#7DD3FC" strokeWidth="0.9" strokeDasharray="4 8" />
        <polygon points="380,70 648,535 112,535" fill="none" stroke="#F5C451" strokeWidth="0.9" strokeOpacity="0.6" />
      </svg>

      <div style={{ opacity, textAlign: "center", maxWidth: 1450, zIndex: 2, padding: "0 80px" }}>
        <div
          style={{
            color: "#F5C451",
            fontSize: 22,
            letterSpacing: `${tracking * 0.55}px`,
            fontFamily: "DejaVu Serif, Georgia, serif",
            marginBottom: 28,
            textTransform: "uppercase",
          }}
        >
          {eyebrow}
        </div>
        <h1
          style={{
            color: "#F8F5EC",
            fontSize: 78,
            fontWeight: 400,
            lineHeight: 1.15,
            fontFamily: "DejaVu Serif, Georgia, serif",
            margin: "0 0 28px 0",
            textShadow: "0 8px 36px rgba(0,0,0,0.85)",
          }}
        >
          {title}
        </h1>
        <div style={{ width: 120, height: 1.5, background: "#F5C451", margin: "0 auto 26px auto", opacity: 0.7 }} />
        <p style={{ color: "#94A3B8", fontSize: 28, fontFamily: "DejaVu Sans, sans-serif", margin: 0 }}>{subtitle}</p>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Cinema Chapter Stage (Full-Bleed Art + Editorial Overlay + Cinema Subtitles) ---------- */
const CinemaChapterStage: React.FC<{ chapter: ChapterBundle; globalProgress: number; language: string }> = ({
  chapter,
  globalProgress,
  language,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ui = CINEMA_UI[language] || CINEMA_UI.ru;

  const beats: BeatBundle[] =
    chapter.beats && chapter.beats.length > 0
      ? chapter.beats
      : [
          {
            id: chapter.id,
            sceneId: chapter.id,
            subtitle: chapter.subtitle,
            formula: chapter.formula,
            takeaway: chapter.takeaway,
            visual: chapter.visual,
            startOffsetFrames: 0,
            durationFrames: chapter.narrationFrames,
            narrationFrames: chapter.narrationFrames,
            durationSeconds: chapter.durationSeconds,
            words: chapter.words,
          },
        ];

  const activeBeat =
    beats.find((b) => frame >= b.startOffsetFrames && frame < b.startOffsetFrames + b.durationFrames) ||
    beats[beats.length - 1];
  const beatFrame = Math.max(0, frame - activeBeat.startOffsetFrames);
  const progress = Math.min(1, Math.max(0, beatFrame / Math.max(1, activeBeat.narrationFrames)));
  const currentSec = beatFrame / fps;

  const contentFade = interpolate(beatFrame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const accent =
    activeBeat.visual.template === "koch_crystal"
      ? "#38BDF8"
      : activeBeat.visual.template === "fourier_epicycles"
        ? "#7DD3FC"
        : "#F5C451";

  const activeWordIdx = activeBeat.words.findIndex((w) => currentSec >= w.start && currentSec <= w.end + 0.25);
  const windowStart = Math.max(0, activeWordIdx >= 0 ? Math.floor(activeWordIdx / 8) * 8 : 0);
  const subtitleSlice = activeBeat.words.slice(windowStart, windowStart + 8);
  const romanNum = toRoman(chapter.index);

  return (
    <AbsoluteFill style={{ backgroundColor: "#030508" }}>
      <ObsidianBackdrop frame={frame + chapter.startFrame} accent={accent} />

      {/* Full-Bleed Kinetic Math Canvas */}
      {activeBeat.visual.template === "golden_phyllotaxis" ? (
        <GoldenPhyllotaxisCanvas progress={progress} frame={beatFrame} />
      ) : activeBeat.visual.template === "fourier_epicycles" ? (
        <FourierEpicyclesCanvas progress={progress} frame={beatFrame} />
      ) : activeBeat.visual.template === "koch_crystal" ? (
        <KochCrystalCanvas progress={progress} frame={beatFrame} />
      ) : (
        <div
          style={{
            position: "absolute",
            left: 88,
            top: 220,
            width: 960,
            height: 620,
            opacity: contentFade,
            filter: "drop-shadow(0 0 28px rgba(56, 189, 248, 0.16))",
          }}
        >
          <MathVisuals visual={activeBeat.visual} progress={progress} language={language} />
        </div>
      )}

      {/* Whisper-quiet hairline global progress bar at very top */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 3, background: "rgba(255,255,255,0.06)" }}>
        <div style={{ width: `${(globalProgress * 100).toFixed(2)}%`, height: "100%", background: accent }} />
      </div>

      {/* Editorial Top-Left Chapter Marker (No box, pure museum typography) */}
      <div style={{ position: "absolute", top: 52, left: 72, zIndex: 3, opacity: contentFade }}>
        <div
          style={{
            color: accent,
            fontSize: 18,
            letterSpacing: 6,
            fontFamily: "DejaVu Serif, Georgia, serif",
            marginBottom: 10,
          }}
        >
          {ui.chapter} {romanNum} · {chapter.badge}
        </div>
        <div
          style={{
            color: "#F8F5EC",
            fontSize: 34,
            fontWeight: 400,
            fontFamily: "DejaVu Serif, Georgia, serif",
          }}
        >
          {chapter.title}
        </div>
      </div>

      {/* Right-Side Borderless Floating Equation & Editorial Thesis */}
      <div
        style={{
          position: "absolute",
          right: 88,
          top: 250,
          width: 680,
          zIndex: 3,
          display: "flex",
          flexDirection: "column",
          gap: 36,
          opacity: contentFade,
        }}
      >
        <div style={{ borderLeft: `2px solid ${accent}`, paddingLeft: 32 }}>
          <div
            style={{
              color: "#94A3B8",
              fontSize: 20,
              letterSpacing: 3,
              textTransform: "uppercase",
              fontFamily: "DejaVu Sans, sans-serif",
              marginBottom: 14,
            }}
          >
            {activeBeat.subtitle}
          </div>
          <FloatingFormula latex={activeBeat.formula} opacity={contentFade} />
        </div>

        <p
          style={{
            color: "#CBD5E1",
            fontSize: 28,
            lineHeight: 1.5,
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontStyle: "italic",
            margin: 0,
            paddingLeft: 34,
            textShadow: "0 2px 16px rgba(0,0,0,0.95)",
          }}
        >
          {activeBeat.takeaway}
        </p>
      </div>

      {/* Borderless Cinema Subtitles at Bottom */}
      <div
        style={{
          position: "absolute",
          bottom: 54,
          left: 120,
          right: 120,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          gap: 11,
          zIndex: 4,
        }}
      >
        {subtitleSlice.length > 0 ? (
          subtitleSlice.map((w, i) => {
            const isActive = currentSec >= w.start && currentSec <= w.end + 0.15;
            return (
              <span
                key={`${windowStart + i}-${w.word}`}
                style={{
                  color: isActive ? "#F5C451" : "#F1F5F9",
                  fontSize: 30,
                  fontWeight: isActive ? 700 : 400,
                  fontFamily: "DejaVu Sans, sans-serif",
                  textShadow: "0 3px 16px rgba(0, 0, 0, 0.98), 0 0 8px rgba(0,0,0,0.9)",
                }}
              >
                {w.word}
              </span>
            );
          })
        ) : (
          <span
            style={{
              color: "#94A3B8",
              fontSize: 24,
              fontFamily: "DejaVu Serif, Georgia, serif",
              fontStyle: "italic",
            }}
          >
            {activeBeat.subtitle}
          </span>
        )}
      </div>
    </AbsoluteFill>
  );
};

export const AksiomaCinema: React.FC<AnthologyBundle> = (props) => {
  const frame = useCurrentFrame();
  const globalProgress = Math.min(1, Math.max(0, frame / Math.max(1, props.totalFrames)));
  const ui = CINEMA_UI[props.language] || CINEMA_UI.ru;

  return (
    <AbsoluteFill style={{ backgroundColor: "#030508" }}>
      <Sequence from={0} durationInFrames={props.introFrames}>
        <CinemaTitleCard
          eyebrow={ui.eyebrow}
          title={props.title}
          subtitle={props.subtitle}
          frame={frame}
          totalFrames={props.introFrames}
        />
      </Sequence>

      {props.chapters.map((ch) => (
        <React.Fragment key={ch.id}>
          <Sequence from={ch.startFrame} durationInFrames={ch.cardFrames}>
            <CinemaTitleCard
              eyebrow={`${ui.chapter} ${toRoman(ch.index)} · ${ch.badge}`}
              title={ch.title}
              subtitle={ch.subtitle}
              frame={Math.max(0, frame - ch.startFrame)}
              totalFrames={ch.cardFrames}
            />
          </Sequence>
          <Sequence from={ch.startFrame + ch.cardFrames} durationInFrames={ch.durationFrames - ch.cardFrames}>
            <CinemaChapterStage chapter={ch} globalProgress={globalProgress} language={props.language} />
          </Sequence>
        </React.Fragment>
      ))}

      <Sequence from={props.totalFrames - props.outroFrames} durationInFrames={props.outroFrames}>
        <CinemaTitleCard
          eyebrow="FINIS"
          title={ui.outroTitle}
          subtitle={ui.outroSub}
          frame={Math.max(0, frame - (props.totalFrames - props.outroFrames))}
          totalFrames={props.outroFrames}
        />
      </Sequence>
    </AbsoluteFill>
  );
};
