import { Delaunay } from "d3-delaunay";
import type { PitchKeyframe, TifoCameraKeyframe } from "./types";

export const PITCH_W = 105;
export const PITCH_H = 68;

/**
 * Isometric projection from FIFA pitch meters (x in [0,105], y in [0,68], z >= 0)
 * into a 1920x1080 SVG canvas centered at (960, 560).
 * Matches the classic Tifo Football 3/4 isometric camera angle.
 */
export function pitchToIso(x: number, y: number, z = 0): { sx: number; sy: number } {
  const cx = x - PITCH_W / 2;
  const cy = y - PITCH_H / 2;
  // Subtle isometric rotation (~26 deg tilt) so the pitch fills 16:9 widescreen nicely
  const cosA = 0.875;
  const sinA = 0.484;
  const scaleX = 13.6;
  const scaleY = 8.4;

  const rx = cx * cosA - cy * sinA;
  const ry = cx * sinA + cy * cosA;

  return {
    sx: 960 + rx * scaleX,
    sy: 555 + ry * scaleY - z * 11.5,
  };
}

/** Smooth cubic ease-in-out for organic player & camera motion */
export function easeInOutCubic(t: number): number {
  const c = Math.max(0, Math.min(1, t));
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
}

/** Evaluate interpolated pitch position + instantaneous speed (m/frame) */
export function evalPath(
  keyframes: PitchKeyframe[],
  frame: number
): { x: number; y: number; z: number; vx: number; vy: number; speed: number } {
  if (keyframes.length === 0) {
    return { x: PITCH_W / 2, y: PITCH_H / 2, z: 0, vx: 0, vy: 0, speed: 0 };
  }
  if (frame <= keyframes[0].frame) {
    const k = keyframes[0];
    return { x: k.x, y: k.y, z: k.z ?? 0, vx: 0, vy: 0, speed: 0 };
  }
  const last = keyframes[keyframes.length - 1];
  if (frame >= last.frame) {
    return { x: last.x, y: last.y, z: last.z ?? 0, vx: 0, vy: 0, speed: 0 };
  }

  for (let i = 0; i < keyframes.length - 1; i++) {
    const a = keyframes[i];
    const b = keyframes[i + 1];
    if (frame >= a.frame && frame <= b.frame) {
      const span = Math.max(1, b.frame - a.frame);
      const rawT = (frame - a.frame) / span;
      const t = easeInOutCubic(rawT);
      const x = a.x + (b.x - a.x) * t;
      const y = a.y + (b.y - a.y) * t;
      const z = (a.z ?? 0) + ((b.z ?? 0) - (a.z ?? 0)) * t;
      const vx = (b.x - a.x) / span;
      const vy = (b.y - a.y) / span;
      const speed = Math.hypot(vx, vy);
      return { x, y, z, vx, vy, speed };
    }
  }
  return { x: last.x, y: last.y, z: last.z ?? 0, vx: 0, vy: 0, speed: 0 };
}

export function evalCamera(
  keyframes: TifoCameraKeyframe[],
  frame: number
): { focusX: number; focusY: number; zoom: number } {
  if (keyframes.length === 0) {
    return { focusX: PITCH_W / 2, focusY: PITCH_H / 2, zoom: 1 };
  }
  if (frame <= keyframes[0].frame) {
    return { ...keyframes[0] };
  }
  const last = keyframes[keyframes.length - 1];
  if (frame >= last.frame) {
    return { ...last };
  }
  for (let i = 0; i < keyframes.length - 1; i++) {
    const a = keyframes[i];
    const b = keyframes[i + 1];
    if (frame >= a.frame && frame <= b.frame) {
      const span = Math.max(1, b.frame - a.frame);
      const t = easeInOutCubic((frame - a.frame) / span);
      return {
        focusX: a.focusX + (b.focusX - a.focusX) * t,
        focusY: a.focusY + (b.focusY - a.focusY) * t,
        zoom: a.zoom + (b.zoom - a.zoom) * t,
      };
    }
  }
  return { ...last };
}

export interface VoronoiIsoCell {
  playerId: string;
  team: "red" | "white";
  pointsStr: string;
  areaMetersSq: number;
}

/**
 * Compute exact mathematical Voronoi pitch-control cells in pitch meters [0..105, 0..68]
 * and project each cell polygon into isometric SVG coordinates.
 */
export function computePitchVoronoi(
  players: { id: string; team: "red" | "white"; x: number; y: number }[]
): VoronoiIsoCell[] {
  if (players.length < 3) return [];
  const coords = players.map((p) => [p.x, p.y] as [number, number]);
  const delaunay = Delaunay.from(coords);
  const voronoi = delaunay.voronoi([0, 0, PITCH_W, PITCH_H]);

  const cells: VoronoiIsoCell[] = [];
  for (let i = 0; i < players.length; i++) {
    const poly = voronoi.cellPolygon(i);
    if (!poly || poly.length < 3) continue;

    // Shoelace area in square meters
    let area2 = 0;
    for (let j = 0; j < poly.length - 1; j++) {
      area2 += poly[j][0] * poly[j + 1][1] - poly[j + 1][0] * poly[j][1];
    }
    const areaMetersSq = Math.abs(area2) * 0.5;

    const isoPts = poly
      .map(([px, py]) => {
        const { sx, sy } = pitchToIso(px, py, 0);
        return `${sx.toFixed(1)},${sy.toFixed(1)}`;
      })
      .join(" ");

    cells.push({
      playerId: players[i].id,
      team: players[i].team,
      pointsStr: isoPts,
      areaMetersSq,
    });
  }
  return cells;
}

/** Convert pitch polygon [[x,y], ...] to SVG points attribute string */
export function isoPolygonPoints(pts: [number, number][], z = 0): string {
  return pts
    .map(([x, y]) => {
      const { sx, sy } = pitchToIso(x, y, z);
      return `${sx.toFixed(1)},${sy.toFixed(1)}`;
    })
    .join(" ");
}
