import React from "react";
import {Audio} from "@remotion/media";
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import type {VideoManifest} from "./types";
import {PodcastVideo} from "./video";

export function episodeTiming(props: VideoManifest, fps: number) {
  const frames = (ms: number) => Math.ceil(ms * fps / 1000);
  const intro = frames(props.branding?.introMs ?? 0);
  const body = frames(props.durationMs);
  const outro = frames(props.branding?.outroMs ?? 0);
  return {intro, body, outro, total: intro + body + outro};
}

export const Episode: React.FC<VideoManifest> = (props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const branding = props.branding;
  if (!branding) return <PodcastVideo {...props}/>;
  const {intro, body, outro} = episodeTiming(props, fps);
  const end = intro + body;
  const fade = Math.min(8, Math.floor(body / 2));
  const card = (src: string, opacity: number) => (
    <AbsoluteFill style={{backgroundColor: "white", opacity}}>
      <Img src={staticFile(src)} style={{width: "100%", height: "100%", objectFit: "contain"}}/>
    </AbsoluteFill>
  );
  return <AbsoluteFill>
    <Sequence from={intro} durationInFrames={body}><PodcastVideo {...props}/></Sequence>
    {frame < intro + fade && card(branding.intro, frame < intro ? 1 : (intro + fade - frame) / fade)}
    {frame >= end - fade && card(branding.outro, frame >= end ? 1 : (frame - end + fade) / fade)}
    {branding.narration && <Sequence from={end} durationInFrames={outro}>
      <Audio src={staticFile(branding.narration)}/>
    </Sequence>}
  </AbsoluteFill>;
};
