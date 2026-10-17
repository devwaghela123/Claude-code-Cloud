/* Procedural surface textures (canvas): plaster render, oak planks, timber cladding, grass, gravel, stone.
   Deterministic (seeded), generated once, so every render matches. */
import * as THREE from "three";

let seed = 7;
const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
const cache = new Map<string, THREE.CanvasTexture>();

function make(key: string, w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, repeat: [number, number] = [1, 1]) {
  if (cache.has(key)) return cache.get(key)!;
  seed = 7 + key.length * 131;
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const x = c.getContext("2d")!;
  draw(x);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeat[0], repeat[1]);
  t.anisotropy = 8;
  cache.set(key, t);
  return t;
}

function speckle(x: CanvasRenderingContext2D, w: number, h: number, n: number, col: string, a: number, r = 1.2) {
  x.fillStyle = col;
  for (let i = 0; i < n; i++) {
    x.globalAlpha = a * rnd();
    x.beginPath(); x.arc(rnd() * w, rnd() * h, r * (0.4 + rnd()), 0, 6.283); x.fill();
  }
  x.globalAlpha = 1;
}

/* warm mineral render: off-white with a fine trowelled grain */
export const plaster = (base = "#E6DFD3") => make("plaster" + base, 512, 512, (x) => {
  x.fillStyle = base; x.fillRect(0, 0, 512, 512);
  speckle(x, 512, 512, 9000, "#ffffff", 0.18, 1.0);
  speckle(x, 512, 512, 9000, "#7d7468", 0.10, 1.0);
  for (let i = 0; i < 40; i++) { x.globalAlpha = 0.04; x.fillStyle = rnd() > 0.5 ? "#fff" : "#8a8172"; x.beginPath();
    x.ellipse(rnd() * 512, rnd() * 512, 40 + rnd() * 90, 20 + rnd() * 40, rnd() * 3, 0, 6.283); x.fill(); }
  x.globalAlpha = 1;
}, [1.5, 1.5]);

/* oak planks, lengthwise along U */
export const oak = (tone = "#B98E63") => make("oak" + tone, 1024, 512, (x) => {
  x.fillStyle = tone; x.fillRect(0, 0, 1024, 512);
  const rows = 8;
  for (let r = 0; r < rows; r++) {
    const y0 = (r * 512) / rows, hh = 512 / rows;
    let xx = -rnd() * 300;
    while (xx < 1024) {
      const len = 260 + rnd() * 340;
      const shade = 0.88 + rnd() * 0.22;
      x.fillStyle = `rgba(${Math.round(185 * shade)},${Math.round(142 * shade)},${Math.round(99 * shade)},1)`;
      x.fillRect(xx, y0, len, hh);
      for (let g = 0; g < 14; g++) {
        x.strokeStyle = `rgba(90,60,35,${0.05 + rnd() * 0.08})`; x.lineWidth = 0.6 + rnd() * 1.2;
        x.beginPath(); const gy = y0 + rnd() * hh; x.moveTo(xx, gy);
        x.bezierCurveTo(xx + len * 0.3, gy + (rnd() - 0.5) * 6, xx + len * 0.7, gy + (rnd() - 0.5) * 6, xx + len, gy + (rnd() - 0.5) * 4); x.stroke();
      }
      x.fillStyle = "rgba(60,40,25,0.55)"; x.fillRect(xx, y0, 2, hh);
      xx += len;
    }
    x.fillStyle = "rgba(60,40,25,0.45)"; x.fillRect(0, y0, 1024, 1.5);
  }
}, [2, 2]);

/* vertical timber cladding: slats with dark shadow gaps */
export const cladding = (tone = "#8E6443") => make("clad" + tone, 512, 512, (x) => {
  x.fillStyle = "#2a1d14"; x.fillRect(0, 0, 512, 512);
  const n = 16, w = 512 / n;
  for (let i = 0; i < n; i++) {
    const s = 0.85 + rnd() * 0.25;
    x.fillStyle = `rgba(${Math.round(142 * s)},${Math.round(100 * s)},${Math.round(67 * s)},1)`;
    x.fillRect(i * w + 3, 0, w - 6, 512);
    for (let g = 0; g < 6; g++) { x.fillStyle = `rgba(70,45,28,${0.06 + rnd() * 0.06})`; x.fillRect(i * w + 3 + rnd() * (w - 8), 0, 1 + rnd() * 2, 512); }
  }
}, [3, 1]);

export const grass = () => make("grass", 512, 512, (x) => {
  x.fillStyle = "#4F6447"; x.fillRect(0, 0, 512, 512);
  speckle(x, 512, 512, 22000, "#6E8762", 0.35, 1.3);
  speckle(x, 512, 512, 16000, "#33452F", 0.35, 1.3);
  speckle(x, 512, 512, 3000, "#8EA67C", 0.25, 0.9);
}, [10, 10]);

export const gravel = () => make("gravel", 512, 512, (x) => {
  x.fillStyle = "#8C877E"; x.fillRect(0, 0, 512, 512);
  speckle(x, 512, 512, 14000, "#BDB6AA", 0.5, 2.2);
  speckle(x, 512, 512, 12000, "#5E5952", 0.5, 2.0);
}, [4, 4]);

export const stone = (tone = "#B9B2A6") => make("stone" + tone, 512, 512, (x) => {
  x.fillStyle = tone; x.fillRect(0, 0, 512, 512);
  speckle(x, 512, 512, 6000, "#ffffff", 0.12, 1.4);
  speckle(x, 512, 512, 6000, "#57524b", 0.12, 1.4);
  x.strokeStyle = "rgba(70,65,58,0.5)"; x.lineWidth = 2;
  for (let i = 0; i <= 2; i++) { x.beginPath(); x.moveTo(0, i * 256); x.lineTo(512, i * 256); x.stroke(); x.beginPath(); x.moveTo(i * 256, 0); x.lineTo(i * 256, 512); x.stroke(); }
}, [2, 2]);

/* abstract art print for the bedroom wall: warm/cool colour field */
export const artPrint = () => make("art", 512, 640, (x) => {
  x.fillStyle = "#EFE8DC"; x.fillRect(0, 0, 512, 640);
  const g = x.createLinearGradient(0, 80, 0, 560); g.addColorStop(0, "#C9765A"); g.addColorStop(1, "#E8B892");
  x.fillStyle = g; x.beginPath(); x.arc(256, 260, 150, 0, 6.283); x.fill();
  x.fillStyle = "#2F4A63"; x.fillRect(60, 440, 392, 120);
}, [1, 1]);
