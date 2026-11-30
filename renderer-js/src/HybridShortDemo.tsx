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

export interface HybridWord {
  start: number;
  end: number;
  word: string;
}

export interface HybridShortProps {
  fps: number;
  width: number;
  height: number;
  totalFrames: number;
  words: HybridWord[];
}

const FONT_DISPLAY = "Noto Sans, DejaVu Sans, sans-serif";
const FONT_MONO = "DejaVu Sans Mono, monospace";

const FloatingLatex: React.FC<{ latex: string; fontSize?: number }> = ({ latex, fontSize = 36 }) => {
  let html = "";
  try {
    html = katex.renderToString(latex, { displayMode: true, throwOnError: false, strict: false });
  } catch {
    html = latex;
  }
  return (
    <div
      style={{
        color: "#E2E8F0",
        fontSize,
        textShadow: "0 4px 24px rgba(0, 0, 0, 0.95)",
      }}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
};

/* ---------- 2026 Modern Kinetic Captions (Vox / Cleo Abram / Editorial Highlight Pill) ---------- */
const ModernKineticSubtitles: React.FC<{ words: HybridWord[]; currentSec: number; fps: number }> = ({
  words,
  currentSec,
  fps,
}) => {
  const cleanWords = words.map((w) => ({
    ...w,
    word: w.word.replace(/^дорожит/i, "дрожит"),
  }));
  let activeIdx = cleanWords.findIndex((w) => currentSec >= w.start && currentSec <= w.end + 0.25);
  if (activeIdx < 0) {
    for (let i = cleanWords.length - 1; i >= 0; i--) {
      if (currentSec >= cleanWords[i].start) {
        activeIdx = i;
        break;
      }
    }
  }
  if (activeIdx < 0) activeIdx = 0;

  // 3 words per crisp punchy line for modern 9:16 pacing
  const chunkStart = Math.floor(activeIdx / 3) * 3;
  const slice = cleanWords.slice(chunkStart, chunkStart + 3);

  return (
    <div
      style={{
        position: "absolute",
        bottom: 175,
        left: 64,
        right: 64,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        flexWrap: "wrap",
        gap: "10px 14px",
        zIndex: 20,
      }}
    >
      {slice.map((w, idx) => {
        const isActive = currentSec >= w.start && currentSec <= w.end + 0.22;
        const wordAgeFrames = Math.max(0, Math.round((currentSec - w.start) * fps));
        const pop = isActive
          ? spring({ frame: wordAgeFrames, fps, config: { damping: 14, stiffness: 280 } })
          : 1;
        const scale = isActive ? interpolate(pop, [0, 1], [0.92, 1.06]) : 1.0;

        return (
          <span
            key={`${chunkStart + idx}-${w.word}`}
            style={{
              display: "inline-block",
              fontFamily: FONT_DISPLAY,
              fontWeight: 900,
              fontSize: 54,
              lineHeight: 1.08,
              letterSpacing: "-0.5px",
              padding: isActive ? "6px 18px" : "6px 6px",
              borderRadius: 14,
              background: isActive ? "#F5C451" : "transparent",
              color: isActive ? "#050914" : "#F8FAFC",
              transform: `scale(${scale.toFixed(3)})`,
              boxShadow: isActive ? "0 10px 30px rgba(245, 196, 81, 0.35)" : "none",
              textShadow: isActive ? "none" : "0 4px 18px rgba(0, 0, 0, 0.95), 0 1px 3px rgba(0,0,0,0.9)",
            }}
          >
            {w.word}
          </span>
        );
      })}
    </div>
  );
};

/* ---------- Beat 1: Comic Kid + Borderless Editorial Glass Telemetry ---------- */
const BeatComicKid: React.FC<{ totalFrames: number }> = ({ totalFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const zoom = interpolate(frame, [0, totalFrames], [1.0, 1.09], { extrapolateRight: "clamp" });
  const shakeAmp = frame > 78 ? 5.5 : 0;
  const sx = Math.sin(frame * 1.9) * shakeAmp;
  const sy = Math.cos(frame * 2.3) * shakeAmp * 0.7;

  const t1 = spring({ frame: Math.max(0, frame - 108), fps, config: { damping: 16, stiffness: 180 } });
  const t2 = spring({ frame: Math.max(0, frame - 162), fps, config: { damping: 16, stiffness: 180 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#040914", overflow: "hidden" }}>
      <Img
        src={staticFile("hybrid_demo/comic_kid.jpg")}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${zoom}) translate(${sx.toFixed(1)}px, ${sy.toFixed(1)}px)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "linear-gradient(180deg, rgba(3,6,13,0.82) 0%, rgba(3,6,13,0.06) 24%, rgba(3,6,13,0.08) 70%, rgba(3,6,13,0.94) 100%)",
        }}
      />

      {/* Sleek Frosted Glass Editorial Metrics (No heavy neon borders!) */}
      {frame >= 108 && (
        <div
          style={{
            position: "absolute",
            top: 230,
            left: 64,
            opacity: t1,
            transform: `translateY(${interpolate(t1, [0, 1], [24, 0]).toFixed(1)}px)`,
            backdropFilter: "blur(18px)",
            background: "rgba(9, 15, 28, 0.56)",
            border: "1px solid rgba(255, 255, 255, 0.14)",
            borderLeft: "5px solid #38BDF8",
            borderRadius: 16,
            padding: "18px 28px",
            boxShadow: "0 18px 40px rgba(0, 0, 0, 0.45)",
          }}
        >
          <div
            style={{
              color: "#F8FAFC",
              fontSize: 64,
              fontWeight: 900,
              fontFamily: FONT_DISPLAY,
              letterSpacing: "-2px",
              lineHeight: 1,
            }}
          >
            ±0.8°
          </div>
          <div
            style={{
              color: "#7DD3FC",
              fontSize: 18,
              fontWeight: 700,
              fontFamily: FONT_MONO,
              letterSpacing: 3,
              marginTop: 8,
            }}
          >
            ANGLE DRIFT
          </div>
        </div>
      )}

      {frame >= 162 && (
        <div
          style={{
            position: "absolute",
            top: 230,
            right: 64,
            opacity: t2,
            transform: `translateY(${interpolate(t2, [0, 1], [24, 0]).toFixed(1)}px)`,
            backdropFilter: "blur(18px)",
            background: "rgba(9, 15, 28, 0.56)",
            border: "1px solid rgba(255, 255, 255, 0.14)",
            borderLeft: "5px solid #F5C451",
            borderRadius: 16,
            padding: "18px 28px",
            boxShadow: "0 18px 40px rgba(0, 0, 0, 0.45)",
          }}
        >
          <div
            style={{
              color: "#F8FAFC",
              fontSize: 64,
              fontWeight: 900,
              fontFamily: FONT_DISPLAY,
              letterSpacing: "-2px",
              lineHeight: 1,
            }}
          >
            ±0.5%
          </div>
          <div
            style={{
              color: "#FDE68A",
              fontSize: 18,
              fontWeight: 700,
              fontFamily: FONT_MONO,
              letterSpacing: 3,
              marginTop: 8,
            }}
          >
            SPEED DRIFT
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ---------- Beat 2: Comic Robot + Modern Kinetic Editorial Slash-Stamp ---------- */
const BeatComicRobot: React.FC<{ totalFrames: number }> = ({ totalFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const zoom = interpolate(frame, [0, totalFrames], [1.02, 1.13], { extrapolateRight: "clamp" });
  const isCrash = frame >= 88;
  const shake = isCrash ? Math.max(0, 18 - (frame - 88) * 0.7) : 0;
  const sx = Math.sin(frame * 3.7) * shake;
  const sy = Math.cos(frame * 4.1) * shake;
  const slam = spring({ frame: Math.max(0, frame - 88), fps, config: { damping: 11, stiffness: 260 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#040914", overflow: "hidden" }}>
      <Img
        src={staticFile("hybrid_demo/comic_robot.jpg")}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${zoom}) translate(${sx.toFixed(1)}px, ${sy.toFixed(1)}px)`,
          filter: isCrash ? "contrast(1.14) saturate(1.18)" : "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: isCrash
            ? "radial-gradient(circle at 50% 45%, rgba(244,63,94,0.22) 0%, rgba(3,6,13,0.85) 92%)"
            : "linear-gradient(180deg, rgba(3,6,13,0.78) 0%, rgba(3,6,13,0.06) 26%, rgba(3,6,13,0.94) 100%)",
        }}
      />

      {/* Full-width Editorial Kinetic Impact Strip (No dated rounded box!) */}
      {isCrash && (
        <div
          style={{
            position: "absolute",
            top: 235,
            left: -40,
            right: -40,
            transform: `rotate(-3deg) scale(${interpolate(slam, [0, 1], [1.25, 1.0]).toFixed(3)})`,
            opacity: slam,
            background: "linear-gradient(90deg, rgba(225,29,72,0.96) 0%, rgba(190,18,60,0.92) 100%)",
            padding: "22px 80px",
            boxShadow: "0 24px 60px rgba(225, 29, 72, 0.45)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
          }}
        >
          <div
            style={{
              color: "#FFFFFF",
              fontSize: 64,
              fontWeight: 900,
              fontFamily: FONT_DISPLAY,
              letterSpacing: "-1.5px",
              lineHeight: 1.0,
            }}
          >
            СБОЙ 41.8°
          </div>
          <div
            style={{
              color: "rgba(255, 255, 255, 0.88)",
              fontSize: 21,
              fontWeight: 700,
              fontFamily: FONT_MONO,
              letterSpacing: 3.5,
              marginTop: 8,
            }}
          >
            MARGIN 2.0 CM // RIM CLANK
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

/* ---------- Beat 3: Blender 3D Fly-Through + Borderless Cinema HUD ---------- */
const BeatBlender3D: React.FC<{ totalFrames: number }> = ({ totalFrames }) => {
  const frame = useCurrentFrame();
  const dropVal = interpolate(frame, [28, 72], [100.0, 14.5], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const barWidth = interpolate(frame, [28, 72], [100, 14.5], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const fade = interpolate(frame, [0, 14], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#040914", overflow: "hidden" }}>
      <OffthreadVideo
        src={staticFile("hybrid_demo/broll_arc_3d.mp4")}
        playbackRate={0.55}
        muted
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "linear-gradient(180deg, rgba(3,6,13,0.85) 0%, rgba(3,6,13,0.06) 32%, rgba(3,6,13,0.08) 66%, rgba(3,6,13,0.95) 100%)",
        }}
      />

      {/* Borderless Cinema Giant Stat + Hairline Progress + Floating KaTeX */}
      <div
        style={{
          position: "absolute",
          top: 205,
          left: 72,
          right: 72,
          opacity: fade,
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-end",
          }}
        >
          <div>
            <div
              style={{
                color: "#94A3B8",
                fontSize: 20,
                fontWeight: 700,
                fontFamily: FONT_MONO,
                letterSpacing: 3.5,
              }}
            >
              CLEAN SWISH RATE
            </div>
            <div
              style={{
                color: "#F8FAFC",
                fontSize: 34,
                fontWeight: 800,
                fontFamily: FONT_DISPLAY,
                marginTop: 4,
              }}
            >
              Плоский бросок 41.8°
            </div>
          </div>
          <div
            style={{
              color: "#FB7185",
              fontSize: 108,
              fontWeight: 900,
              fontFamily: FONT_DISPLAY,
              letterSpacing: "-4px",
              lineHeight: 0.9,
              textShadow: "0 0 36px rgba(251, 113, 133, 0.4)",
            }}
          >
            {dropVal.toFixed(1)}%
          </div>
        </div>

        {/* Ultra-sleek 8px hairline progress bar */}
        <div
          style={{
            width: "100%",
            height: 8,
            background: "rgba(255, 255, 255, 0.12)",
            borderRadius: 99,
            overflow: "hidden",
            marginTop: 22,
          }}
        >
          <div
            style={{
              width: `${barWidth.toFixed(1)}%`,
              height: "100%",
              background: "linear-gradient(90deg, #F43F5E 0%, #FB923C 100%)",
              boxShadow: "0 0 18px rgba(244, 63, 94, 0.7)",
            }}
          />
        </div>

        {/* Borderless Floating KaTeX */}
        <div style={{ marginTop: 20, display: "flex", justifyContent: "flex-start" }}>
          <FloatingLatex latex={"|x_{\\text{err}}| < R_{\\text{rim}} - \\frac{r_{\\text{ball}}}{\\sin \\alpha}"} fontSize={32} />
        </div>
      </div>

      {/* Minimalist Editorial Legend Strip above subtitles (hairline accents, no heavy boxes) */}
      <div
        style={{
          position: "absolute",
          bottom: 390,
          left: 72,
          right: 72,
          display: "flex",
          justifyContent: "space-between",
          opacity: fade,
        }}
      >
        <div style={{ borderLeft: "4px solid #FB7185", paddingLeft: 16 }}>
          <div style={{ color: "#FDA4AF", fontSize: 18, fontFamily: FONT_MONO, letterSpacing: 2 }}>41.8° ROBOT</div>
          <div style={{ color: "#F8FAFC", fontSize: 36, fontWeight: 900, fontFamily: FONT_DISPLAY }}>14.5%</div>
        </div>
        <div style={{ borderRight: "4px solid #34D399", paddingRight: 16, textAlign: "right" }}>
          <div style={{ color: "#6EE7B7", fontSize: 18, fontFamily: FONT_MONO, letterSpacing: 2 }}>54.1° EVOLVED</div>
          <div style={{ color: "#F5C451", fontSize: 36, fontWeight: 900, fontFamily: FONT_DISPLAY }}>56.4%</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const HybridShortDemo: React.FC<HybridShortProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentSec = frame / fps;
  const globalProg = Math.min(1, frame / Math.max(1, props.totalFrames));

  const beat1End = 219;
  const beat2End = 353;

  return (
    <AbsoluteFill style={{ backgroundColor: "#040914" }}>
      <Sequence from={0} durationInFrames={beat1End}>
        <BeatComicKid totalFrames={beat1End} />
      </Sequence>
      <Sequence from={beat1End} durationInFrames={beat2End - beat1End}>
        <BeatComicRobot totalFrames={beat2End - beat1End} />
      </Sequence>
      <Sequence from={beat2End} durationInFrames={Math.max(1, props.totalFrames - beat2End)}>
        <BeatBlender3D totalFrames={Math.max(1, props.totalFrames - beat2End)} />
      </Sequence>

      {/* Hairline progress bar */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 5, background: "rgba(255,255,255,0.1)", zIndex: 30 }}>
        <div style={{ width: `${(globalProg * 100).toFixed(2)}%`, height: "100%", background: "#F5C451" }} />
      </div>

      {/* Minimalist Editorial Top Broadcast Header (Replaces clunky oval pill!) */}
      <div
        style={{
          position: "absolute",
          top: 76,
          left: 64,
          right: 64,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          zIndex: 25,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <div
            style={{
              width: 10,
              height: 10,
              borderRadius: 99,
              background: "#F5C451",
              boxShadow: "0 0 14px #F5C451",
            }}
          />
          <span
            style={{
              color: "#E2E8F0",
              fontFamily: FONT_MONO,
              fontSize: 22,
              fontWeight: 700,
              letterSpacing: 4,
            }}
          >
            MATH_BOOKS // LAB 03
          </span>
        </div>
        <span
          style={{
            color: "#94A3B8",
            fontFamily: FONT_MONO,
            fontSize: 20,
            letterSpacing: 2,
          }}
        >
          50,500 SIM
        </span>
      </div>

      {/* Modern Kinetic Highlight-Pill Subtitles */}
      <ModernKineticSubtitles words={props.words} currentSec={currentSec} fps={fps} />
    </AbsoluteFill>
  );
};
