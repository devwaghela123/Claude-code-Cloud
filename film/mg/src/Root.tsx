import React from "react";
import {Composition} from "remotion";
import {Keynote} from "./Keynote";
import {Timer} from "./Timer";
import {Machine} from "./Machine";
import timeline from "./timeline.json";
import {Film02, F02_TOTAL} from "./f02/Film02";
import {Recap02} from "./f02/Recap02";
import {C03, C03_FRAMES} from "./f03/C03";
import {Film03, F03_TOTAL} from "./f03/Film03";

export const FPS = 60;
export const Root: React.FC = () => (
  <>
    <Composition id="Keynote" component={Keynote} durationInFrames={Math.ceil(timeline.total * FPS)} fps={FPS} width={1280} height={720} />
    <Composition id="Timer" component={Timer} durationInFrames={Math.ceil(timeline.total * FPS)} fps={FPS} width={140} height={140} />
    <Composition id="Film02" component={Film02} durationInFrames={Math.ceil(F02_TOTAL * 30)} fps={30} width={1280} height={720} />
    <Composition id="Recap02" component={Recap02} durationInFrames={300} fps={30} width={1280} height={720} />
    <Composition id="C03" component={C03} durationInFrames={C03_FRAMES} fps={1} width={1280} height={720} />
    <Composition id="Film03" component={Film03} durationInFrames={Math.ceil(F03_TOTAL * 30)} fps={30} width={1280} height={720} />
    <Composition id="Machine" component={Machine} durationInFrames={900} fps={30} width={1920} height={1080} />
  </>
);
