import "./style.css"
import {
  formatSaved,
  formatWeek,
  gardenForWeek,
  listWeeks,
  scaleForStage,
} from "./aggregate.ts"
import { drawSpecies } from "./plants.ts"
import { sampleItems } from "./sample.ts"
import type { GardenPlant } from "./types.ts"

const SVG = "http://www.w3.org/2000/svg"
const weeks = listWeeks(sampleItems)
let weekIndex = weeks.length - 1
let selectedId: string | null = null

const app = document.querySelector("#app")
if (!app) throw new Error("Missing #app")

app.innerHTML = `
  <div class="desktop">
    <div class="window">
      <div class="titlebar">
        <span class="t">UnderOverWhelm — Alt garden</span>
        <span class="ctl" aria-hidden="true"><span>_</span><span>□</span><span>✕</span></span>
      </div>
      <div class="menubar" aria-hidden="true"><span><u>F</u>ile</span><span><u>V</u>iew</span><span><u>H</u>elp</span></div>
      <main class="frame">
        <p class="eyebrow">Prototype</p>
        <h1>The garden</h1>
        <p class="lede">Sample pages, tagged by hand into themes. Each theme is one plant. Move the week and the lawn changes. Nothing here is read from your vault.</p>
        <div class="week-row">
          <label for="week">Week</label>
          <input id="week" type="range" min="0" max="${weeks.length - 1}" value="${weekIndex}" />
          <span id="week-label" class="week-label"></span>
        </div>
        <div class="layout">
          <div class="lawn-wrap" id="lawn"></div>
          <section class="detail" id="detail" aria-live="polite"></section>
        </div>
      </main>
      <footer class="statusbar">
        <p id="status">Sample pages only.</p>
        <p id="stat-count"></p>
      </footer>
    </div>
  </div>
`

const weekInput = document.querySelector("#week") as HTMLInputElement
const weekLabel = document.querySelector("#week-label") as HTMLElement
const lawnHost = document.querySelector("#lawn") as HTMLElement
const detail = document.querySelector("#detail") as HTMLElement
const status = document.querySelector("#status") as HTMLElement
const statCount = document.querySelector("#stat-count") as HTMLElement

function svgEl(name: string, attrs: Record<string, string>): SVGElement {
  const node = document.createElementNS(SVG, name)
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value)
  return node
}

function drawLawn(plants: GardenPlant[]): SVGSVGElement {
  const svg = svgEl("svg", {
    class: "lawn",
    viewBox: "0 0 1000 540",
    role: "img",
    "aria-label": "Garden lawn",
  }) as SVGSVGElement

  svg.append(
    svgEl("rect", { width: "1000", height: "540", fill: "#3caa45" }),
    svgEl("path", {
      d: "M92 150 L120 110 L190 96 L250 120 L246 168 L190 190 L120 180 Z",
      fill: "#3558d8",
      stroke: "#16206a",
      "stroke-width": "3",
    }),
    svgEl("rect", {
      x: "700",
      y: "48",
      width: "200",
      height: "110",
      fill: "#aab6d6",
      stroke: "#30386a",
      "stroke-width": "3",
    }),
  )

  for (const plant of plants) {
    const group = svgEl("g", {
      class: plant.stage === "seed" ? "plant seed" : "plant",
      tabindex: "0",
      role: "button",
      "data-theme": plant.id,
      "aria-pressed": plant.id === selectedId ? "true" : "false",
      "aria-label": labelFor(plant),
    })
    if (plant.id === selectedId) group.classList.add("selected")
    const scale = scaleForStage(plant.stage)
    const graphic = svgEl("g", {
      transform: `translate(${plant.x} ${plant.y}) scale(${scale})`,
    })
    graphic.append(drawSpecies(plant.id))
    const label = svgEl("text", {
      x: String(plant.x),
      y: String(plant.y + 44),
      "text-anchor": "middle",
      "font-family": "Tahoma, sans-serif",
      "font-size": "16",
      "font-weight": "700",
      fill: "#102010",
      stroke: "#e7ffe4",
      "stroke-width": "5",
      "paint-order": "stroke",
    })
    label.textContent = plant.species
    group.append(
      svgEl("circle", {
        class: "hit",
        cx: String(plant.x),
        cy: String(plant.y),
        r: "54",
      }),
      graphic,
      label,
    )
    group.addEventListener("click", () => select(plant.id))
    group.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault()
        select(plant.id)
      }
    })
    svg.append(group)
  }

  return svg
}

function labelFor(plant: GardenPlant): string {
  if (plant.weight === 0) return `${plant.species}, seed, no pages this week`
  const pages = plant.weight === 1 ? "1 page" : `${plant.weight} pages`
  return `${plant.species}, ${plant.name}, ${pages}`
}

function renderDetail(plant: GardenPlant | undefined): void {
  detail.replaceChildren()
  if (!plant) {
    const p = document.createElement("p")
    p.textContent = "Click a plant. The pages that grew it are listed here."
    detail.append(p)
    return
  }

  const heading = document.createElement("h2")
  heading.textContent = plant.species
  const latin = document.createElement("p")
  latin.className = "latin"
  latin.textContent = `${plant.name} · ${plant.latin}`
  const count = document.createElement("p")
  count.className = "count"
  count.textContent =
    plant.weight === 0
      ? "No pages this week. It is only a seed."
      : plant.weight === 1
        ? "1 page grew this plant."
        : `${plant.weight} pages grew this plant.`
  detail.append(heading, latin, count)

  if (plant.items.length === 0) return
  const list = document.createElement("ul")
  for (const item of plant.items) {
    const li = document.createElement("li")
    const when = document.createElement("span")
    when.className = "when"
    when.textContent = formatSaved(item.savedAt)
    const link = document.createElement("a")
    link.href = item.url
    link.target = "_blank"
    link.rel = "noopener"
    link.textContent = item.title
    li.append(when, link)
    list.append(li)
  }
  detail.append(list)
}

function select(themeId: string): void {
  selectedId = themeId
  draw()
}

function draw(): void {
  const start = weeks[weekIndex] ?? weeks[0]
  const plants = gardenForWeek(start, sampleItems)
  const grown = plants.reduce((sum, plant) => sum + plant.weight, 0)
  weekLabel.textContent = `Week of ${formatWeek(start)}`
  status.textContent = "Sample pages. Tagged by hand. Not your vault."
  statCount.textContent = grown === 1 ? "1 page this week" : `${grown} pages this week`
  lawnHost.replaceChildren(drawLawn(plants))
  renderDetail(plants.find((plant) => plant.id === selectedId))
}

weekInput.addEventListener("input", () => {
  weekIndex = Number(weekInput.value)
  const plants = gardenForWeek(weeks[weekIndex] ?? weeks[0], sampleItems)
  const current = plants.find((plant) => plant.id === selectedId)
  if (current && current.weight === 0) selectedId = null
  draw()
})

draw()
