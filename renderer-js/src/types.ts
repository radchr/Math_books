export interface WordTiming {
  word: string;
  start: number;
  end: number;
}

export interface ChapterVisual {
  template:
    | "number_line_limit"
    | "gabriel_horn"
    | "hilbert_curve"
    | "parabola_hangtime"
    | "proof_steps"
    | "compare_bars"
    | "timeline_cards"
    | "golden_phyllotaxis"
    | "fourier_epicycles"
    | "koch_crystal";
  params?: Record<string, unknown>;
}

export interface BeatBundle {
  id: string;
  sceneId: string;
  subtitle: string;
  formula: string;
  takeaway: string;
  visual: ChapterVisual;
  startOffsetFrames: number;
  durationFrames: number;
  narrationFrames: number;
  durationSeconds: number;
  words: WordTiming[];
}

export interface ChapterBundle {
  index: number;
  totalChapters: number;
  id: string;
  badge: string;
  title: string;
  subtitle: string;
  formula: string;
  takeaway: string;
  visual: ChapterVisual;
  startFrame: number;
  cardFrames: number;
  narrationFrames: number;
  durationFrames: number;
  durationSeconds: number;
  words: WordTiming[];
  beats?: BeatBundle[];
}

export interface AnthologyBundle {
  schemaVersion: number;
  id: string;
  language: string;
  title: string;
  subtitle: string;
  theme: string;
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  outroFrames: number;
  totalFrames: number;
  totalDurationSeconds: number;
  editorialDossierSha256: string;
  chapters: ChapterBundle[];
}
