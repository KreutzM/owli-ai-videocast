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
