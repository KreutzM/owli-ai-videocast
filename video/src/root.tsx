import React from "react";
import {Composition} from "remotion";
import {Episode, episodeTiming} from "./episode";
import {demo} from "./demo";

export const Root: React.FC = () => (
  <Composition
    id="OwliPodcast"
    component={Episode}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={450}
    defaultProps={demo}
    calculateMetadata={({props}) => ({
      durationInFrames: episodeTiming(props, 30).total
    })}
  />
);
