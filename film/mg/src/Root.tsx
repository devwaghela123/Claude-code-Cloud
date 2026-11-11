import React from "react";
import {Composition} from "remotion";
import {Keynote} from "./Keynote";
import {Timer} from "./Timer";
import {Machine} from "./Machine";
import timeline from "./timeline.json";
import {Film02, F02_TOTAL} from "./f02/Film02";
import {Film01, F01_TOTAL} from "./f01/Film01";
import {Film01X, F01X_TOTAL} from "./f01x/Film01X";
import {Film04, F04_TOTAL} from "./f04/Film04";
import {Film04X, F04X_TOTAL} from "./f04x/Film04X";
import {Film05, F05_TOTAL} from "./f05/Film05";
import {Film05T, F05T_TOTAL} from "./f05/Film05T";

export const FPS = 60;
export const Root: React.FC = () => (
  <>
    <Composition id="Keynote" component={Keynote} durationInFrames={Math.ceil(timeline.total * FPS)} fps={FPS} width={1280} height={720} />
    <Composition id="Timer" component={Timer} durationInFrames={Math.ceil(timeline.total * FPS)} fps={FPS} width={140} height={140} />
    <Composition id="Film04" component={Film04} durationInFrames={Math.ceil(F04_TOTAL * 30)} fps={30} width={1280} height={720} />
    <Composition id="Film05T" component={Film05T} durationInFrames={Math.ceil(F05T_TOTAL * 60)} fps={60} width={1280} height={720} />
    <Composition id="Film05" component={Film05} durationInFrames={Math.ceil(F05_TOTAL * 60)} fps={60} width={1280} height={720} />
    <Composition id="Film04X" component={Film04X} durationInFrames={Math.ceil(F04X_TOTAL * 30)} fps={30} width={1280} height={720} />
      <Composition id="Film01" component={Film01} durationInFrames={Math.ceil(F01_TOTAL * 30)} fps={30} width={1280} height={720} />
    <Composition id="Film01X" component={Film01X} durationInFrames={Math.ceil(F01X_TOTAL * 30)} fps={30} width={1280} height={720} />
    <Composition id="Film02" component={Film02} durationInFrames={Math.ceil(F02_TOTAL * 30)} fps={30} width={1280} height={720} />
    <Composition id="Machine" component={Machine} durationInFrames={900} fps={30} width={1920} height={1080} />
  </>
);
