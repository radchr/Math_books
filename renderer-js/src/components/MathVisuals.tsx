import React from "react";
import { interpolate } from "remotion";
import type { ChapterVisual } from "../types";

interface MathVisualsProps {
  visual: ChapterVisual;
  progress: number; // 0..1 across chapter narration
  language?: string;
}

interface VisualStrings {
  zeroNineTitle: string;
  currentPoint: string;
  gapToOne: string;
  gabrielTitle: string;
  volumeFinite: string;
  areaInfinite: string;
  hilbertTitle: (order: number, count: number) => string;
  hilbertFooter: string;
  defaultSteps: string[];
  defaultBars: Array<{ label: string; value: number; unit: string; color: string }>;
  defaultCompareTitle: string;
  defaultParabolaTitle: string;
  parabolaTopBand: string;
  defaultTimeline: Array<{ label: string; detail: string }>;
}

const VISUAL_STRINGS: Record<string, VisualStrings> = {
  uk: {
    zeroNineTitle: "Відстань між 0.(9) і 1 прямує до нуля",
    currentPoint: "Поточна точка",
    gapToOne: "Зазор до 1",
    gabrielTitle: "Обертання кривої y = 1 / x навколо осі X (x ≥ 1)",
    volumeFinite: "Об'єм V = π (скінченний!)",
    areaInfinite: "Площа S = ∞",
    hilbertTitle: (order, count) => `Крива Гільберта — порядок n = ${order} (точок: ${count})`,
    hilbertFooter: "Одна 1D-лінія проходить через кожну точку 2D-квадрата!",
    defaultSteps: ["Крок 1", "Крок 2", "Крок 3"],
    defaultBars: [
      { label: "Варіант A", value: 1.0, unit: "", color: "#38BDF8" },
      { label: "Варіант B", value: 1.33, unit: "", color: "#34D399" },
    ],
    defaultCompareTitle: "Порівняння величин",
    defaultParabolaTitle: "Парабола польоту: 50% часу у верхній чверті",
    parabolaTopBand: "Верхні 25% висоти = 50% часу!",
    defaultTimeline: [
      { label: "Крок 1", detail: "Спостереження" },
      { label: "Крок 2", detail: "Модель" },
      { label: "Крок 3", detail: "Доведення" },
    ],
  },
  en: {
    zeroNineTitle: "Distance between 0.(9) and 1 approaches zero",
    currentPoint: "Current point",
    gapToOne: "Gap to 1",
    gabrielTitle: "Rotating y = 1 / x around the X-axis (x ≥ 1)",
    volumeFinite: "Volume V = π (finite!)",
    areaInfinite: "Surface Area S = ∞",
    hilbertTitle: (order, count) => `Hilbert Curve — order n = ${order} (points: ${count})`,
    hilbertFooter: "A single 1D curve fills every point of a 2D square!",
    defaultSteps: ["Step 1", "Step 2", "Step 3"],
    defaultBars: [
      { label: "Option A", value: 1.0, unit: "", color: "#38BDF8" },
      { label: "Option B", value: 1.33, unit: "", color: "#34D399" },
    ],
    defaultCompareTitle: "Value Comparison",
    defaultParabolaTitle: "Flight Parabola: 50% of time in the top quarter",
    parabolaTopBand: "Top 25% of height = 50% of time!",
    defaultTimeline: [
      { label: "Step 1", detail: "Observation" },
      { label: "Step 2", detail: "Model" },
      { label: "Step 3", detail: "Proof" },
    ],
  },
  ru: {
    zeroNineTitle: "Расстояние между 0.(9) и 1 стремится к нулю",
    currentPoint: "Текущая точка",
    gapToOne: "Зазор до 1",
    gabrielTitle: "Вращение кривой y = 1 / x вокруг оси X (x ≥ 1)",
    volumeFinite: "Объём V = π (конечен!)",
    areaInfinite: "Площадь S = ∞",
    hilbertTitle: (order, count) => `Кривая Гильберта — порядок n = ${order} (точек: ${count})`,
    hilbertFooter: "Одна 1D-линия проходит через каждую точку 2D-квадрата!",
    defaultSteps: ["Шаг 1", "Шаг 2", "Шаг 3"],
    defaultBars: [
      { label: "Вариант A", value: 1.0, unit: "", color: "#38BDF8" },
      { label: "Вариант B", value: 1.33, unit: "", color: "#34D399" },
    ],
    defaultCompareTitle: "Сравнение величин",
    defaultParabolaTitle: "Парабола полёта: 50% времени в верхней четверти",
    parabolaTopBand: "Верхние 25% высоты = 50% времени!",
    defaultTimeline: [
      { label: "Шаг 1", detail: "Наблюдение" },
      { label: "Шаг 2", detail: "Модель" },
      { label: "Шаг 3", detail: "Доказательство" },
    ],
  },
};

