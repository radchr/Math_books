import React from "react";
import { Composition } from "remotion";
import { AnthologyVideo } from "./AnthologyVideo";
import { AksiomaCinema } from "./AksiomaCinema";
import { HybridExplainer16x9 } from "./HybridExplainer16x9";
import { HybridShortDemo, type HybridShortProps } from "./HybridShortDemo";
import { TifoBoard } from "./tifo/TifoPitch";
import { INVERTED_FULLBACK_SCENARIO } from "./tifo/invertedFullbackScenario";
import type { AnthologyBundle } from "./types";

const DEFAULT_BUNDLE: AnthologyBundle = {
  schemaVersion: 1,
  id: "demo",
  language: "ru",
  title: "3 теоремы, которые звучат как ложь",
  subtitle: "Но они строго доказаны математикой",
  theme: "dark_axiom",
  fps: 30,
  width: 1920,
  height: 1080,
  introFrames: 75,
  outroFrames: 45,
  totalFrames: 300,
  totalDurationSeconds: 10,
  editorialDossierSha256: "demo",
  chapters: [
    {
      index: 1,
      totalChapters: 1,
      id: "01_zero_nine",
      badge: "АНАЛИЗ",
      title: "0.(9) строго равно 1",
      subtitle: "Бесконечная дробь без зазора",
      formula: "0.999\\ldots = \\sum_{k=1}^{\\infty} \\frac{9}{10^k} = 1",
      takeaway: "Между 0.(9) и 1 нельзя вставить ни одного вещественного числа.",
      visual: { template: "number_line_limit" },
      startFrame: 75,
      cardFrames: 54,
      narrationFrames: 126,
      durationFrames: 180,
      durationSeconds: 4.2,
      words: [],
    },
  ],
};

export const RemotionRoot: React.FC = () => {
  const calcMeta = ({ props }: { props: Record<string, unknown> }) => {
    const bundle = props as unknown as AnthologyBundle;
    return {
      durationInFrames: Math.max(1, bundle.totalFrames),
      fps: bundle.fps || 30,
      width: bundle.width || 1920,
      height: bundle.height || 1080,
    };
  };

  return (
    <>
      <Composition
        id="AnthologyVideo"
        component={AnthologyVideo as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={DEFAULT_BUNDLE.totalFrames}
        fps={DEFAULT_BUNDLE.fps}
        width={DEFAULT_BUNDLE.width}
        height={DEFAULT_BUNDLE.height}
        defaultProps={DEFAULT_BUNDLE}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="AksiomaCinema"
        component={AksiomaCinema as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={DEFAULT_BUNDLE.totalFrames}
        fps={DEFAULT_BUNDLE.fps}
        width={DEFAULT_BUNDLE.width}
        height={DEFAULT_BUNDLE.height}
        defaultProps={DEFAULT_BUNDLE}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="HybridExplainer16x9"
        component={HybridExplainer16x9 as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={DEFAULT_BUNDLE.totalFrames}
        fps={DEFAULT_BUNDLE.fps}
        width={DEFAULT_BUNDLE.width}
        height={DEFAULT_BUNDLE.height}
        defaultProps={DEFAULT_BUNDLE}
        calculateMetadata={calcMeta}
      />
      <Composition
        id="HybridShortDemo"
        component={HybridShortDemo as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={521}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ fps: 30, width: 1080, height: 1920, totalFrames: 521, words: [] } as HybridShortProps}
        calculateMetadata={({ props }) => {
          const p = props as unknown as HybridShortProps;
          return {
            durationInFrames: Math.max(1, p.totalFrames || 521),
            fps: p.fps || 30,
            width: p.width || 1080,
            height: p.height || 1920,
          };
        }}
      />
      <Composition
        id="TifoTacticsDemo"
        component={TifoBoard as unknown as React.FC<Record<string, unknown>>}
        durationInFrames={INVERTED_FULLBACK_SCENARIO.totalFrames}
        fps={INVERTED_FULLBACK_SCENARIO.fps}
        width={INVERTED_FULLBACK_SCENARIO.width}
        height={INVERTED_FULLBACK_SCENARIO.height}
        defaultProps={{ scenario: INVERTED_FULLBACK_SCENARIO }}
      />
    </>
  );
};
