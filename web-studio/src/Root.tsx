import React from "react";
import { Composition } from "remotion";
import { StoryComposition, StoryData } from "./StoryComposition";
import storyJson from "./story.json";

const story = storyJson as StoryData;
const FPS = story.fps || 30;
const DURATION_FRAMES = Math.max(30, Math.round((story.durationSec || 10) * FPS));

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="RobloxShort"
      component={StoryComposition}
      durationInFrames={DURATION_FRAMES}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ story }}
    />
  );
};
