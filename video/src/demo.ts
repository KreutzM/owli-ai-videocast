import type {VideoManifest} from "./types";

// Edited and rendered episode props are supplied via --props.
// This built-in demo allows Studio to open without any audio or media assets.
export const demo: VideoManifest = {
  version: 1,
  id: "example",
  language: "de",
  title: "Owli-AI – Videocast-Demo",
  durationMs: 15000,
  audio: null,
  scenes: [
    {id: "intro", type: "title", startMs: 0, endMs: 5000, heading: "Owli-AI Videocast", subheading: "Wissenschaft verständlich visualisiert"},
    {id: "concept", type: "diagram", startMs: 5000, endMs: 11500, heading: "Audio → Zeitmarken → Bilder → Video", subheading: "WhisperX · Codex · Remotion"},
    {id: "outro", type: "title", startMs: 11500, endMs: 15000, heading: "owli-ai.com", subheading: "Beispielkomposition ohne Originalaudio"}
  ],
  captions: []
};
