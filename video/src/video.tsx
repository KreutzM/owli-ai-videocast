import React from "react";
import {Audio} from "@remotion/media";
import {
  AbsoluteFill, Img, Sequence, interpolate,
  staticFile, useCurrentFrame, useVideoConfig
} from "remotion";
import {MathBoard} from "./math-board";
import {TransformProduct} from "./transform-product";
import {PlanarFK} from "./planar-fk";
import {ModelScene} from "./model";
import type {Scene, VideoManifest} from "./types";

const COLORS = {
  background: "#071728",
  accent: "#68DCE5",
  light: "#F5FAFF",
  muted: "#A5B7C7",
};

const fullScreen: React.CSSProperties = {
  background: COLORS.background,
  color: COLORS.light,
  fontFamily: "Inter, DejaVu Sans, Arial, sans-serif",
};

type SceneContentProps = {scene: Scene; editorial: boolean; illustrationLabel: string; heightScale: number};

const annotationStyles = {
  title: {fontSize: 106, fontWeight: 750, lineHeight: 1.01, letterSpacing: -4, textShadow: "0 4px 16px #07121d"},
  label: {fontSize: 38, fontWeight: 650, lineHeight: 1.18, background: "#102632f5", padding: "14px 20px"},
  formula: {fontSize: 41, fontWeight: 700, lineHeight: 1.15, color: "#76DEEA"},
  note: {fontSize: 29, fontWeight: 570, lineHeight: 1.25, background: "#102632f5", padding: "10px 17px"},
} satisfies Record<string, React.CSSProperties>;

const SceneAnnotations: React.FC<{scene: Scene}> = ({scene}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = (frame + Math.ceil(scene.startMs * fps / 1000)) * 1000 / fps - scene.startMs;
  return (scene.annotations ?? []).map((annotation, index) => {
    if (now < annotation.startMs || now >= annotation.endMs) return null;
    return <div key={index} style={{
      position: "absolute", left: `${annotation.x}%`, top: `${annotation.y}%`,
      width: annotation.width === undefined ? undefined : `${annotation.width}%`,
      maxWidth: `${100 - annotation.x}%`, whiteSpace: "pre-line", borderRadius: 8,
      ...annotationStyles[annotation.style ?? "label"],
      ...(scene.layout === "teaching" ? {background: "transparent", padding: 0,
        boxSizing: "border-box", fontSize: annotation.style === "formula" ? 39 : annotation.y < 5 ? 43 : annotation.y < 18 ? 31 : 29} : {}),
    }}>{annotation.text}</div>;
  });
};