function getVisualStrings(language?: string): VisualStrings {
  return (language && VISUAL_STRINGS[language]) || VISUAL_STRINGS.ru;
}

function hilbertPoints(order: number): Array<[number, number]> {
  const n = 1 << order;
  const total = n * n;
  const pts: Array<[number, number]> = [];
  for (let i = 0; i < total; i++) {
    let x = 0;
    let y = 0;
    let t = i;
    for (let s = 1; s < n; s <<= 1) {
      const rx = 1 & (t >> 1);
      const ry = 1 & (t ^ rx);
      if (ry === 0) {
        if (rx === 1) {
          x = s - 1 - x;
          y = s - 1 - y;
        }
        const tmp = x;
        x = y;
        y = tmp;
      }
      x += s * rx;
      y += s * ry;
      t >>= 2;
    }
    pts.push([(x + 0.5) / n, (y + 0.5) / n]);
  }
  return pts;
}

const NumberLineLimitVisual: React.FC<{ progress: number; ui: VisualStrings }> = ({ progress, ui }) => {
  const steps = [
    { label: "0.9", gap: "10⁻¹", x: 540 },
    { label: "0.99", gap: "10⁻²", x: 675 },
    { label: "0.999", gap: "10⁻³", x: 750 },
    { label: "0.9999", gap: "10⁻⁴", x: 795 },
    { label: "0.(9) = 1", gap: "0", x: 820 },
  ];
  const stepIdx = Math.min(steps.length - 1, Math.floor(progress * steps.length));
  const active = steps[stepIdx];
  const dotX = interpolate(progress, [0, 0.92, 1], [520, 820, 820], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <svg width="960" height="620" viewBox="0 0 960 620">
      <rect x="20" y="20" width="920" height="580" rx="28" fill="#0F172A" stroke="#38BDF8" strokeWidth="2.5" />
      <text x="480" y="92" textAnchor="middle" fill="#94A3B8" fontSize="26" fontFamily="DejaVu Sans, sans-serif">
        {ui.zeroNineTitle}
      </text>

      {/* Main number line */}
      <line x1="120" y1="310" x2="840" y2="310" stroke="#475569" strokeWidth="6" strokeLinecap="round" />
      <line x1="140" y1="292" x2="140" y2="328" stroke="#94A3B8" strokeWidth="4" />
      <text x="140" y="372" textAnchor="middle" fill="#CBD5E1" fontSize="30" fontFamily="DejaVu Sans, sans-serif">
        0
      </text>
      <line x1="820" y1="286" x2="820" y2="334" stroke="#34D399" strokeWidth="6" />
      <text x="820" y="376" textAnchor="middle" fill="#34D399" fontSize="34" fontWeight="bold" fontFamily="DejaVu Sans, sans-serif">
        1
      </text>

      {/* Active gap highlight */}
      <line x1={dotX} y1="310" x2="820" y2="310" stroke="#FB7185" strokeWidth="10" />
      <circle cx={dotX} cy="310" r="16" fill="#FACC15" stroke="#FEF08A" strokeWidth="4" />

      {/* Live readout cards */}
      <rect x="120" y="435" width="330" height="110" rx="18" fill="#1E293B" stroke="#FACC15" strokeWidth="2" />
      <text x="285" y="478" textAnchor="middle" fill="#94A3B8" fontSize="22" fontFamily="DejaVu Sans, sans-serif">
        {ui.currentPoint}
      </text>
      <text x="285" y="524" textAnchor="middle" fill="#FACC15" fontSize="34" fontWeight="bold" fontFamily="DejaVu Sans, sans-serif">
        {active.label}
      </text>

      <rect x="510" y="435" width="330" height="110" rx="18" fill="#1E293B" stroke="#34D399" strokeWidth="2" />
      <text x="675" y="478" textAnchor="middle" fill="#94A3B8" fontSize="22" fontFamily="DejaVu Sans, sans-serif">
        {ui.gapToOne}
      </text>
      <text x="675" y="524" textAnchor="middle" fill="#34D399" fontSize="34" fontWeight="bold" fontFamily="DejaVu Sans, sans-serif">
        {active.gap}
      </text>
    </svg>
  );
};

