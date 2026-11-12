import { themes } from "./themes.ts"
import type { GardenItem, GardenPlant, Stage } from "./types.ts"

export function weekStart(iso: string): string {
  const date = new Date(`${iso}T12:00:00Z`)
  const mondayOffset = (date.getUTCDay() + 6) % 7
  date.setUTCDate(date.getUTCDate() - mondayOffset)
  return date.toISOString().slice(0, 10)
}

export function listWeeks(items: GardenItem[]): string[] {
  return [...new Set(items.map((item) => weekStart(item.savedAt)))].sort()
}

export function stageFor(weight: number): Stage {
  if (weight <= 0) return "seed"
  if (weight === 1) return "sprout"
  if (weight <= 3) return "grown"
  return "full"
}

export function gardenForWeek(start: string, items: GardenItem[]): GardenPlant[] {
  return themes.map((theme) => {
    const tagged = items.filter(
      (item) => item.themeId === theme.id && weekStart(item.savedAt) === start,
    )
    const weight = tagged.length
    return { ...theme, weight, stage: stageFor(weight), items: tagged }
  })
}

export function formatWeek(start: string): string {
  const date = new Date(`${start}T12:00:00Z`)
  return date.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    timeZone: "UTC",
  })
}

export function formatSaved(iso: string): string {
  const date = new Date(`${iso}T12:00:00Z`)
  return date.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    timeZone: "UTC",
  })
}

const scaleFor: Record<Stage, number> = {
  seed: 0.55,
  sprout: 0.95,
  grown: 1.3,
  full: 1.65,
}

export function scaleForStage(stage: Stage): number {
  return scaleFor[stage]
}
