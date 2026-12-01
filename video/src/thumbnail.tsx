import React from "react";
import {AbsoluteFill, Img} from "remotion";

export type ThumbnailProps = {
  projectName: string;
  projectNameFontSize?: number;
  lines: string[];
  series: string;
  languageLabel: string;
  artwork: string;
  artworkAlt: string;
  artworkLabel: string;
  contain: boolean;
  accent: string;
};

export const thumbnailDefaults: ThumbnailProps = {
  projectName: "Owli-AI",
  lines: ["Videocasts"],
  series: "Owli-AI Videocasts",
  languageLabel: "DE",
  artwork: "",
  artworkAlt: "",
  artworkLabel: "",
  contain: false,
  accent: "#007569",
};

export const Thumbnail: React.FC<ThumbnailProps> = ({
  projectName, projectNameFontSize = 73, lines, series, languageLabel, artwork, artworkAlt, artworkLabel, contain, accent,
}) => (
  <AbsoluteFill style={{backgroundColor: "#102638", color: "#fff9ef", fontFamily: "DejaVu Sans, sans-serif"}}>
    <div style={{position: "absolute", top: 56, left: 64, display: "flex", gap: 16, alignItems: "center"}}>
      <div style={{backgroundColor: accent, width: 12, height: 32, borderRadius: 5}}/>
      <div style={{fontSize: 26, fontWeight: 700}}>{series}</div>
    </div>
    <div style={{
      position: "absolute", top: 176, left: 64, width: 572, height: 360,
      display: "flex", flexDirection: "column", justifyContent: "center", gap: 22,
    }}>
      <div style={{fontSize: projectNameFontSize, fontWeight: 700, letterSpacing: -3.5, lineHeight: 1.06}}>{projectName}</div>
      <div style={{fontSize: 48, lineHeight: 1.2, fontWeight: 600}}>
        {lines.map((line) => <div key={line}>{line}</div>)}
      </div>
    </div>
    <div style={{
      position: "absolute", bottom: 57, left: 64, padding: "6px 15px",
      border: "2px solid #a9bfce", borderRadius: 6, fontSize: 26, fontWeight: 700, letterSpacing: 1,
    }}>{languageLabel}</div>
    <div style={{
      position: "absolute", top: 40, right: 40, width: 566, height: 640,
      borderRadius: 24, overflow: "hidden", backgroundColor: "#f1eade",
    }}>
      {artwork && <Img src={artwork} alt={artworkAlt} style={{
        position: "absolute", top: 0, left: 0, width: "100%", height: "100%",
        objectFit: contain ? "contain" : "cover",
      }}/>}
      <div style={{
        position: "absolute", left: 24, bottom: 58, backgroundColor: "#102638",
        padding: "8px 14px", borderRadius: 6, fontSize: 26, fontWeight: 700,
      }}>{artworkLabel}</div>
    </div>
  </AbsoluteFill>
);
