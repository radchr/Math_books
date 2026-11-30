export type TeamSide = "red" | "white" | "gk_red" | "gk_white";

/** Pitch coordinate in meters: x in [0, 105] (left-to-right), y in [0, 68] (top-to-bottom). */
export interface PitchKeyframe {
  frame: number;
  x: number;
  y: number;
  /** Optional height above grass in meters (for lofted ball). */
  z?: number;
}

export interface TifoPlayer {
  id: string;
  number: number;
  label?: string;
  team: TeamSide;
  /** Skin tone hex for editorial variety */
  skin?: string;
  /** Hair color hex */
  hair?: string;
  keyframes: PitchKeyframe[];
}

export interface TifoZone {
  id: string;
  startFrame: number;
  endFrame: number;
  /** Pitch-space polygon vertices [x, y] in meters */
  points: [number, number][];
  fill: string;
  stroke?: string;
  dashed?: boolean;
  label?: string;
}

export interface TifoArrow {
  id: string;
  startFrame: number;
  endFrame: number;
  from: [number, number];
  to: [number, number];
  /** Optional quadratic bezier control point in pitch meters */
  control?: [number, number];
  color: string;
  dashed?: boolean;
  blocked?: boolean;
  arrowHead?: boolean;
}

export interface TifoSpotlight {
  startFrame: number;
  endFrame: number;
  /** Active bright rectangle in pitch meters [x0, y0, x1, y1] */
  rect: [number, number, number, number];
  dimOpacity?: number;
}

export interface TifoCameraKeyframe {
  frame: number;
  /** Pitch center x,y to focus on (meters) */
  focusX: number;
  focusY: number;
  /** Zoom multiplier (1.0 = full stadium view) */
  zoom: number;
}

export interface TifoPhaseBadge {
  id: string;
  startFrame: number;
  endFrame: number;
  badge: string;
  position: "top-left" | "bottom-right" | "top-right";
  caption: string;
  callout?: string;
}

export interface TifoPlayerHighlight {
  playerId: string;
  startFrame: number;
  endFrame: number;
  color: string;
  label?: string;
}

export interface TifoScenario {
  id: string;
  title: string;
  subtitle: string;
  brandTag: string;
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  totalFrames: number;
  players: TifoPlayer[];
  ball: PitchKeyframe[];
  camera: TifoCameraKeyframe[];
  spotlights: TifoSpotlight[];
  zones: TifoZone[];
  arrows: TifoArrow[];
  highlights: TifoPlayerHighlight[];
  phases: TifoPhaseBadge[];
  /** Frame range during which live Voronoi pitch control is rendered */
  voronoiWindow?: {
    startFrame: number;
    endFrame: number;
    focusPlayerId?: string;
  };
  goalFlashFrame?: number;
}
