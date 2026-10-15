/* SF Pro glyphs as real 3D geometry (opentype path -> THREE shapes -> extrusion). */
import * as THREE from "three";
// @ts-ignore no types shipped
import opentype from "opentype.js";

let font: any = null;
export const setFont = (buf: ArrayBuffer) => { font = opentype.parse(buf); };

const cache = new Map<string, THREE.ExtrudeGeometry>();
export function glyph3d(text: string, height: number, depth: number): THREE.ExtrudeGeometry | null {
  if (!font) return null;
  const key = `${text}|${height}|${depth}`;
  if (cache.has(key)) return cache.get(key)!;
  const size = 100;
  const path = font.getPath(text, 0, 0, size);
  const sp = new THREE.ShapePath();
  for (const c of path.commands) {
    if (c.type === "M") sp.moveTo(c.x, -c.y);
    else if (c.type === "L") sp.lineTo(c.x, -c.y);
    else if (c.type === "C") sp.bezierCurveTo(c.x1, -c.y1, c.x2, -c.y2, c.x, -c.y);
    else if (c.type === "Q") sp.quadraticCurveTo(c.x1, -c.y1, c.x, -c.y);
  }
  const shapes = sp.toShapes();
  const capH = (font.tables.os2?.sCapHeight ?? 700) / font.unitsPerEm * size;
  const k = height / capH;
  const geo = new THREE.ExtrudeGeometry(shapes, {depth: depth / k, bevelEnabled: true, bevelThickness: 2.2, bevelSize: 1.6, bevelSegments: 5, curveSegments: 18});
  geo.scale(k, k, k);
  geo.computeVertexNormals();
  cache.set(key, geo);
  return geo;
}
