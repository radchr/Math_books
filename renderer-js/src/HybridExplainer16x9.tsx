import React from "react";
import katex from "katex";
import "katex/dist/katex.min.css";
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { AnthologyBundle, ChapterBundle } from "./types";

type WordTimestamp = ChapterBundle["words"][number];

const FONT_DISPLAY = "Noto Sans, DejaVu Sans, sans-serif";
const FONT_MONO = "DejaVu Sans Mono, monospace";

const FloatingLatex: React.FC<{ latex: string; fontSize?: number }> = ({ latex, fontSize = 36 }) => {
  if (!latex.trim()) return null;
  let html = "";
  try {
    html = katex.renderToString(latex, { displayMode: true, throwOnError: false, strict: false });
  } catch {
    html = latex;
  }
  return (
    <div
      style={{
        color: "#F8FAFC",
        fontSize,
        textShadow: "0 4px 24px rgba(0, 0, 0, 0.95)",
      }}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
};

/* ---------- Modern Kinetic Highlight-Pill Subtitles (16:9 Widescreen) ---------- */
const KineticWidescreenSubtitles: React.FC<{ words: WordTimestamp[]; currentSec: number; fps: number }> = ({
  words,
  currentSec,
  fps,
}) => {
  if (!words.length) return null;
  let activeIdx = words.findIndex((w) => currentSec >= w.start && currentSec <= w.end + 0.24);
  if (activeIdx < 0) {
    for (let i = words.length - 1; i >= 0; i--) {
      if (currentSec >= words[i].start) {
        activeIdx = i;
        break;
      }
    }
  }
  if (activeIdx < 0) activeIdx = 0;

  const chunkStart = Math.floor(activeIdx / 6) * 6;
  const slice = words.slice(chunkStart, chunkStart + 6);

  return (
    <div
      style={{
        position: "absolute",
        bottom: 46,
        left: 110,
        right: 110,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        flexWrap: "wrap",
        gap: "8px 14px",
        zIndex: 25,
      }}
    >
      {slice.map((w, idx) => {
        const isActive = currentSec >= w.start && currentSec <= w.end + 0.22;
        const ageFrames = Math.max(0, Math.round((currentSec - w.start) * fps));
        const pop = isActive ? spring({ frame: ageFrames, fps, config: { damping: 14, stiffness: 280 } }) : 1;
        const scale = isActive ? interpolate(pop, [0, 1], [0.94, 1.05]) : 1.0;

        return (
          <span
            key={`${chunkStart + idx}-${w.word}`}
            style={{
              display: "inline-block",
              fontFamily: FONT_DISPLAY,
              fontWeight: 900,
              fontSize: 40,
              lineHeight: 1.1,
              letterSpacing: "-0.3px",
              padding: isActive ? "4px 16px" : "4px 4px",
              borderRadius: 12,
              background: isActive ? "#F5C451" : "transparent",
              color: isActive ? "#050914" : "#F8FAFC",
              transform: `scale(${scale.toFixed(3)})`,
              boxShadow: isActive ? "0 8px 26px rgba(245, 196, 81, 0.35)" : "none",
              textShadow: isActive ? "none" : "0 4px 16px rgba(0, 0, 0, 0.96)",
            }}
          >
            {w.word}
          </span>
        );
      })}
    </div>
  );
};

/* ---------- Modern Editorial Intro / Outro Card ---------- */
const HybridTitleCard: React.FC<{
  eyebrow: string;
  title: string;
  subtitle: string;
  chapterTags?: string[];
  accent?: string;
}> = ({ eyebrow, title, subtitle, chapterTags = [], accent = "#F5C451" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 150 } });

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 28% 35%, #0F1E36 0%, #040812 72%)",
        justifyContent: "center",
        padding: "0 130px",
      }}
    >
      {/* Subtle architectural grid */}
      <svg width="1920" height="1080" style={{ position: "absolute", inset: 0, opacity: 0.14 }}>
        <defs>
          <pattern id="hybGrid" width="80" height="80" patternUnits="userSpaceOnUse">
            <path d="M 80 0 L 0 0 0 80" fill="none" stroke="#94A3B8" strokeWidth="0.8" />
          </pattern>
        </defs>
        <rect width="1920" height="1080" fill="url(#hybGrid)" />
      </svg>

      <div
        style={{
          position: "relative",
          zIndex: 2,
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [32, 0]).toFixed(1)}px)`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 22 }}>
          <div style={{ width: 12, height: 12, borderRadius: 99, background: accent, boxShadow: `0 0 16px ${accent}` }} />
          <span
            style={{
              color: accent,
              fontFamily: FONT_MONO,
              fontSize: 22,
              fontWeight: 700,
              letterSpacing: 5,
              textTransform: "uppercase",
            }}
          >
            {eyebrow}
          </span>
        </div>

        <h1
          style={{
            color: "#F8FAFC",
            fontFamily: FONT_DISPLAY,
            fontSize: 84,
            fontWeight: 900,
            letterSpacing: "-2.5px",
            lineHeight: 1.04,
            margin: 0,
            maxWidth: 1460,
          }}
        >
          {title}
        </h1>

        {subtitle && (
          <p
            style={{
              color: "#94A3B8",
              fontFamily: FONT_DISPLAY,
              fontSize: 32,
              fontWeight: 500,
              marginTop: 24,
              maxWidth: 1180,
            }}
          >
            {subtitle}
          </p>
        )}

        {chapterTags.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", gap: 14, marginTop: 44 }}>
            {chapterTags.map((tag, i) => (
              <div
                key={i}
                style={{
                  backdropFilter: "blur(12px)",
                  background: "rgba(15, 23, 42, 0.72)",
                  border: "1px solid rgba(255,255,255,0.14)",
                  borderLeft: `4px solid ${i % 2 === 0 ? "#38BDF8" : "#F5C451"}`,
                  borderRadius: 10,
                  padding: "10px 20px",
                  color: "#E2E8F0",
                  fontFamily: FONT_MONO,
                  fontSize: 18,
                  fontWeight: 700,
                  letterSpacing: 1.5,
                }}
              >
                {String(i + 1).padStart(2, "0")} // {tag}
              </div>
            ))}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Hybrid 16:9 Chapter Stage (Comic / Blender 3D + Frosted Glass Editorial HUD) ---------- */
const HybridChapterStage: React.FC<{ chapter: ChapterBundle; globalProgress: number }> = ({
  chapter,
  globalProgress,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;
  const params = (chapter.visual.params || {}) as Record<string, unknown>;

  const mediaType = String(params.mediaType || "image"); // "image" | "video"
  const mediaFile = String(params.media || "hybrid_demo/comic_robot.jpg");
  const accent = String(params.accent || "#F5C451");
  const heroStat = String(params.heroStat || "");
  const heroLabel = String(params.heroLabel || "");
  const compareLeft = params.compareLeft as { label: string; value: string; color?: string } | undefined;
  const compareRight = params.compareRight as { label: string; value: string; color?: string } | undefined;

  const zoom = interpolate(frame, [0, Math.max(1, chapter.narrationFrames)], [1.0, 1.08], {
    extrapolateRight: "clamp",
  });
  const hudEnter = spring({ frame: Math.max(0, frame - 6), fps, config: { damping: 16, stiffness: 160 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#040812", overflow: "hidden" }}>
      {/* Left/Full-bleed visual media: Comic Art OR Real Blender 3D EEVEE Clip */}
      <AbsoluteFill style={{ transform: mediaType === "image" ? `scale(${zoom.toFixed(4)})` : "none" }}>
        {mediaType === "video" ? (
          <OffthreadVideo
            src={staticFile(mediaFile)}
            playbackRate={0.65}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        ) : (
          <Img
            src={staticFile(mediaFile)}
            style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "35% 42%" }}
          />
        )}
      </AbsoluteFill>

      {/* Directional dark editorial scrim: keeps art crisp on left, guarantees ultra-readable HUD on right & bottom */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "linear-gradient(90deg, rgba(4,8,18,0.18) 0%, rgba(4,8,18,0.42) 48%, rgba(4,8,18,0.92) 72%, rgba(4,8,18,0.97) 100%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "linear-gradient(180deg, rgba(4,8,18,0.72) 0%, rgba(4,8,18,0.0) 22%, rgba(4,8,18,0.0) 72%, rgba(4,8,18,0.94) 100%)",
        }}
      />

      {/* Top hairline global progress */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 4, background: "rgba(255,255,255,0.1)", zIndex: 30 }}>
        <div style={{ width: `${(globalProgress * 100).toFixed(2)}%`, height: "100%", background: accent }} />
      </div>

      {/* Minimalist Editorial Top Broadcast Bar */}
      <div
        style={{
          position: "absolute",
          top: 38,
          left: 64,
          right: 64,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          zIndex: 20,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <div style={{ width: 10, height: 10, borderRadius: 99, background: accent, boxShadow: `0 0 12px ${accent}` }} />
          <span style={{ color: "#E2E8F0", fontFamily: FONT_MONO, fontSize: 18, fontWeight: 700, letterSpacing: 3.5 }}>
            {String(chapter.index).padStart(2, "0")} / {String(chapter.totalChapters).padStart(2, "0")} // {chapter.badge}
          </span>
        </div>
        <span style={{ color: "#94A3B8", fontFamily: FONT_MONO, fontSize: 17, letterSpacing: 2.5 }}>
          EVERY SHOT EXPLAINED BY PHYSICS
        </span>
      </div>

      {/* Right-Side Modern Editorial Telemetry Panel (No clunky boxes!) */}
      <div
        style={{
          position: "absolute",
          top: 128,
          right: 72,
          width: 740,
          zIndex: 15,
          opacity: hudEnter,
          transform: `translateX(${interpolate(hudEnter, [0, 1], [36, 0]).toFixed(1)}px)`,
          display: "flex",
          flexDirection: "column",
          gap: 28,
        }}
      >
        {/* Chapter Title */}
        <div style={{ borderLeft: `5px solid ${accent}`, paddingLeft: 26 }}>
          <div
            style={{
              color: accent,
              fontFamily: FONT_MONO,
              fontSize: 19,
              fontWeight: 700,
              letterSpacing: 3.5,
              textTransform: "uppercase",
            }}
          >
            {chapter.subtitle}
          </div>
          <div
            style={{
              color: "#F8FAFC",
              fontFamily: FONT_DISPLAY,
              fontSize: 54,
              fontWeight: 900,
              letterSpacing: "-1.5px",
              lineHeight: 1.08,
              marginTop: 8,
            }}
          >
            {chapter.title}
          </div>
        </div>

        {/* Giant Borderless Hero Stat */}
        {heroStat && (
          <div style={{ display: "flex", alignItems: "baseline", gap: 22, paddingLeft: 30 }}>
            <span
              style={{
                color: accent,
                fontFamily: FONT_DISPLAY,
                fontSize: 106,
                fontWeight: 900,
                letterSpacing: "-4px",
                lineHeight: 0.92,
                textShadow: `0 0 36px ${accent}55`,
              }}
            >
              {heroStat}
            </span>
            {heroLabel && (
              <span
                style={{
                  color: "#CBD5E1",
                  fontFamily: FONT_MONO,
                  fontSize: 20,
                  fontWeight: 700,
                  letterSpacing: 2.5,
                  textTransform: "uppercase",
                }}
              >
                {heroLabel}
              </span>
            )}
          </div>
        )}

        {/* Frosted Glass Comparison Strip */}
        {compareLeft && compareRight && (
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: 18,
              paddingLeft: 30,
            }}
          >
            {[compareLeft, compareRight].map((item, idx) => (
              <div
                key={idx}
                style={{
                  backdropFilter: "blur(16px)",
                  background: "rgba(15, 23, 42, 0.62)",
                  border: "1px solid rgba(255,255,255,0.12)",
                  borderLeft: `4px solid ${item.color || accent}`,
                  borderRadius: 14,
                  padding: "16px 22px",
                }}
              >
                <div style={{ color: "#94A3B8", fontFamily: FONT_MONO, fontSize: 15, letterSpacing: 2 }}>
                  {item.label}
                </div>
                <div
                  style={{
                    color: item.color || "#F8FAFC",
                    fontFamily: FONT_DISPLAY,
                    fontSize: 38,
                    fontWeight: 900,
                    marginTop: 6,
                  }}
                >
                  {item.value}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Borderless Floating KaTeX Formula */}
        {chapter.formula && (
          <div style={{ paddingLeft: 30 }}>
            <FloatingLatex latex={chapter.formula} fontSize={34} />
          </div>
        )}

        {/* Concise Editorial Takeaway */}
        <p
          style={{
            color: "#CBD5E1",
            fontFamily: FONT_DISPLAY,
            fontSize: 25,
            lineHeight: 1.42,
            margin: 0,
            paddingLeft: 30,
          }}
        >
          {chapter.takeaway}
        </p>
      </div>

      {/* Whisper Word-Synced Kinetic Highlight-Pill Subtitles */}
      <KineticWidescreenSubtitles words={chapter.words} currentSec={currentSec} fps={fps} />
    </AbsoluteFill>
  );
};

export const HybridExplainer16x9: React.FC<AnthologyBundle> = (props) => {
  const frame = useCurrentFrame();
  const globalProgress = Math.min(1, Math.max(0, frame / Math.max(1, props.totalFrames)));
  const chapterTags = props.chapters.map((c) => c.badge);

  return (
    <AbsoluteFill style={{ backgroundColor: "#040812" }}>
      <Sequence from={0} durationInFrames={props.introFrames}>
        <HybridTitleCard
          eyebrow="MATH_BOOKS // PHYSICS EXPLAINER"
          title={props.title}
          subtitle={props.subtitle}
          chapterTags={chapterTags}
          accent="#F5C451"
        />
      </Sequence>

      {props.chapters.map((ch) => (
        <React.Fragment key={ch.id}>
          <Sequence from={ch.startFrame} durationInFrames={ch.cardFrames}>
            <HybridTitleCard
              eyebrow={`SHOT ${String(ch.index).padStart(2, "0")} OF ${String(ch.totalChapters).padStart(2, "0")} // ${ch.badge}`}
              title={ch.title}
              subtitle={ch.subtitle}
              accent={String((ch.visual.params || {}).accent || "#38BDF8")}
            />
          </Sequence>
          <Sequence from={ch.startFrame + ch.cardFrames} durationInFrames={ch.durationFrames - ch.cardFrames}>
            <HybridChapterStage chapter={ch} globalProgress={globalProgress} />
          </Sequence>
        </React.Fragment>
      ))}

      <Sequence from={props.totalFrames - props.outroFrames} durationInFrames={props.outroFrames}>
        <HybridTitleCard
          eyebrow="SYMPY + NUMPY VERIFIED"
          title="Every Shot Is a Physics Trade-Off"
          subtitle="Which shot do you trust most with the game on the line?"
          accent="#34D399"
        />
      </Sequence>
    </AbsoluteFill>
  );
};
