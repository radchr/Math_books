import React from "react";
import type { TeamSide } from "./types";

interface PlayerSpriteProps {
  sx: number;
  sy: number;
  team: TeamSide;
  number: number;
  vx: number;
  speed: number;
  frame: number;
  skin?: string;
  hair?: string;
  highlightColor?: string;
  highlightLabel?: string;
  dimmed?: boolean;
}

const KIT_PALETTE: Record<
  TeamSide,
  { jersey: string; jerseyShade: string; shorts: string; socks: string; numColor: string }
> = {
  red: {
    jersey: "#c9382e",
    jerseyShade: "#9e251d",
    shorts: "#f4f1ea",
    socks: "#232528",
    numColor: "#ffffff",
  },
  white: {
    jersey: "#f5f3ec",
    jerseyShade: "#d9d4c7",
    shorts: "#f5f3ec",
    socks: "#ebe7dc",
    numColor: "#2b2b2b",
  },
  gk_red: {
    jersey: "#26282b",
    jerseyShade: "#16171a",
    shorts: "#f4f1ea",
    socks: "#232528",
    numColor: "#f2c94c",
  },
  gk_white: {
    jersey: "#2f6b7a",
    jerseyShade: "#204c57",
    shorts: "#232528",
    socks: "#232528",
    numColor: "#ffffff",
  },
};

/**
 * Tifo Football-style editorial 2D vector player figurine.
 * Uses subtle 8-fps cutout pose alternation when running (authentic stop-motion feel).
 */
export const PlayerSprite: React.FC<PlayerSpriteProps> = ({
  sx,
  sy,
  team,
  number,
  vx,
  speed,
  frame,
  skin = "#d8a47f",
  hair = "#2b211a",
  highlightColor,
  highlightLabel,
  dimmed = false,
}) => {
  const kit = KIT_PALETTE[team];
  const isGK = team === "gk_red" || team === "gk_white";
  const isMoving = speed > 0.04;
  // 2-frame cutout stride alternation at ~6 fps (authentic Tifo cutout look)
  const stridePhase = isMoving ? Math.floor(frame / 4) % 2 : 0;
  const flipX = vx < -0.02 ? -1 : 1;
  const lean = isMoving ? 5 : 0;

  // Leg angles for idle vs 2 running poses
  const leftLegRot = isGK ? -10 : isMoving ? (stridePhase === 0 ? -24 : 22) : -4;
  const rightLegRot = isGK ? 10 : isMoving ? (stridePhase === 0 ? 22 : -22) : 5;
  const leftArmRot = isGK ? -38 : isMoving ? (stridePhase === 0 ? 26 : -20) : 10;
  const rightArmRot = isGK ? 38 : isMoving ? (stridePhase === 0 ? -22 : 24) : -10;

  return (
    <g transform={`translate(${sx.toFixed(1)}, ${sy.toFixed(1)})`} opacity={dimmed ? 0.42 : 1}>
      {/* Spotlight halo on grass when highlighted */}
      {highlightColor && (
        <g>
          <ellipse
            cx={0}
            cy={1}
            rx={22}
            ry={11}
            fill={highlightColor}
            fillOpacity={0.28}
            stroke={highlightColor}
            strokeWidth={2.2}
            strokeDasharray="5 4"
          />
          <ellipse cx={0} cy={1} rx={14} ry={7} fill={highlightColor} fillOpacity={0.22} />
        </g>
      )}

      {/* Soft ground shadow */}
      <ellipse cx={0} cy={2} rx={11} ry={4.6} fill="rgba(18, 24, 12, 0.34)" />

      {/* Figurine scaled nicely for 1920x1080 isometric pitch */}
      <g transform={`scale(${flipX * 0.94}, 0.94) rotate(${lean}, 0, -18)`}>
        {/* Back leg */}
        <g transform={`translate(-3, -19) rotate(${leftLegRot})`}>
          <rect x={-2.8} y={0} width={5.4} height={9} rx={2} fill={kit.shorts} />
          <rect x={-2.2} y={8} width={4.2} height={6} rx={1.5} fill={skin} />
          <rect x={-2.3} y={13} width={4.4} height={6.5} rx={1.5} fill={kit.socks} />
          <ellipse cx={1.2} cy={19.5} rx={4} ry={2} fill="#1d1e20" />
        </g>

        {/* Front leg */}
        <g transform={`translate(3, -19) rotate(${rightLegRot})`}>
          <rect x={-2.6} y={0} width={5.4} height={9} rx={2} fill={kit.shorts} />
          <rect x={-2.0} y={8} width={4.2} height={6} rx={1.5} fill={skin} />
          <rect x={-2.1} y={13} width={4.4} height={6.5} rx={1.5} fill={kit.socks} />
          <ellipse cx={1.4} cy={19.5} rx={4} ry={2} fill="#1d1e20" />
        </g>

        {/* Back arm */}
        <g transform={`translate(-6, -34) rotate(${leftArmRot})`}>
          <rect x={-2.2} y={0} width={4.4} height={8} rx={2} fill={kit.jerseyShade} />
          <rect x={-1.8} y={7} width={3.6} height={7} rx={1.6} fill={skin} />
        </g>

        {/* Torso / Jersey with editorial block shading */}
        <path
          d="M -7 -36 L 7 -36 L 6 -18 L -6 -18 Z"
          fill={kit.jersey}
          stroke="rgba(20,20,20,0.22)"
          strokeWidth={0.8}
        />
        <path d="M 0 -36 L 7 -36 L 6 -18 L 0 -18 Z" fill={kit.jerseyShade} opacity={0.35} />

        {/* Front arm */}
        <g transform={`translate(6, -34) rotate(${rightArmRot})`}>
          <rect x={-2.2} y={0} width={4.4} height={8} rx={2} fill={kit.jersey} />
          <rect x={-1.8} y={7} width={3.6} height={7} rx={1.6} fill={skin} />
        </g>

        {/* Neck & Head */}
        <rect x={-2} y={-40} width={4} height={4.5} fill={skin} />
        <circle cx={0} cy={-44} r={5.4} fill={skin} />
        {/* Hair cap */}
        <path d="M -5.4 -44.5 C -5.4 -50.5, 5.4 -50.5, 5.4 -44.5 C 3 -46.8, -2.5 -46.5, -5.4 -44.5 Z" fill={hair} />
      </g>

      {/* Subtle number pill above highlighted players */}
      {highlightColor && (() => {
        const text = highlightLabel ?? `#${number}`;
        const pillW = Math.max(32, text.length * 8.6 + 20);
        return (
          <g transform="translate(0, -58)">
            <rect
              x={-pillW / 2}
              y={-12}
              width={pillW}
              height={21}
              rx={4}
              fill="#171b16"
              stroke={highlightColor}
              strokeWidth={1.6}
            />
            <text
              x={0}
              y={2.5}
              textAnchor="middle"
              fill={highlightColor}
              fontFamily="DejaVu Sans, Inter, sans-serif"
              fontWeight={800}
              fontSize={11.5}
              letterSpacing="0.04em"
            >
              {text}
            </text>
          </g>
        );
      })()}
    </g>
  );
};
