import React from "react";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { AnthologyBundle, BeatBundle, ChapterBundle } from "./types";
import { FormulaBox } from "./components/FormulaBox";
import { MathVisuals } from "./components/MathVisuals";

const UI_TEXT: Record<string, { chapter: string; takeaway: string; outroTitle: string; outroSub: string }> = {
  uk: {
    chapter: "РОЗДІЛ",
    takeaway: "ГОЛОВНИЙ ВИСНОВОК",
    outroTitle: "Математика глибша за інтуїцію",
    outroSub: "Підписуйся — попереду нові доведені парадокси!",
  },
  en: {
    chapter: "CHAPTER",
    takeaway: "KEY TAKEAWAY",
    outroTitle: "Math Goes Deeper Than Intuition",
    outroSub: "Subscribe for more rigorously verified paradoxes!",
  },
  ru: {
    chapter: "ГЛАВА",
    takeaway: "ГЛАВНЫЙ ВЫВОД",
    outroTitle: "Математика глубже интуиции",
    outroSub: "Подписывайся — впереди новые доказанные парадоксы!",
  },
};

const IntroScreen: React.FC<{ title: string; subtitle: string; totalChapters: number }> = ({
  title,
  subtitle,
  totalChapters,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scale = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const opacity = interpolate(frame, [0, 18], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 35%, #162544 0%, #070D1A 75%)",
        justifyContent: "center",
        alignItems: "center",
        padding: 90,
        fontFamily: "DejaVu Sans, sans-serif",
      }}
    >
      <div style={{ opacity, transform: `scale(${scale})`, textAlign: "center", maxWidth: 1500 }}>
        <div
          style={{
            display: "inline-block",
            background: "rgba(52, 211, 153, 0.16)",
            border: "2px solid #34D399",
            borderRadius: 999,
            padding: "10px 28px",
            color: "#6EE7B7",
            fontSize: 26,
            fontWeight: 700,
            letterSpacing: 2,
            marginBottom: 34,
          }}
        >
          MATH_BOOKS • {totalChapters} ДОКАЗАННЫХ ПАРАДОКСОВ
        </div>
        <h1 style={{ color: "#F8FAFC", fontSize: 74, lineHeight: 1.15, margin: "0 0 28px 0" }}>{title}</h1>
        <p style={{ color: "#94A3B8", fontSize: 34, margin: 0 }}>{subtitle}</p>
      </div>
    </AbsoluteFill>
  );
};

const ChapterBumper: React.FC<{ chapter: ChapterBundle; language: string }> = ({ chapter, language }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 15, stiffness: 140 } });
  const ui = UI_TEXT[language] || UI_TEXT.ru;

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 45%, #13223D 0%, #070D1A 80%)",
        justifyContent: "center",
        alignItems: "center",
        fontFamily: "DejaVu Sans, sans-serif",
      }}
    >
      <div style={{ transform: `scale(${pop})`, textAlign: "center", maxWidth: 1400 }}>
        <div style={{ color: "#38BDF8", fontSize: 30, fontWeight: 700, letterSpacing: 3, marginBottom: 16 }}>
          {ui.chapter} {String(chapter.index).padStart(2, "0")} / {String(chapter.totalChapters).padStart(2, "0")} •{" "}
          {chapter.badge}
        </div>
        <h2 style={{ color: "#F8FAFC", fontSize: 66, margin: "0 0 22px 0" }}>{chapter.title}</h2>
        <div style={{ color: "#FACC15", fontSize: 32 }}>{chapter.subtitle}</div>
      </div>
    </AbsoluteFill>
  );
};