const SceneContent: React.FC<SceneContentProps> = ({scene, editorial, illustrationLabel, heightScale}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const remainingMs = scene.endMs - scene.startMs - frame * 1000 / fps;
  const fadeOut = scene.fadeOutMs ? Math.max(0, Math.min(1, remainingMs / scene.fadeOutMs)) : 1;
  const opacity = interpolate(frame, [0, 10, 20], [0, 0.8, 1], {extrapolateRight: "clamp"});
  const scale = scene.motion === "slow-zoom"
    ? interpolate(frame, [0, Math.max(1, Math.ceil((scene.endMs - scene.startMs) * fps / 1000))], [1, 1.07], {extrapolateRight: "clamp"})
    : 1;

  if (scene.mathBoard) return <MathBoard board={scene.mathBoard} heading={scene.heading} sceneStartMs={scene.startMs} product={scene.transformProduct}
    cad={scene.type==="model"?<ModelScene scene={scene} heightScale={heightScale} panelSize={scene.mathBoard.cadPanel??{width:760,height:490}}/>:undefined}/>;

  if (scene.planarFK) return <AbsoluteFill style={{background: "#132832"}}><PlanarFK diagram={scene.planarFK} /></AbsoluteFill>;

  if (scene.type === "model") return <ModelScene scene={scene} heightScale={heightScale} />;

  if (scene.layout === "full-bleed" && scene.asset) {
    return (
      <AbsoluteFill style={{...fullScreen, overflow: "hidden", opacity: fadeOut}}>
        <Img src={staticFile(scene.asset)} style={{width: "100%", height: "100%", objectFit: scene.type === "diagram" ? "contain" : "cover", transform: `scale(${scale})`}} />
        {scene.illustration && <div style={{
          position: "absolute", right: "4.5%", bottom: "6%", ...annotationStyles.note,
        }}>{illustrationLabel}</div>}
      </AbsoluteFill>
    );
  }

  if (editorial && scene.asset) {
    if (scene.type === "diagram") {
      return (
        <AbsoluteFill style={{...fullScreen, background: "#f0e8d9", color: "#203a40", padding: "60px 90px 54px"}}>
          <h1 style={{fontSize: 66, lineHeight: 1.12, margin: 0}}>{scene.heading}</h1>
          <Img src={staticFile(scene.asset)} style={{flex: 1, width: "100%", minHeight: 0, objectFit: "contain"}} />
          <div style={{borderTop: "3px solid #97aaa0", paddingTop: 22, fontSize: 40, lineHeight: 1.22, minHeight: 100}}>
            {scene.subheading}
          </div>
        </AbsoluteFill>
      );
    }
    if (scene.type === "image") {
      return (
        <AbsoluteFill style={{...fullScreen, overflow: "hidden"}}>
          <Img src={staticFile(scene.asset)} style={{width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})`}} />
          {scene.illustration && <div style={{position: "absolute", right: 60, top: 42, background: "#203a40", padding: "10px 20px", fontSize: 30}}>{illustrationLabel}</div>}
          <div style={{position: "absolute", bottom: 0, width: "100%", boxSizing: "border-box", padding: "115px 90px 54px", background: "linear-gradient(transparent, rgba(8,23,30,.95) 72%)"}}>
            <h1 style={{fontSize: 74, margin: "0 0 12px"}}>{scene.heading}</h1>
            <div style={{fontSize: 38}}>{scene.subheading}</div>
          </div>
        </AbsoluteFill>
      );
    }
  }

  if (scene.type === "image" && scene.illustration && scene.asset) {
    return (
      <AbsoluteFill style={{...fullScreen, overflow: "hidden", opacity: opacity * fadeOut}}>
        <Img src={staticFile(scene.asset)} style={{width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})`}} />
        <div style={{position: "absolute", top: 42, left: 56, background: "#071728eb", color: "#fff", padding: "12px 20px", fontSize: 32}}>
          {scene.heading} · {illustrationLabel}
        </div>
      </AbsoluteFill>
    );
  }

  if (scene.type === "diagram" && scene.asset) {
    return (
      <AbsoluteFill style={{...fullScreen, padding: "70px 120px", opacity: opacity * fadeOut}}>
        <h1 style={{fontSize: 60, margin: "0 0 15px"}}>{scene.heading}</h1>
        <Img src={staticFile(scene.asset)} style={{width: "100%", height: 570, objectFit: "contain"}} />
        <div style={{fontSize: 36, textAlign: "center", color: COLORS.accent}}>{scene.subheading}</div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{...fullScreen, opacity: fadeOut, justifyContent: "center", alignItems: "center", overflow: "hidden"}}>
      {scene.type === "image" && scene.asset && (
        <Img
          src={staticFile(scene.asset)}
          style={{position: "absolute", width: "100%", height: "100%", objectFit: "cover", transform: "scale(" + scale + ")", opacity: 0.64}}
        />
      )}
      {scene.type === "diagram" && (
        <div style={{position: "absolute", inset: 170, border: "2px solid " + COLORS.accent, borderRadius: 40, opacity: 0.22}} />
      )}
      <div style={{zIndex: 2, opacity, width: "78%", textAlign: "center", background: "rgba(7,23,40,0.52)", padding: 42, borderRadius: 20}}>
        <div style={{fontSize: 72, lineHeight: 1.14, fontWeight: 750, letterSpacing: -1.5}}>{scene.heading}</div>
        {scene.subheading && <div style={{marginTop: 36, fontSize: 38, color: COLORS.accent}}>{scene.subheading}</div>}
      </div>
      <div style={{position: "absolute", bottom: 42, left: 72, letterSpacing: 4, fontSize: 24, color: COLORS.muted}}>OWLI-AI</div>
    </AbsoluteFill>
  );
};

export const PodcastVideo: React.FC<VideoManifest> = (props) => {
  const {fps} = useVideoConfig();
  const frame = useCurrentFrame();
  const nowMs = frame * 1000 / fps;
  const caption = props.burnCaptions !== false && props.captions?.find((c) => c.startMs <= nowMs && nowMs < c.endMs);
  const illustrationLabel = props.language === "en" ? "AI illustration" : "KI-Illustration";
  const heightScale = props.reserveSubtitleSpace ? .84 : 1;

  return (
    <AbsoluteFill style={fullScreen}>
      {props.audio && <Audio src={staticFile(props.audio)} />}
      {props.scenes.map((scene) => {
        const from = Math.ceil(scene.startMs * fps / 1000);
        const until = Math.ceil(scene.endMs * fps / 1000);
        if (until <= from) return null;
        return (
          <Sequence key={scene.id} from={from} durationInFrames={until - from}>
            <AbsoluteFill style={{height: `${heightScale * 100}%`}}>
              <SceneContent scene={scene} editorial={props.presentation === "editorial"}
                illustrationLabel={illustrationLabel} heightScale={heightScale} />
              {scene.annotations && <SceneAnnotations scene={scene} />}
              {scene.transformProduct && !scene.mathBoard && <TransformProduct product={scene.transformProduct} sceneStartMs={scene.startMs} />}
            </AbsoluteFill>
          </Sequence>
        );
      })}
      {caption && (
        <div style={{
          position: "absolute", bottom: 106, left: 200, width: 1520,
          textAlign: "center", zIndex: 10, padding: "16px 28px",
          color: "#FFFFFF", background: "rgba(0,0,0,0.76)",
          fontSize: 48, lineHeight: 1.35, borderRadius: 16
        }}>
          {caption.text}
        </div>
      )}
    </AbsoluteFill>
  );
};
