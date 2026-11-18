import React from "react";
import {Composition} from "remotion";
import {PodcastVideo} from "./video";
import {demo} from "./demo";

export const Root: React.FC = () => (
  <Composition
    id="OwliPodcast"
    component={PodcastVideo}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={450}
    defaultProps={demo}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.max(1, Math.ceil(props.durationMs * 30 / 1000))
    })}
  />
);