const ChapterStage: React.FC<{ chapter: ChapterBundle; globalProgress: number; language: string }> = ({
  chapter,
  globalProgress,
  language,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ui = UI_TEXT[language] || UI_TEXT.ru;

  // Support multi-beat chapters (for 5-20 min horizontal videos) with seamless fallback to single-beat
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

  // Build rolling subtitle window from verified Whisper word timestamps of the active beat
  const activeWordIdx = activeBeat.words.findIndex((w) => currentSec >= w.start && currentSec <= w.end + 0.25);
  const windowStart = Math.max(0, activeWordIdx >= 0 ? Math.floor(activeWordIdx / 9) * 9 : 0);
  const subtitleSlice = activeBeat.words.slice(windowStart, windowStart + 9);

  return (
    <AbsoluteFill
      style={{
        background: "#070D1A",
        fontFamily: "DejaVu Sans, sans-serif",
        padding: "44px 64px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
      }}
    >
      {/* Top Bar + Global Progress */}
      <div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
            <span
              style={{
                background: "#34D399",
                color: "#070D1A",
                fontWeight: 800,
                fontSize: 22,
                padding: "6px 18px",
                borderRadius: 999,
              }}
            >
              {String(chapter.index).padStart(2, "0")} / {String(chapter.totalChapters).padStart(2, "0")}
            </span>
            <span style={{ color: "#38BDF8", fontSize: 22, fontWeight: 700, letterSpacing: 1.5 }}>
              {chapter.badge}
            </span>
            <span style={{ color: "#F8FAFC", fontSize: 30, fontWeight: 700 }}>{chapter.title}</span>
          </div>
          <span style={{ color: "#64748B", fontSize: 20 }}>SymPy & ASR Verified</span>
        </div>
        <div style={{ width: "100%", height: 6, background: "#1E293B", borderRadius: 4, overflow: "hidden" }}>
          <div style={{ width: `${(globalProgress * 100).toFixed(2)}%`, height: "100%", background: "#38BDF8" }} />
        </div>
      </div>

      {/* Main 16:9 Split-Screen: Left Animated Visual (960x620) + Right Formula & Takeaway */}
      <div style={{ display: "flex", gap: 44, alignItems: "center", flex: 1, marginTop: 22 }}>
        <div style={{ flex: "0 0 960px" }}>
          <MathVisuals visual={activeBeat.visual} progress={progress} language={language} />
        </div>
        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 32 }}>
          <FormulaBox latex={activeBeat.formula} fontSize={40} />
          <div
            style={{
              background: "rgba(52, 211, 153, 0.12)",
              border: "2px solid #34D399",
              borderRadius: 20,
              padding: "26px 30px",
            }}
          >
            <div style={{ color: "#6EE7B7", fontSize: 20, fontWeight: 700, letterSpacing: 1.5, marginBottom: 12 }}>
              {ui.takeaway}
            </div>
            <div style={{ color: "#F8FAFC", fontSize: 30, lineHeight: 1.35, fontWeight: 600 }}>
              {activeBeat.takeaway}
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Whisper-Synced Subtitle Ribbon */}
      <div
        style={{
          height: 82,
          background: "rgba(15, 23, 42, 0.9)",
          border: "1px solid rgba(148, 163, 184, 0.25)",
          borderRadius: 16,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          padding: "0 32px",
          gap: 10,
          flexWrap: "nowrap",
          overflow: "hidden",
        }}
      >
        {subtitleSlice.length > 0 ? (
          subtitleSlice.map((w, i) => {
            const isActive = currentSec >= w.start && currentSec <= w.end + 0.15;
            return (
              <span
                key={`${windowStart + i}-${w.word}`}
                style={{
                  color: isActive ? "#FACC15" : "#E2E8F0",
                  fontSize: 28,
                  fontWeight: isActive ? 800 : 500,
                }}
              >
                {w.word}
              </span>
            );
          })
        ) : (
          <span style={{ color: "#94A3B8", fontSize: 24 }}>{activeBeat.subtitle}</span>
        )}
      </div>
    </AbsoluteFill>
  );
};

export const AnthologyVideo: React.FC<AnthologyBundle> = (props) => {
  const frame = useCurrentFrame();
  const globalProgress = Math.min(1, Math.max(0, frame / Math.max(1, props.totalFrames)));
  const ui = UI_TEXT[props.language] || UI_TEXT.ru;

  return (
    <AbsoluteFill style={{ backgroundColor: "#070D1A" }}>
      <Sequence from={0} durationInFrames={props.introFrames}>
        <IntroScreen title={props.title} subtitle={props.subtitle} totalChapters={props.chapters.length} />
      </Sequence>

      {props.chapters.map((ch) => (
        <React.Fragment key={ch.id}>
          <Sequence from={ch.startFrame} durationInFrames={ch.cardFrames}>
            <ChapterBumper chapter={ch} language={props.language} />
          </Sequence>
          <Sequence from={ch.startFrame + ch.cardFrames} durationInFrames={ch.durationFrames - ch.cardFrames}>
            <ChapterStage chapter={ch} globalProgress={globalProgress} language={props.language} />
          </Sequence>
        </React.Fragment>
      ))}

      <Sequence from={props.totalFrames - props.outroFrames} durationInFrames={props.outroFrames}>
        <IntroScreen title={ui.outroTitle} subtitle={ui.outroSub} totalChapters={props.chapters.length} />
      </Sequence>
    </AbsoluteFill>
  );
};
