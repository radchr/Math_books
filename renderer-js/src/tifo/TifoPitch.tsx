import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import rough from "roughjs";
import type { Drawable } from "roughjs/bin/core";
import {
  PITCH_H,
  PITCH_W,
  computePitchVoronoi,
  evalCamera,
  evalPath,
  isoPolygonPoints,
  pitchToIso,
} from "./iso";
import { PlayerSprite } from "./PlayerSprite";
import type { TifoScenario } from "./types";

const roughGen = rough.generator();

/** Convert a RoughJS Drawable into React SVG <path> elements */
function renderRoughDrawable(drawable: Drawable, keyPrefix: string): React.ReactNode[] {
  const paths = roughGen.toPaths(drawable);
  return paths.map((p, idx) => (
    <path
      key={`${keyPrefix}-${idx}`}
      d={p.d}
      fill={p.fill || "none"}
      stroke={p.stroke || "none"}
      strokeWidth={p.strokeWidth || 1.5}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  ));
}

/** Generate points along an arc in pitch space for center circle / penalty arcs */
function pitchArcPoints(
  cx: number,
  cy: number,
  r: number,
  startDeg: number,
  endDeg: number,
  steps = 36
): string {
  const pts: string[] = [];
  for (let i = 0; i <= steps; i++) {
    const a = ((startDeg + ((endDeg - startDeg) * i) / steps) * Math.PI) / 180;
    const { sx, sy } = pitchToIso(cx + Math.cos(a) * r, cy + Math.sin(a) * r, 0);
    pts.push(`${sx.toFixed(1)},${sy.toFixed(1)}`);
  }
  return pts.join(" ");
}

