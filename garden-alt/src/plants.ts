import type { ThemeId } from "./types.ts"

const SVG = "http://www.w3.org/2000/svg"

function el(
  name: string,
  attrs: Record<string, string>,
  children: SVGElement[] = [],
): SVGElement {
  const node = document.createElementNS(SVG, name)
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value)
  for (const child of children) node.append(child)
  return node
}

function lavender(): SVGElement {
  return el("g", {}, [
    el("path", { d: "M-8 28 C-6 8 -4 -8 -2 -30", stroke: "#2f7a32", "stroke-width": "4", fill: "none" }),
    el("path", { d: "M6 28 C4 6 2 -10 0 -32", stroke: "#2f7a32", "stroke-width": "4", fill: "none" }),
    el("ellipse", { cx: "-2", cy: "-34", rx: "7", ry: "16", fill: "#7a4fd0", stroke: "#24124a", "stroke-width": "2" }),
    el("ellipse", { cx: "2", cy: "-36", rx: "6", ry: "14", fill: "#a9abff", stroke: "#24124a", "stroke-width": "2" }),
    el("ellipse", { cx: "-10", cy: "-8", rx: "8", ry: "3", fill: "#3d9a40", stroke: "#143014", "stroke-width": "2" }),
  ])
}

function sage(): SVGElement {
  return el("g", {}, [
    el("ellipse", { cx: "0", cy: "6", rx: "26", ry: "16", fill: "#8aa07a", stroke: "#243024", "stroke-width": "3" }),
    el("ellipse", { cx: "-14", cy: "-8", rx: "14", ry: "9", fill: "#c5d2b4", stroke: "#243024", "stroke-width": "3" }),
    el("ellipse", { cx: "12", cy: "-6", rx: "16", ry: "10", fill: "#dfe6d2", stroke: "#243024", "stroke-width": "3" }),
    el("path", { d: "M-8 6 H10 M-4 -6 H8", stroke: "#4a5a40", "stroke-width": "2" }),
  ])
}

function rosemary(): SVGElement {
  return el("g", {}, [
    el("path", { d: "M0 30 V-28", stroke: "#245c30", "stroke-width": "4" }),
    el("path", { d: "M0 -20 L-16 -28 M0 -12 L16 -20 M0 -4 L-14 4 M0 6 L14 14 M0 16 L-12 24", stroke: "#2f7a38", "stroke-width": "3", fill: "none" }),
    el("circle", { cx: "0", cy: "-32", r: "4", fill: "#d7e2ff", stroke: "#243024", "stroke-width": "2" }),
  ])
}

function mint(): SVGElement {
  return el("g", {}, [
    el("path", { d: "M0 28 V-6", stroke: "#1f6a28", "stroke-width": "4" }),
    el("path", { d: "M0 -4 Q-22 -20 -8 -34 Q4 -18 0 -4 Z", fill: "#3dba4a", stroke: "#143018", "stroke-width": "3" }),
    el("path", { d: "M0 4 Q22 -8 10 -28 Q-2 -8 0 4 Z", fill: "#7ae06a", stroke: "#143018", "stroke-width": "3" }),
    el("path", { d: "M-2 -8 L-6 -24 M2 0 L8 -16", stroke: "#145018", "stroke-width": "2", fill: "none" }),
  ])
}

function dragonfly(): SVGElement {
  return el("g", {}, [
    el("ellipse", { cx: "-16", cy: "-10", rx: "18", ry: "8", fill: "#c9e6ff", stroke: "#1a3060", "stroke-width": "2", opacity: "0.9" }),
    el("ellipse", { cx: "16", cy: "-10", rx: "18", ry: "8", fill: "#c9e6ff", stroke: "#1a3060", "stroke-width": "2", opacity: "0.9" }),
    el("ellipse", { cx: "-14", cy: "8", rx: "14", ry: "6", fill: "#9ec8ff", stroke: "#1a3060", "stroke-width": "2" }),
    el("ellipse", { cx: "14", cy: "8", rx: "14", ry: "6", fill: "#9ec8ff", stroke: "#1a3060", "stroke-width": "2" }),
    el("rect", { x: "-3", y: "-22", width: "6", height: "44", rx: "3", fill: "#2bb7d9", stroke: "#102028", "stroke-width": "2" }),
    el("circle", { cx: "0", cy: "-28", r: "6", fill: "#2bb7d9", stroke: "#102028", "stroke-width": "2" }),
    el("circle", { cx: "-2", cy: "-29", r: "1.4", fill: "#102028" }),
    el("circle", { cx: "2", cy: "-29", r: "1.4", fill: "#102028" }),
  ])
}