const GabrielHornVisual: React.FC<{ progress: number; ui: VisualStrings }> = ({ progress, ui }) => {
  const maxX = interpolate(progress, [0, 0.85, 1], [2.2, 11.5, 11.5], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const toSvgX = (x: number) => 120 + ((x - 1) / 10.5) * 720;
  const toSvgR = (y: number) => y * 155;
  const cy = 285;

  const upperPts: string[] = [];
  const lowerPts: string[] = [];
  const steps = 60;
  for (let i = 0; i <= steps; i++) {
    const x = 1 + (i / steps) * (maxX - 1);
    const r = toSvgR(1 / x);
    upperPts.push(`${toSvgX(x).toFixed(1)},${(cy - r).toFixed(1)}`);
    lowerPts.unshift(`${toSvgX(x).toFixed(1)},${(cy + r).toFixed(1)}`);
  }
  const polyPath = `M ${upperPts.join(" L ")} L ${lowerPts.join(" L ")} Z`;

  const rings = [1, 1.8, 3.0, 5.0, 8.0, 11.0].filter((x) => x <= maxX);

  return (
    <svg width="960" height="620" viewBox="0 0 960 620">
      <rect x="20" y="20" width="920" height="580" rx="28" fill="#0F172A" stroke="#38BDF8" strokeWidth="2.5" />
      <text x="480" y="76" textAnchor="middle" fill="#94A3B8" fontSize="26" fontFamily="DejaVu Sans, sans-serif">
        {ui.gabrielTitle}
      </text>

      {/* Axis */}
      <line x1="90" y1={cy} x2="880" y2={cy} stroke="#475569" strokeWidth="2.5" strokeDasharray="8 8" />

      {/* Translucent horn body */}
      <path d={polyPath} fill="rgba(56, 189, 248, 0.22)" stroke="#38BDF8" strokeWidth="3.5" />

      {/* 3D perspective cross-section ellipses */}
      {rings.map((x) => {
        const r = toSvgR(1 / x);
        return (
          <ellipse
            key={x}
            cx={toSvgX(x)}
            cy={cy}
            rx={Math.max(6, r * 0.24)}
            ry={r}
            fill="rgba(52, 211, 153, 0.12)"
            stroke={x === 1 ? "#FACC15" : "#34D399"}
            strokeWidth={x === 1 ? 4 : 2}
          />
        );
      })}

      {/* Volume vs Area badges */}
      <rect x="60" y="470" width="400" height="92" rx="16" fill="#1E293B" stroke="#34D399" strokeWidth="2.5" />
      <text x="260" y="525" textAnchor="middle" fill="#34D399" fontSize="26" fontWeight="bold" fontFamily="DejaVu Sans, sans-serif">
        {ui.volumeFinite}
      </text>

      <rect x="500" y="470" width="400" height="92" rx="16" fill="#1E293B" stroke="#FB7185" strokeWidth="2.5" />
      <text x="700" y="525" textAnchor="middle" fill="#FB7185" fontSize="26" fontWeight="bold" fontFamily="DejaVu Sans, sans-serif">
        {ui.areaInfinite}
      </text>
    </svg>
  );
};

const HilbertCurveVisual: React.FC<{ progress: number; ui: VisualStrings }> = ({ progress, ui }) => {
  const order = progress < 0.2 ? 1 : progress < 0.42 ? 2 : progress < 0.68 ? 3 : 4;
  const pts = hilbertPoints(order);
  const pad = 95;
  const size = 430;
  const ox = 265;
  const oy = pad;

  const d = pts
    .map(([nx, ny], idx) => `${idx === 0 ? "M" : "L"} ${(ox + nx * size).toFixed(1)} ${(oy + ny * size).toFixed(1)}`)
    .join(" ");

  return (
    <svg width="960" height="620" viewBox="0 0 960 620">
      <rect x="20" y="20" width="920" height="580" rx="28" fill="#0F172A" stroke="#38BDF8" strokeWidth="2.5" />
      <text x="480" y="68" textAnchor="middle" fill="#94A3B8" fontSize="26" fontFamily="DejaVu Sans, sans-serif">
        {ui.hilbertTitle(order, pts.length)}
      </text>
      <rect x={ox} y={oy} width={size} height={size} fill="#1E293B" stroke="#64748B" strokeWidth="2.5" />
      <path d={d} fill="none" stroke="#34D399" strokeWidth={order >= 4 ? 3 : 5} strokeLinecap="round" strokeLinejoin="round" />
      <text x="480" y="572" textAnchor="middle" fill="#FACC15" fontSize="22" fontWeight="bold" fontFamily="DejaVu Sans, sans-serif">
        {ui.hilbertFooter}
      </text>
    </svg>
  );
};

const ProofStepsVisual: React.FC<{ progress: number; ui: VisualStrings; params?: Record<string, unknown> }> = ({
  progress,
  ui,
  params,
}) => {
  const steps = Array.isArray(params?.steps) ? (params.steps as string[]) : ui.defaultSteps;
  const visible = Math.max(1, Math.ceil(progress * steps.length));
  return (
    <svg width="960" height="620" viewBox="0 0 960 620">
      <rect x="20" y="20" width="920" height="580" rx="28" fill="#0F172A" stroke="#38BDF8" strokeWidth="2.5" />
      {steps.slice(0, visible).map((s, idx) => (
        <g key={idx} transform={`translate(56, ${68 + idx * 140})`}>
          <rect width="848" height="114" rx="18" fill="#1E293B" stroke="#34D399" strokeWidth="2.5" />
          <foreignObject x="28" y="10" width="792" height="94">
            <div
              style={{
                width: "100%",
                height: "100%",
                display: "flex",
                alignItems: "center",
                color: "#F8FAFC",
                fontSize: 24,
                lineHeight: 1.25,
                fontWeight: 700,
                fontFamily: "DejaVu Sans, sans-serif",
              }}
            >
              {idx + 1}. {s}
            </div>
          </foreignObject>
        </g>
      ))}
    </svg>
  );
};

const CompareBarsVisual: React.FC<{ progress: number; ui: VisualStrings; params?: Record<string, unknown> }> = ({
  progress,
  ui,
  params,
}) => {
  const rawBars = Array.isArray(params?.bars)
    ? (params.bars as Array<{ label: string; value: number; unit?: string; color?: string }>)
    : ui.defaultBars;
  const title = typeof params?.title === "string" ? params.title : ui.defaultCompareTitle;
  const maxVal = Math.max(0.001, ...rawBars.map((b) => Number(b.value) || 0));
  const ease = Math.min(1, progress * 1.45);

  return (
    <svg width="960" height="620" viewBox="0 0 960 620">
      <rect x="20" y="20" width="920" height="580" rx="28" fill="#0F172A" stroke="#38BDF8" strokeWidth="2.5" />
      <text x="480" y="76" textAnchor="middle" fill="#94A3B8" fontSize="26" fontFamily="DejaVu Sans, sans-serif">
        {title}
      </text>
      {rawBars.slice(0, 4).map((bar, idx) => {
        const y = 135 + idx * 112;
        const barW = Math.max(24, (Number(bar.value) / maxVal) * 560 * ease);
        const col = bar.color || (idx % 2 === 0 ? "#38BDF8" : "#34D399");
        return (
          <g key={idx}>
            <text x="70" y={y + 26} fill="#E2E8F0" fontSize="24" fontWeight="bold" fontFamily="DejaVu Sans, sans-serif">
              {bar.label}
            </text>
            <rect x="70" y={y + 40} width="780" height="40" rx="12" fill="#1E293B" />
            <rect x="70" y={y + 40} width={barW} height="40" rx="12" fill={col} />
            <text
              x={84 + barW}
              y={y + 69}
              fill="#F8FAFC"
              fontSize="24"
              fontWeight="bold"
              fontFamily="DejaVu Sans, sans-serif"
            >
              {bar.value}
              {bar.unit || ""}
            </text>
          </g>
        );
      })}
    </svg>
  );
};

const ParabolaHangtimeVisual: React.FC<{ progress: number; ui: VisualStrings; params?: Record<string, unknown> }> = ({
  progress,
  ui,
  params,
}) => {
  const title = typeof params?.title === "string" ? params.title : ui.defaultParabolaTitle;
  const t = Math.min(1, Math.max(0, progress * 1.15));
  const x0 = 110;
  const x1 = 850;
  const baseY = 510;
  const peakH = 340;
  const curX = x0 + (x1 - x0) * t;
  const curY = baseY - peakH * (4 * t * (1 - t));
  const topBandY = baseY - peakH * 0.75;

  const curvePts: string[] = [];
  for (let i = 0; i <= 60; i++) {
    const u = i / 60;
    const px = x0 + (x1 - x0) * u;
    const py = baseY - peakH * (4 * u * (1 - u));
    curvePts.push(`${i === 0 ? "M" : "L"} ${px.toFixed(1)} ${py.toFixed(1)}`);
  }

  return (
    <svg width="960" height="620" viewBox="0 0 960 620">
      <rect x="20" y="20" width="920" height="580" rx="28" fill="#0F172A" stroke="#38BDF8" strokeWidth="2.5" />
      <text x="480" y="72" textAnchor="middle" fill="#94A3B8" fontSize="24" fontFamily="DejaVu Sans, sans-serif">
        {title}
      </text>
      <rect x="90" y={baseY - peakH - 12} width="780" height={peakH * 0.25 + 12} fill="rgba(250, 204, 21, 0.12)" />
      <line x1="90" y1={topBandY} x2="870" y2={topBandY} stroke="#FACC15" strokeWidth="2" strokeDasharray="8 6" />
      <text x="860" y={topBandY - 12} textAnchor="end" fill="#FACC15" fontSize="20" fontFamily="DejaVu Sans, sans-serif">
        {ui.parabolaTopBand}
      </text>
      <line x1="90" y1={baseY} x2="870" y2={baseY} stroke="#64748B" strokeWidth="3" />
      <path d={curvePts.join(" ")} fill="none" stroke="#38BDF8" strokeWidth="5" />
      <circle cx={curX} cy={curY} r="18" fill="#FB923C" stroke="#FEF08A" strokeWidth="4" />
    </svg>
  );
};

const TimelineCardsVisual: React.FC<{ progress: number; ui: VisualStrings; params?: Record<string, unknown> }> = ({
  progress,
  ui,
  params,
}) => {
  const items = Array.isArray(params?.items)
    ? (params.items as Array<{ label: string; detail: string }>)
    : ui.defaultTimeline;
  const visible = Math.max(1, Math.ceil(progress * items.length));
  return (
    <svg width="960" height="620" viewBox="0 0 960 620">
      <rect x="20" y="20" width="920" height="580" rx="28" fill="#0F172A" stroke="#38BDF8" strokeWidth="2.5" />
      <line x1="90" y1="310" x2="870" y2="310" stroke="#334155" strokeWidth="6" strokeLinecap="round" />
      {items.slice(0, 4).map((it, idx) => {
        const cx = 180 + idx * (600 / Math.max(1, Math.min(4, items.length) - 1));
        const active = idx < visible;
        return (
          <g key={idx} opacity={active ? 1 : 0.28}>
            <circle cx={cx} cy="310" r="22" fill={active ? "#34D399" : "#1E293B"} stroke="#34D399" strokeWidth="4" />
            <text x={cx} y="255" textAnchor="middle" fill="#FACC15" fontSize="24" fontWeight="bold" fontFamily="DejaVu Sans, sans-serif">
              {it.label}
            </text>
            <text x={cx} y="375" textAnchor="middle" fill="#E2E8F0" fontSize="20" fontFamily="DejaVu Sans, sans-serif">
              {it.detail}
            </text>
          </g>
        );
      })}
    </svg>
  );
};

export const MathVisuals: React.FC<MathVisualsProps> = ({ visual, progress, language }) => {
  const ui = getVisualStrings(language);
  switch (visual.template) {
    case "number_line_limit":
      return <NumberLineLimitVisual progress={progress} ui={ui} />;
    case "gabriel_horn":
      return <GabrielHornVisual progress={progress} ui={ui} />;
    case "hilbert_curve":
      return <HilbertCurveVisual progress={progress} ui={ui} />;
    case "compare_bars":
      return <CompareBarsVisual progress={progress} ui={ui} params={visual.params} />;
    case "parabola_hangtime":
      return <ParabolaHangtimeVisual progress={progress} ui={ui} params={visual.params} />;
    case "timeline_cards":
      return <TimelineCardsVisual progress={progress} ui={ui} params={visual.params} />;
    default:
      return <ProofStepsVisual progress={progress} ui={ui} params={visual.params} />;
  }
};
