export type Scene = {
  id: string;
  type: "title" | "image" | "diagram" | "model";
  startMs: number;
  endMs: number;
  heading: string;
  subheading?: string;
  asset?: string;
  illustration?: boolean;
  fadeOutMs?: number;
  motion?: "static" | "slow-zoom" | "pan-left";
  layout?: "full-bleed" | "teaching";
  pathComparison?: PathComparison;
  planarFK?: PlanarFKData;
  transformProduct?: TransformProductData;
  mathBoard?: MathBoardData;
  annotations?: Annotation[];
  modelPlayback?: {startMs: number; endMs: number};
};

export type TransformProductData = {
  left: string;
  factors: string[];
  accent: string;
  highlights: {startMs: number; endMs: number; factor: number}[];
};

export type PlanarFKData = {
  lengths: [number, number];
  keyframes: {atMs: number; qDeg: [number, number]}[];
  steps: {q1Ms: number; q2Ms: number; xMs: number; yMs: number; sumMs: number};
};

export type Movement = "ptp" | "lin" | "circ";

export type MotionComparison = {
  joint: string;
  showFromMs: number;
  timesMs: number[];
  angleDeg: Record<Movement, number[]>;
  speedDegPerS: Record<Movement, number[]>;
};

export type PathComparison = Record<Movement, number[][]> & {motion?: MotionComparison; only?: Movement};

export type Annotation = {
  text: string;
  startMs: number;
  endMs: number;
  x: number;
  y: number;
  width?: number;
  style?: "title" | "label" | "note" | "formula";
};

export type Caption = {startMs: number; endMs: number; text: string};

export type VideoManifest = {
  version: 1;
  branding?: Branding;
  id: string;
  language: string;
  title: string;
  durationMs: number;
  audio?: string | null;
  scenes: Scene[];
  captions?: Caption[];
  burnCaptions?: boolean;
  reserveSubtitleSpace?: boolean;
  presentation?: "editorial";
};

export type Branding = {
  intro: string;
  outro: string;
  introMs: number;
  outroMs: number;
  pauseBeforeOutroMs?: number;
  narration?: string;
  showEpisodeTitle?: boolean;
};

type BoardVector = [number, number, number];
type BoardRow = [number, number, number, number];
type BoardTransform = [BoardRow, BoardRow, BoardRow, BoardRow];

export type MathBoardData = {
  steps: {
    atMs: number;
    title: string;
    detail: string;
    rotationMotion?: {label: string; axis: "x" | "y" | "z"; endMs: number; angleRad: number; base: BoardTransform};
    dotProduct?: {row: number; column: number; termTimesMs: number[]};
    matrices: {label: string; rows: (number | string)[][]; headers?: string[]}[];
    frames: {label: string; transform: BoardTransform}[];
    segments: {from: BoardVector; to: BoardVector; color: string; label?: string}[];
  }[];
};
