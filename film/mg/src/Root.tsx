import React from "react";
import {Composition} from "remotion";
import {Keynote} from "./Keynote";
import {Timer} from "./Timer";
import timeline from "./timeline.json";

export const FPS = 60;
export const Root: React.FC = () => (
  <>
    <Composition id="Keynote" component={Keynote} durationInFrames={Math.ceil(timeline.total * FPS)} fps={FPS} width={1280} height={720} />
    <Composition id="Timer" component={Timer} durationInFrames={Math.ceil(timeline.total * FPS)} fps={FPS} width={140} height={140} />
  </>
);
