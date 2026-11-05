import {Config} from "@remotion/cli/config";
Config.setChromiumOpenGlRenderer("swangle");
Config.setConcurrency(Math.min(3, require("os").cpus().length));
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(92);
Config.setBrowserExecutable(process.env.REMOTION_CHROME ?? "/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell");
