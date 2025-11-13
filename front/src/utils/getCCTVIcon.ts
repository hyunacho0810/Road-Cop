export const getCCTVIcon = (violationCount: number) => {
  if (violationCount <= 10) return { color: "var(--color-heatmap-level-1)", label: "원활" }
  if (violationCount <= 25) return { color: "var(--color-heatmap-level-2)", label: "다소 원활" }
  if (violationCount <= 40) return { color: "var(--color-heatmap-level-3)", label: "보통" }
  if (violationCount <= 60) return { color: "var(--color-heatmap-level-4)", label: "주의" }
  if (violationCount <= 80) return { color: "var(--color-heatmap-level-5)", label: "혼잡" }
  return { color: "var(--color-heatmap-level-6)", label: "위험" }
}
