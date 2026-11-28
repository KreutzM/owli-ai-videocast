import React from "react";
import {Audio} from "@remotion/media";
import {AbsoluteFill, Freeze, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import type {VideoManifest} from "./types";
import {PodcastVideo} from "./video";

export function episodeTiming(props: VideoManifest, fps: number) {
  const frames = (ms: number) => Math.ceil(ms * fps / 1000);
  const intro = frames(props.branding?.introMs ?? 0);
  const body = frames(props.durationMs);
  const outro = frames(props.branding?.outroMs ?? 0);
  const pause = frames(props.branding?.pauseBeforeOutroMs ?? 0);
  return {intro, body, pause, outro, total: intro + body + pause + outro};
}

export const Episode: React.FC<VideoManifest> = (props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const branding = props.branding;
  if (!branding) return <PodcastVideo {...props}/>;
  const {intro, body, pause, outro} = episodeTiming(props, fps);
  const end = intro + body + pause;
  const holding = frame >= intro + body && frame < end;
  const fade = Math.min(8, Math.floor(body / 2));
  const card = (src: string, opacity: number, title?: string) => (
    <AbsoluteFill style={{backgroundColor: "white", opacity}}>
      <Img src={staticFile(src)} style={{width: "100%", height: "100%", objectFit: "contain"}}/>
      {title && <div style={{
        position: "absolute", top: 468, left: 108, right: 112, bottom: 270,
        fontFamily: "DejaVu Sans, sans-serif", fontSize: title.length > 95 ? 60 : 81,
        fontWeight: 700, lineHeight: 1.15, color: "#112943", overflowWrap: "anywhere",
      }}>{title}</div>}
    </AbsoluteFill>
  );
  return <AbsoluteFill>
    <Freeze frame={intro + body - 1} active={holding}>
      <Sequence from={intro} durationInFrames={body}>
        <PodcastVideo {...props} audio={holding ? null : props.audio}/>
      </Sequence>
    </Freeze>
    {frame < intro + fade && card(branding.intro, frame < intro ? 1 : (intro + fade - frame) / fade,
      branding.showEpisodeTitle ? props.title : undefined)}
    {frame >= end - fade && card(branding.outro, frame >= end ? 1 : (frame - end + fade) / fade)}
    {branding.narration && <Sequence from={end} durationInFrames={outro}>
      <Audio src={staticFile(branding.narration)}/>
    </Sequence>}
  </AbsoluteFill>;
};
