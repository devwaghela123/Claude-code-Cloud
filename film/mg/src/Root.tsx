import React from "react";
import {Composition} from "remotion";
import {Keynote} from "./Keynote";
import {Timer} from "./Timer";
import {Machine} from "./Machine";
import timeline from "./timeline.json";

export const FPS = 60;
export const Root: React.FC = () => (
  <>
    <Composition id="Keynote" component={Keynote} durationInFrames={Math.ceil(timeline.total * FPS)} fps={FPS} width={1280} height={720} />
    <Composition id="Timer" component={Timer} durationInFrames={Math.ceil(timeline.total * FPS)} fps={FPS} width={140} height={140} />
    <Composition id="Machine" component={Machine} durationInFrames={900} fps={30} width={1920} height={1080} />
  </>
);
