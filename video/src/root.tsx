import React from "react";
import {Composition, Still} from "remotion";
import {Episode, episodeTiming} from "./episode";
import {demo} from "./demo";
import {Thumbnail, thumbnailDefaults} from "./thumbnail";

export const Root: React.FC = () => (
  <>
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
    <Composition
      id="OwliPodcastPreview"
      component={Episode}
      width={1920}
      height={1080}
      fps={15}
      durationInFrames={225}
      defaultProps={demo}
      calculateMetadata={({props}) => ({
        durationInFrames: episodeTiming(props, 15).total
      })}
    />
    <Still
      id="OwliThumbnail"
      component={Thumbnail}
      width={1280}
      height={720}
      defaultProps={thumbnailDefaults}
    />
  </>
);