/** Classic Tifo Football top-down intro chalkboard (nod to tifo_15.jpg) */
const TifoIntroCard: React.FC<{ scenario: TifoScenario; frame: number }> = ({
  scenario,
  frame,
}) => {
  const fadeOut = interpolate(
    frame,
    [scenario.introFrames - 12, scenario.introFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const titleIn = interpolate(frame, [6, 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const titleY = interpolate(frame, [6, 20], [26, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const shiftProgress = interpolate(frame, [26, 54], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Mini top-down 4-3-3 -> 3-2-5 diagram coordinates inside intro card
  const lbX = interpolate(shiftProgress, [0, 1], [620, 790]);
  const lbY = interpolate(shiftProgress, [0, 1], [760, 685]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#5e7426", opacity: fadeOut }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        {/* Olive pitch base with subtle tonal geometric patches (Tifo signature) */}
        <rect x={0} y={0} width={1920} height={1080} fill="#667e2a" />
        <rect x={110} y={96} width={1700} height={888} fill="#7e9936" />
        {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
          <rect
            key={i}
            x={110 + i * 212.5}
            y={96}
            width={106}
            height={888}
            fill="#758f31"
            opacity={0.45}
          />
        ))}

        {/* Iconic Tifo yellow-dashed outer border */}
        <rect
          x={92}
          y={78}
          width={1736}
          height={924}
          rx={18}
          fill="none"
          stroke="#e8cf58"
          strokeWidth={10}
          strokeDasharray="16 14"
          strokeDashoffset={-frame * 1.2}
        />

        {/* Subtle center circle & halfway line */}
        <line x1={960} y1={96} x2={960} y2={984} stroke="rgba(255,255,255,0.22)" strokeWidth={4} />
        <circle cx={960} cy={540} r={145} fill="none" stroke="rgba(255,255,255,0.22)" strokeWidth={4} />

        {/* Animated formation teaser: 4-3-3 -> 3-2-5 */}
        <g opacity={0.9}>
          {/* Dashed arrow showing LB tucking inside */}
          <line
            x1={620}
            y1={760}
            x2={lbX}
            y2={lbY}
            stroke="#f2c94c"
            strokeWidth={5}
            strokeDasharray="10 8"
          />
          {/* Back-3 static markers */}
          {[
            [620, 560],
            [620, 640],
            [620, 480],
          ].map(([x, y], idx) => (
            <circle key={idx} cx={x} cy={y} r={14} fill="#c9382e" stroke="#f5f3ec" strokeWidth={3} />
          ))}
          {/* #6 pivot */}
          <circle cx={790} cy={595} r={14} fill="#c9382e" stroke="#f5f3ec" strokeWidth={3} />
          {/* Inverted LB (#3) */}
          <circle cx={lbX} cy={lbY} r={18} fill="#f2c94c" stroke="#1b1f17" strokeWidth={3.5} />
          <text
            x={lbX}
            y={lbY + 5}
            textAnchor="middle"
            fill="#1b1f17"
            fontFamily="DejaVu Sans, sans-serif"
            fontWeight={900}
            fontSize={14}
          >
            3
          </text>

          {/* Formation text transformation */}
          <text
            x={1120}
            y={650}
            fill="#f5f3ec"
            fontFamily="DejaVu Sans, sans-serif"
            fontWeight={900}
            fontSize={52}
            letterSpacing="0.06em"
            opacity={0.92}
          >
            4-3-3  →  3-2-5
          </text>
          <text
            x={1120}
            y={694}
            fill="#e8cf58"
            fontFamily="DejaVu Sans, sans-serif"
            fontWeight={700}
            fontSize={22}
            letterSpacing="0.14em"
          >
            BOX MIDFIELD GEOMETRY
          </text>
        </g>

        {/* Main Editorial Title */}
        <g transform={`translate(0, ${titleY})`} opacity={titleIn}>
          <rect
            x={170}
            y={175}
            width={430}
            height={52}
            rx={6}
            fill="#1c2216"
            stroke="#e8cf58"
            strokeWidth={3}
            strokeDasharray="9 6"
          />
          <text
            x={385}
            y={209}
            textAnchor="middle"
            fill="#e8cf58"
            fontFamily="DejaVu Sans, sans-serif"
            fontWeight={800}
            fontSize={22}
            letterSpacing="0.16em"
          >
            TACTICS EXPLAINED
          </text>

          <text
            x={170}
            y={325}
            fill="#f8f6ef"
            fontFamily="DejaVu Sans, sans-serif"
            fontWeight={900}
            fontSize={86}
            letterSpacing="-0.02em"
          >
            {scenario.title}
          </text>
          <text
            x={170}
            y={395}
            fill="#e5ebcf"
            fontFamily="DejaVu Sans, sans-serif"
            fontWeight={500}
            fontSize={34}
          >
            {scenario.subtitle}
          </text>
        </g>

        {/* Top-right brand mark */}
        <text
          x={1825}
          y={62}
          textAnchor="end"
          fill="#f2d65c"
          fontFamily="DejaVu Sans, sans-serif"
          fontWeight={900}
          fontSize={42}
          letterSpacing="-0.03em"
        >
          {scenario.brandTag}
        </text>
      </svg>
    </AbsoluteFill>
  );
};

export const TifoBoard: React.FC<{ scenario: TifoScenario }> = ({ scenario }) => {
  const frame = useCurrentFrame();

  // 6-fps line-boil seed for authentic hand-drawn RoughJS feel
  const boilSeed = Math.floor(frame / 4) + 1;

  // Evaluate camera pan/zoom
  const cam = evalCamera(scenario.camera, frame);
  const camIso = pitchToIso(cam.focusX, cam.focusY, 0);
  const tx = 960 - camIso.sx * cam.zoom;
  const ty = 540 - camIso.sy * cam.zoom;

  // Evaluate all players + sort back-to-front by isometric sy for correct overlap
  const evaluatedPlayers = scenario.players.map((p) => {
    const pos = evalPath(p.keyframes, frame);
    const iso = pitchToIso(pos.x, pos.y, 0);
    return { ...p, ...pos, ...iso };
  });

  const sortedPlayers = [...evaluatedPlayers].sort((a, b) => a.sy - b.sy);

  // Evaluate ball
  const ballPos = evalPath(scenario.ball, frame);
  const ballGround = pitchToIso(ballPos.x, ballPos.y, 0);
  const ballIso = pitchToIso(ballPos.x, ballPos.y, ballPos.z);

  // Active spotlight (if any)
  const activeSpotlight = scenario.spotlights.find(
    (s) => frame >= s.startFrame && frame <= s.endFrame
  );
  const spotlightAlpha = activeSpotlight
    ? interpolate(
        frame,
        [
          activeSpotlight.startFrame,
          activeSpotlight.startFrame + 12,
          activeSpotlight.endFrame - 12,
          activeSpotlight.endFrame,
        ],
        [0, activeSpotlight.dimOpacity ?? 0.56, activeSpotlight.dimOpacity ?? 0.56, 0],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
      )
    : 0;

  // Voronoi pitch-control window
  const vw = scenario.voronoiWindow;
  const voronoiOpacity =
    vw && frame >= vw.startFrame && frame <= vw.endFrame
      ? interpolate(
          frame,
          [vw.startFrame, vw.startFrame + 14, vw.endFrame - 14, vw.endFrame],
          [0, 1, 1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        )
      : 0;

  const voronoiCells = useMemo(() => {
    if (voronoiOpacity <= 0.01) return [];
    const outfield = evaluatedPlayers
      .filter((p) => p.team === "red" || p.team === "white")
      .map((p) => ({
        id: p.id,
        team: p.team as "red" | "white",
        x: p.x,
        y: p.y,
      }));
    return computePitchVoronoi(outfield);
  }, [voronoiOpacity > 0.01 ? frame : -1]);

  // Active phase badge & caption
  const activePhase = scenario.phases.find(
    (p) => frame >= p.startFrame && frame <= p.endFrame
  );
  const phaseOpacity = activePhase
    ? interpolate(
        frame,
        [
          activePhase.startFrame,
          activePhase.startFrame + 10,
          activePhase.endFrame - 10,
          activePhase.endFrame,
        ],
        [0, 1, 1, 0],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
      )
    : 0;

  // Goal flash
  const goalBurst =
    scenario.goalFlashFrame !== undefined &&
    frame >= scenario.goalFlashFrame &&
    frame <= scenario.goalFlashFrame + 35
      ? interpolate(
          frame,
          [scenario.goalFlashFrame, scenario.goalFlashFrame + 8, scenario.goalFlashFrame + 35],
          [0, 1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        )
      : 0;

  // Precompute static pitch geometry in isometric coordinates
  const pitchPoly = isoPolygonPoints([
    [0, 0],
    [PITCH_W, 0],
    [PITCH_W, PITCH_H],
    [0, PITCH_H],
  ]);
  const outerApronPoly = isoPolygonPoints([
    [-8, -7],
    [PITCH_W + 8, -7],
    [PITCH_W + 8, PITCH_H + 7],
    [-8, PITCH_H + 7],
  ]);

  // Stadium stands (top-back and bottom-front dark slate architectural blocks like Tifo)
  const topStandBack = isoPolygonPoints([
    [-12, -24],
    [PITCH_W + 12, -24],
    [PITCH_W + 10, -8],
    [-10, -8],
  ]);
  const bottomStand = isoPolygonPoints([
    [-10, PITCH_H + 8],
    [PITCH_W + 10, PITCH_H + 8],
    [PITCH_W + 14, PITCH_H + 26],
    [-14, PITCH_H + 26],
  ]);
  const leftStand = isoPolygonPoints([
    [-26, -12],
    [-9, -8],
    [-9, PITCH_H + 8],
    [-26, PITCH_H + 12],
  ]);
  const rightStand = isoPolygonPoints([
    [PITCH_W + 9, -8],
    [PITCH_W + 26, -12],
    [PITCH_W + 26, PITCH_H + 12],
    [PITCH_W + 9, PITCH_H + 8],
  ]);

  // 3D Isometric Goals (height = 2.44m, width = 7.32m, depth = 2.2m)
  const renderGoal = (xBase: number, dir: number) => {
    const y1 = PITCH_H / 2 - 3.66;
    const y2 = PITCH_H / 2 + 3.66;
    const xBack = xBase + dir * 2.4;
    const p1b = pitchToIso(xBase, y1, 0);
    const p2b = pitchToIso(xBase, y2, 0);
    const p1t = pitchToIso(xBase, y1, 2.5);
    const p2t = pitchToIso(xBase, y2, 2.5);
    const b1b = pitchToIso(xBack, y1, 0);
    const b2b = pitchToIso(xBack, y2, 0);
    const b1t = pitchToIso(xBack, y1, 2.5);
    const b2t = pitchToIso(xBack, y2, 2.5);

    return (
      <g>
        {/* Net translucent body */}
        <polygon
          points={`${p1t.sx},${p1t.sy} ${p2t.sx},${p2t.sy} ${b2t.sx},${b2t.sy} ${b1t.sx},${b1t.sy}`}
          fill="rgba(245,245,240,0.18)"
          stroke="rgba(245,245,240,0.45)"
          strokeWidth={1.2}
        />
        <polygon
          points={`${p2t.sx},${p2t.sy} ${p2b.sx},${p2b.sy} ${b2b.sx},${b2b.sy} ${b2t.sx},${b2t.sy}`}
          fill="rgba(245,245,240,0.14)"
          stroke="rgba(245,245,240,0.42)"
          strokeWidth={1.2}
        />
        <polygon
          points={`${b1t.sx},${b1t.sy} ${b2t.sx},${b2t.sy} ${b2b.sx},${b2b.sy} ${b1b.sx},${b1b.sy}`}
          fill="rgba(245,245,240,0.12)"
          stroke="rgba(245,245,240,0.35)"
          strokeWidth={1}
        />
        {/* Crisp white goalposts & crossbar */}
        <polyline
          points={`${p1b.sx},${p1b.sy} ${p1t.sx},${p1t.sy} ${p2t.sx},${p2t.sy} ${p2b.sx},${p2b.sy}`}
          fill="none"
          stroke="#f7f6f0"
          strokeWidth={3.6}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </g>
    );
  };

  if (frame < scenario.introFrames) {
    return <TifoIntroCard scenario={scenario} frame={frame} />;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#1f262b", overflow: "hidden" }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <defs>
          {/* Pitch clip path for Voronoi & overlays */}
          <clipPath id="tifo-pitch-clip">
            <polygon points={pitchPoly} />
          </clipPath>

          {/* Lightweight static editorial print-grain pattern (zero CPU filter overhead) */}
          <pattern id="tifo-paper-grain" width="120" height="120" patternUnits="userSpaceOnUse">
            <circle cx="14" cy="22" r="1.1" fill="#1a1f14" opacity="0.16" />
            <circle cx="52" cy="11" r="0.9" fill="#ffffff" opacity="0.14" />
            <circle cx="88" cy="34" r="1.2" fill="#1a1f14" opacity="0.14" />
            <circle cx="31" cy="68" r="1.0" fill="#ffffff" opacity="0.12" />
            <circle cx="74" cy="82" r="1.3" fill="#1a1f14" opacity="0.15" />
            <circle cx="105" cy="96" r="0.9" fill="#ffffff" opacity="0.13" />
            <circle cx="19" cy="108" r="1.1" fill="#1a1f14" opacity="0.14" />
            <line x1="8" y1="45" x2="28" y2="43" stroke="#ffffff" strokeWidth="0.6" opacity="0.1" />
            <line x1="64" y1="18" x2="86" y2="21" stroke="#1a1f14" strokeWidth="0.6" opacity="0.1" />
            <line x1="42" y1="98" x2="72" y2="95" stroke="#ffffff" strokeWidth="0.6" opacity="0.09" />
          </pattern>

          {/* Spotlight dimming mask (white = dimmed, black = bright active zone) */}
          {activeSpotlight && (
            <mask id="tifo-spotlight-mask">
              <rect x={-1000} y={-1000} width={4500} height={3500} fill="white" />
              <polygon
                points={isoPolygonPoints([
                  [activeSpotlight.rect[0], activeSpotlight.rect[1]],
                  [activeSpotlight.rect[2], activeSpotlight.rect[1]],
                  [activeSpotlight.rect[2], activeSpotlight.rect[3]],
                  [activeSpotlight.rect[0], activeSpotlight.rect[3]],
                ])}
                fill="black"
              />
            </mask>
          )}
        </defs>

        {/* Camera Pan & Zoom Group */}
        <g transform={`translate(${tx.toFixed(1)}, ${ty.toFixed(1)}) scale(${cam.zoom.toFixed(4)})`}>
          {/* Stadium Stands (editorial slate-blue & terracotta trim like Tifo) */}
          <polygon points={topStandBack} fill="#2e3e49" stroke="#182026" strokeWidth={2} />
          <polygon points={bottomStand} fill="#25333d" stroke="#182026" strokeWidth={2} />
          <polygon points={leftStand} fill="#2a3944" stroke="#182026" strokeWidth={2} />
          <polygon points={rightStand} fill="#2a3944" stroke="#182026" strokeWidth={2} />

          {/* Stand tier stripes (architectural graphic-novel lines) */}
          {[-18, -13, -9].map((sy, idx) => (
            <polygon
              key={`top-tier-${idx}`}
              points={isoPolygonPoints([
                [-10, sy],
                [PITCH_W + 10, sy],
                [PITCH_W + 10, sy + 2.4],
                [-10, sy + 2.4],
              ])}
              fill={idx === 2 ? "#73362f" : "#3b505e"}
              opacity={0.75}
            />
          ))}
          {[PITCH_H + 10, PITCH_H + 15, PITCH_H + 20].map((sy, idx) => (
            <polygon
              key={`bot-tier-${idx}`}
              points={isoPolygonPoints([
                [-10, sy],
                [PITCH_W + 10, sy],
                [PITCH_W + 10, sy + 2.6],
                [-10, sy + 2.6],
              ])}
              fill="#354856"
              opacity={0.7}
            />
          ))}

          {/* Pitch surround apron */}
          <polygon points={outerApronPoly} fill="#5c7228" stroke="#1a2117" strokeWidth={2.5} />

          {/* Main FIFA Grass Pitch */}
          <polygon points={pitchPoly} fill="#89a53b" />

          {/* Subtle mown grass bands */}
          <g clipPath="url(#tifo-pitch-clip)">
            {Array.from({ length: 10 }).map((_, i) =>
              i % 2 === 0 ? (
                <polygon
                  key={`stripe-${i}`}
                  points={isoPolygonPoints([
                    [i * (PITCH_W / 10), 0],
                    [(i + 1) * (PITCH_W / 10), 0],
                    [(i + 1) * (PITCH_W / 10), PITCH_H],
                    [i * (PITCH_W / 10), PITCH_H],
                  ])}
                  fill="#7e9935"
                  opacity={0.55}
                />
              ) : null
            )}
          </g>

          {/* Live D3 Voronoi Pitch Control Layer */}
          {voronoiOpacity > 0.01 && (
            <g clipPath="url(#tifo-pitch-clip)" opacity={voronoiOpacity}>
              {voronoiCells.map((cell) => {
                const isFocus = vw?.focusPlayerId === cell.playerId;
                const fill = isFocus
                  ? "rgba(245, 196, 66, 0.44)"
                  : cell.team === "red"
                    ? "rgba(209, 63, 52, 0.22)"
                    : "rgba(240, 240, 232, 0.14)";
                const stroke = isFocus
                  ? "rgba(255, 224, 102, 0.92)"
                  : "rgba(255, 255, 255, 0.28)";
                return (
                  <polygon
                    key={`vor-${cell.playerId}`}
                    points={cell.pointsStr}
                    fill={fill}
                    stroke={stroke}
                    strokeWidth={isFocus ? 2.6 : 1.1}
                  />
                );
              })}
            </g>
          )}

          {/* Custom Tactical Zones (e.g. Box Midfield, Half-Spaces) */}
          {scenario.zones.map((z) => {
            if (frame < z.startFrame || frame > z.endFrame) return null;
            const zAlpha = interpolate(
              frame,
              [z.startFrame, z.startFrame + 10, z.endFrame - 10, z.endFrame],
              [0, 1, 1, 0],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
            );
            const isoPts = z.points.map(([px, py]) => {
              const p = pitchToIso(px, py, 0);
              return [p.sx, p.sy] as [number, number];
            });
            const drawable = roughGen.polygon(isoPts, {
              fill: z.fill,
              fillStyle: "solid",
              stroke: z.stroke ?? "none",
              strokeWidth: 2.6,
              strokeLineDash: z.dashed ? [10, 7] : undefined,
              roughness: 1.1,
              seed: boilSeed,
            });

            // Label centroid
            const cx = isoPts.reduce((s, p) => s + p[0], 0) / isoPts.length;
            const cy = isoPts.reduce((s, p) => s + p[1], 0) / isoPts.length;

            return (
              <g key={z.id} opacity={zAlpha}>
                {renderRoughDrawable(drawable, z.id)}
                {z.label && (
                  <text
                    x={cx}
                    y={cy + 6}
                    textAnchor="middle"
                    fill="#fff8dc"
                    fontFamily="DejaVu Sans, sans-serif"
                    fontWeight={900}
                    fontSize={16}
                    letterSpacing="0.12em"
                    style={{ textShadow: "0 2px 6px rgba(0,0,0,0.65)" }}
                  >
                    {z.label}
                  </text>
                )}
              </g>
            );
          })}

          {/* Crisp White FIFA Pitch Markings */}
          <g fill="none" stroke="rgba(250, 249, 242, 0.92)" strokeWidth={2.3}>
            {/* Outer touchlines & goal lines */}
            <polygon points={pitchPoly} />
            {/* Halfway line */}
            <polyline
              points={isoPolygonPoints([
                [PITCH_W / 2, 0],
                [PITCH_W / 2, PITCH_H],
              ])}
            />
            {/* Center circle & spot */}
            <polygon points={pitchArcPoints(PITCH_W / 2, PITCH_H / 2, 9.15, 0, 360, 48)} />
            {/* Left penalty box & 6-yard box */}
            <polygon
              points={isoPolygonPoints([
                [0, PITCH_H / 2 - 20.16],
                [16.5, PITCH_H / 2 - 20.16],
                [16.5, PITCH_H / 2 + 20.16],
                [0, PITCH_H / 2 + 20.16],
              ])}
            />
            <polygon
              points={isoPolygonPoints([
                [0, PITCH_H / 2 - 9.16],
                [5.5, PITCH_H / 2 - 9.16],
                [5.5, PITCH_H / 2 + 9.16],
                [0, PITCH_H / 2 + 9.16],
              ])}
            />
            <polyline points={pitchArcPoints(11, PITCH_H / 2, 9.15, -53, 53, 20)} />

            {/* Right penalty box & 6-yard box */}
            <polygon
              points={isoPolygonPoints([
                [PITCH_W, PITCH_H / 2 - 20.16],
                [PITCH_W - 16.5, PITCH_H / 2 - 20.16],
                [PITCH_W - 16.5, PITCH_H / 2 + 20.16],
                [PITCH_W, PITCH_H / 2 + 20.16],
              ])}
            />
            <polygon
              points={isoPolygonPoints([
                [PITCH_W, PITCH_H / 2 - 9.16],
                [PITCH_W - 5.5, PITCH_H / 2 - 9.16],
                [PITCH_W - 5.5, PITCH_H / 2 + 9.16],
                [PITCH_W, PITCH_H / 2 + 9.16],
              ])}
            />
            <polyline points={pitchArcPoints(PITCH_W - 11, PITCH_H / 2, 9.15, 127, 233, 20)} />
          </g>

          {/* Left Goal (behind players on left) */}
          {renderGoal(0, -1)}

          {/* Hand-drawn Tactical Arrows & Blocked Passing Lanes (RoughJS) */}
          {scenario.arrows.map((ar) => {
            if (frame < ar.startFrame || frame > ar.endFrame) return null;
            const drawProg = interpolate(
              frame,
              [ar.startFrame, Math.min(ar.endFrame, ar.startFrame + 16)],
              [0, 1],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
            );
            const fadeOut = interpolate(frame, [ar.endFrame - 10, ar.endFrame], [1, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });

            const p1 = pitchToIso(ar.from[0], ar.from[1], 0);
            const p2Full = pitchToIso(ar.to[0], ar.to[1], 0);
            const p2 = {
              sx: p1.sx + (p2Full.sx - p1.sx) * drawProg,
              sy: p1.sy + (p2Full.sy - p1.sy) * drawProg,
            };

            const lineDrawable = roughGen.line(p1.sx, p1.sy, p2.sx, p2.sy, {
              stroke: ar.color,
              strokeWidth: 3.4,
              strokeLineDash: ar.dashed ? [11, 8] : undefined,
              roughness: 1.0,
              seed: boilSeed,
            });

            const angle = Math.atan2(p2Full.sy - p1.sy, p2Full.sx - p1.sx);
            const headLen = 13;
            const hx1 = p2.sx - headLen * Math.cos(angle - 0.45);
            const hy1 = p2.sy - headLen * Math.sin(angle - 0.45);
            const hx2 = p2.sx - headLen * Math.cos(angle + 0.45);
            const hy2 = p2.sy - headLen * Math.sin(angle + 0.45);

            const midX = (p1.sx + p2Full.sx) / 2;
            const midY = (p1.sy + p2Full.sy) / 2;

            return (
              <g key={ar.id} opacity={fadeOut}>
                {renderRoughDrawable(lineDrawable, ar.id)}
                {ar.arrowHead && drawProg > 0.25 && (
                  <polyline
                    points={`${hx1.toFixed(1)},${hy1.toFixed(1)} ${p2.sx.toFixed(1)},${p2.sy.toFixed(1)} ${hx2.toFixed(1)},${hy2.toFixed(1)}`}
                    fill="none"
                    stroke={ar.color}
                    strokeWidth={3.4}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                )}
                {ar.blocked && drawProg > 0.7 && (
                  <g transform={`translate(${midX.toFixed(1)}, ${midY.toFixed(1)})`}>
                    <circle r={12} fill="#1b1c18" stroke="#e04f44" strokeWidth={2.2} />
                    <line x1={-5.5} y1={-5.5} x2={5.5} y2={5.5} stroke="#e04f44" strokeWidth={2.6} />
                    <line x1={5.5} y1={-5.5} x2={-5.5} y2={5.5} stroke="#e04f44" strokeWidth={2.6} />
                  </g>
                )}
              </g>
            );
          })}

          {/* Spotlight Dimming Mask (dims inactive half of pitch like Tifo!) */}
          {activeSpotlight && spotlightAlpha > 0.01 && (
            <rect
              x={-800}
              y={-600}
              width={3600}
              height={2400}
              fill={`rgba(18, 24, 14, ${spotlightAlpha.toFixed(3)})`}
              mask="url(#tifo-spotlight-mask)"
            />
          )}

          {/* Players (depth-sorted back-to-front) */}
          {sortedPlayers.map((p) => {
            const hl = scenario.highlights.find(
              (h) => h.playerId === p.id && frame >= h.startFrame && frame <= h.endFrame
            );
            const outsideSpotlight =
              activeSpotlight &&
              (p.x < activeSpotlight.rect[0] ||
                p.x > activeSpotlight.rect[2] ||
                p.y < activeSpotlight.rect[1] ||
                p.y > activeSpotlight.rect[3]);

            return (
              <PlayerSprite
                key={p.id}
                sx={p.sx}
                sy={p.sy}
                team={p.team}
                number={p.number}
                vx={p.vx}
                speed={p.speed}
                frame={frame}
                skin={p.skin}
                hair={p.hair}
                highlightColor={hl?.color}
                highlightLabel={hl?.label}
                dimmed={Boolean(outsideSpotlight && !hl)}
              />
            );
          })}

          {/* Soccer Ball + Ground Shadow */}
          <g>
            <ellipse
              cx={ballGround.sx}
              cy={ballGround.sy + 1}
              rx={5.5}
              ry={2.8}
              fill="rgba(0,0,0,0.38)"
            />
            <circle
              cx={ballIso.sx}
              cy={ballIso.sy - 3}
              r={5.2}
              fill="#faf9f4"
              stroke="#202220"
              strokeWidth={1.3}
            />
            <circle cx={ballIso.sx - 1.5} cy={ballIso.sy - 4.2} r={1.4} fill="#202220" />
            <circle cx={ballIso.sx + 2.0} cy={ballIso.sy - 2.0} r={1.2} fill="#202220" />
          </g>

          {/* Right Goal (in front on right side) */}
          {renderGoal(PITCH_W, 1)}

          {/* Goal Celebration Burst */}
          {goalBurst > 0.01 && (
            <g
              transform={`translate(${pitchToIso(PITCH_W + 1, PITCH_H / 2, 1.5).sx}, ${pitchToIso(PITCH_W + 1, PITCH_H / 2, 1.5).sy})`}
              opacity={goalBurst}
            >
              <circle
                r={18 + (1 - goalBurst) * 58}
                fill="none"
                stroke="#f2d65c"
                strokeWidth={4}
                strokeDasharray="10 8"
              />
            </g>
          )}
        </g>

        {/* Subtle Paper Grain Overlay over entire frame (Tifo editorial print look) */}
        <rect
          x={0}
          y={0}
          width={1920}
          height={1080}
          fill="url(#tifo-paper-grain)"
          pointerEvents="none"
        />

        {/* Top-Right Tifo Brand Mark */}
        <text
          x={1868}
          y={62}
          textAnchor="end"
          fill="#f2d65c"
          fontFamily="DejaVu Sans, sans-serif"
          fontWeight={900}
          fontSize={38}
          letterSpacing="-0.03em"
          style={{ filter: "drop-shadow(0 2px 4px rgba(0,0,0,0.5))" }}
        >
          {scenario.brandTag}
        </text>

        {/* Classic Tifo Dashed Phase Badge (BUILD-UP / PROGRESSION style!) */}
        {activePhase && (
          <g opacity={phaseOpacity}>
            {(() => {
              const badgeW = Math.max(290, activePhase.badge.length * 29 + 72);
              const bx =
                activePhase.position === "top-left"
                  ? 44
                  : activePhase.position === "bottom-right"
                    ? 1920 - badgeW - 44
                    : 1920 - badgeW - 44;
              const by = activePhase.position === "bottom-right" ? 915 : 42;
              return (
                <g transform={`translate(${bx}, ${by})`}>
                  <rect
                    x={0}
                    y={0}
                    width={badgeW}
                    height={72}
                    rx={12}
                    fill="rgba(22, 27, 19, 0.86)"
                    stroke="#f5f3ea"
                    strokeWidth={4}
                    strokeDasharray="10 7"
                  />
                  <text
                    x={badgeW / 2}
                    y={49}
                    textAnchor="middle"
                    fill="#f8f6ef"
                    fontFamily="DejaVu Sans, sans-serif"
                    fontWeight={900}
                    fontSize={36}
                    letterSpacing="0.06em"
                  >
                    {activePhase.badge}
                  </text>
                </g>
              );
            })()}

            {/* Optional Tactical Callout Pill */}
            {activePhase.callout && (
              <g transform="translate(44, 132)">
                <rect
                  x={0}
                  y={0}
                  width={Math.max(220, activePhase.callout.length * 14 + 44)}
                  height={40}
                  rx={6}
                  fill="#f2c94c"
                />
                <text
                  x={22}
                  y={27}
                  fill="#171b14"
                  fontFamily="DejaVu Sans, sans-serif"
                  fontWeight={900}
                  fontSize={20}
                  letterSpacing="0.08em"
                >
                  {activePhase.callout}
                </text>
              </g>
            )}

            {/* Clean Editorial Bottom Caption Bar (silent explainer storytelling) */}
            <g transform="translate(44, 988)">
              <rect
                x={0}
                y={0}
                width={activePhase.position === "bottom-right" ? 1370 : 1500}
                height={56}
                rx={8}
                fill="rgba(18, 23, 18, 0.84)"
                stroke="rgba(242, 201, 76, 0.35)"
                strokeWidth={1.5}
              />
              <rect x={0} y={0} width={7} height={56} rx={3} fill="#f2c94c" />
              <text
                x={26}
                y={36}
                fill="#f5f3ec"
                fontFamily="DejaVu Sans, sans-serif"
                fontWeight={600}
                fontSize={24}
              >
                {activePhase.caption}
              </text>
            </g>
          </g>
        )}

        {/* Thin editorial timeline progress bar at very bottom */}
        <rect x={0} y={1074} width={1920} height={6} fill="rgba(0,0,0,0.4)" />
        <rect
          x={0}
          y={1074}
          width={Math.min(1920, (frame / Math.max(1, scenario.totalFrames)) * 1920)}
          height={6}
          fill="#f2c94c"
        />
      </svg>
    </AbsoluteFill>
  );
};
