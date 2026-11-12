export type ThemeId =
  | "rest"
  | "notice"
  | "question"
  | "tend"
  | "wander"
  | "kin"
  | "wild"
  | "bloom"

export type Stage = "seed" | "sprout" | "grown" | "full"

export type GardenItem = {
  id: string
  savedAt: string
  title: string
  url: string
  themeId: ThemeId
}

export type Theme = {
  id: ThemeId
  name: string
  species: string
  latin: string
  x: number
  y: number
}

export type GardenPlant = Theme & {
  weight: number
  stage: Stage
  items: GardenItem[]
}