function panda(): SVGElement {
  return el("g", {}, [
    el("ellipse", { cx: "-16", cy: "18", rx: "8", ry: "6", fill: "#161616" }),
    el("ellipse", { cx: "16", cy: "18", rx: "8", ry: "6", fill: "#161616" }),
    el("ellipse", { cx: "0", cy: "8", rx: "18", ry: "16", fill: "#fff", stroke: "#161616", "stroke-width": "3" }),
    el("circle", { cx: "-14", cy: "-22", r: "7", fill: "#161616" }),
    el("circle", { cx: "14", cy: "-22", r: "7", fill: "#161616" }),
    el("circle", { cx: "0", cy: "-10", r: "14", fill: "#fff", stroke: "#161616", "stroke-width": "3" }),
    el("ellipse", { cx: "-5", cy: "-10", rx: "3", ry: "4", fill: "#161616" }),
    el("ellipse", { cx: "5", cy: "-10", rx: "3", ry: "4", fill: "#161616" }),
    el("circle", { cx: "-5", cy: "-9", r: "1", fill: "#fff" }),
    el("circle", { cx: "5", cy: "-9", r: "1", fill: "#fff" }),
    el("ellipse", { cx: "0", cy: "-4", rx: "2", ry: "1.4", fill: "#161616" }),
  ])
}

function lizard(): SVGElement {
  return el("g", {}, [
    el("path", {
      d: "M0 -26 C8 -14 -6 0 -2 12 C6 24 16 28 14 40",
      fill: "none",
      stroke: "#102028",
      "stroke-width": "14",
      "stroke-linecap": "round",
    }),
    el("path", {
      d: "M0 -26 C8 -14 -6 0 -2 12 C6 24 16 28 14 40",
      fill: "none",
      stroke: "#2bb7d9",
      "stroke-width": "9",
      "stroke-linecap": "round",
    }),
    el("circle", { cx: "0", cy: "-30", r: "8", fill: "#2bb7d9", stroke: "#102028", "stroke-width": "3" }),
    el("path", { d: "M0 -38 V-46 M0 -46 L-4 -50 M0 -46 L4 -50", stroke: "#e8202a", "stroke-width": "2", fill: "none" }),
    el("circle", { cx: "-1", cy: "-16", r: "2.2", fill: "#0f7a9a" }),
    el("circle", { cx: "0", cy: "-4", r: "2.2", fill: "#0f7a9a" }),
    el("circle", { cx: "-1", cy: "8", r: "2.2", fill: "#0f7a9a" }),
    el("path", { d: "M-2 -18 L-16 -24 M2 -14 L16 -20 M-2 2 L-16 8 M2 6 L16 10", stroke: "#102028", "stroke-width": "3", fill: "none" }),
  ])
}

function rose(): SVGElement {
  return el("g", {}, [
    el("ellipse", { cx: "0", cy: "10", rx: "28", ry: "16", fill: "#2f9a3a", stroke: "#143018", "stroke-width": "3" }),
    el("circle", { cx: "-8", cy: "-8", r: "10", fill: "#e8202a", stroke: "#4a0810", "stroke-width": "2" }),
    el("circle", { cx: "10", cy: "-4", r: "8", fill: "#ff6fb5", stroke: "#4a0810", "stroke-width": "2" }),
    el("circle", { cx: "0", cy: "-16", r: "7", fill: "#ffd400", stroke: "#4a0810", "stroke-width": "2" }),
    el("path", { d: "M-6 -8 A6 6 0 1 1 2 -2", fill: "none", stroke: "#8a0e14", "stroke-width": "2" }),
  ])
}

const draw: Record<ThemeId, () => SVGElement> = {
  rest: lavender,
  notice: sage,
  question: rosemary,
  tend: mint,
  wander: dragonfly,
  kin: panda,
  wild: lizard,
  bloom: rose,
}

export function drawSpecies(themeId: ThemeId): SVGElement {
  return draw[themeId]()
}
