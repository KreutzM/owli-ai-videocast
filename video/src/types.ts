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

type BoardCamera = {right: BoardVector; up: BoardVector; center: BoardVector; pixelsPerUnit: number};
type BoardPrimitive = {
  kind: "rotate" | "translate"; axis: 0 | 1 | 2; amount: number;
  space: "local" | "world"; base: BoardTransform; post?: BoardTransform;
};
type RigidView = {
  type: "rigid"; endMs: number; camera: BoardCamera; primitive: BoardPrimitive;
  valueLabel: string; matrixLabel: string; rotationOnly?: boolean; postLabel?: string;
  showTarget?: boolean; planarAngleLabel?: string; postCallout?: "left" | "right"; focusCell?: [number, number];
  probe?: {vector: BoardVector; w: 0 | 1; inputLabel: string; outputLabel: string; fixed?: boolean};
};
type ConstructionView = {
  type: "construction"; endMs: number; camera: BoardCamera;
  from: [BoardVector, BoardVector]; to: [BoardVector, BoardVector];
  footLabels: [string, string]; distanceLabel: string; solutionDetail?: string;
};
export type BoardMotionView = RigidView | ConstructionView;

export type MathBoardData = {
  cadPanel?: {width: number; height: number};
  steps: {
    atMs: number;
    title: string;
    detail: string;
    rotationMotion?: {label: string; axis: "x" | "y" | "z"; endMs: number; angleRad: number; base: BoardTransform};
    motionView?: BoardMotionView;
    comparisonView?: BoardMotionView;
    notes?: string[];
    cellHighlights?: {matrix: number; row?: number; column?: number}[];
    dotProduct?: {row: number; column: number; termTimesMs: number[]};
    matrices: {label: string; rows: (number | string)[][]; headers?: string[]}[];
    frames: {label: string; transform: BoardTransform}[];
    segments: {from: BoardVector; to: BoardVector; color: string; label?: string}[];
  }[];
};
