// 초기 10, 25, 40, 60, 80, 100
// 수정 5, 15, 25, 35, 45, 55

interface HeatmapLevel {
  color: string
  label: string
  level: number
}

export const heatmapLevels: HeatmapLevel[] = [
  { color: "var(--color-heatmap-level-1)", label: "원활",level: 1 },
  { color: "var(--color-heatmap-level-2)", label: "양호",level: 2 },
  { color: "var(--color-heatmap-level-3)", label: "보통",level: 3 },
  { color: "var(--color-heatmap-level-4)", label: "주의",level: 4 },
  { color: "var(--color-heatmap-level-5)", label: "혼잡",level: 5 },
  { color: "var(--color-heatmap-level-6)", label: "위험",level: 6 },
  { color: "#d1d5db", label: "비활성",level: 7 }
]

export const getCCTVIcon = (violationCount: number) => {
  if (violationCount <= 5) return heatmapLevels[0]
  if (violationCount <= 15) return heatmapLevels[1]
  if (violationCount <= 25) return heatmapLevels[2]
  if (violationCount <= 35) return heatmapLevels[3]
  if (violationCount <= 45) return heatmapLevels[4]
  return heatmapLevels[5]
}
