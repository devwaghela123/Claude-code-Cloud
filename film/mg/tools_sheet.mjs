// Contact sheet: render stills at given seconds with one bundle.  node tools_sheet.mjs out/sheet 3 7 12 ...
import {bundle} from "@remotion/bundler";
import {renderStill, selectComposition, openBrowser} from "@remotion/renderer";
import path from "node:path";
const [dir, ...secs] = process.argv.slice(2);
const exe = "/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell";
const serveUrl = await bundle({entryPoint: path.resolve("src/index.ts")});
const browser = await openBrowser("chrome", {browserExecutable: exe, chromiumOptions: {gl: "swangle"}});
const composition = await selectComposition({serveUrl, id: "Keynote", puppeteerInstance: browser});
for (const s of secs) {
  const frame = Math.round(parseFloat(s) * composition.fps);
  await renderStill({composition, serveUrl, frame, output: `${dir}/t${String(s).padStart(6, "0")}.png`, puppeteerInstance: browser, chromiumOptions: {gl: "swangle"}});
  console.log("still", s);
}
await browser.close({silent: true});
