import { useState } from "react"
import Typography from "@/components/ui/typography"
import { Button } from "@/components/ui/button"
import { ChevronDown, ChevronLeft, ChevronRight, ChevronUp } from "lucide-react"

interface HeatmapLevel {
  level: number
  status: string
  color: string
}

const heatmapLevels: HeatmapLevel[] = [
  {
    level: 1,
    status: "원활",
    color: "var(--heatmap-level-1)",
  },
  {
    level: 2,
    status: "서행",
    color: "var(--heatmap-level-2)",
  },
  {
    level: 3,
    status: "지체",
    color: "var(--heatmap-level-3)",
  },
  {
    level: 4,
    status: "주의",
    color: "var(--heatmap-level-4)",
  },
  {
    level: 5,
    status: "혼잡",
    color: "var(--heatmap-level-5)",
  },
  {
    level: 6,
    status: "정체",
    color: "var(--heatmap-level-6)",
  },
]

export default function CCTVheatmapInfo() {
  const [isOpen, setIsOpen] = useState(true)

  return (
    <div className="bg-default-white rounded-lg">
      {/* 토글 버튼 */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex px-4 py-2 h-auto hover:bg-muted rounded-lg items-center gap-2 w-full "
      >
        {isOpen ? <ChevronLeft className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
        {isOpen && (
          <Typography type="small">
            범례
          </Typography>
        )} 
      </button>

      {/* 히트맵 정보 (토글 가능) */}
      {isOpen && (
        <div className="p-2 px-2 ">
          {/* Horizontal bar with colored segments */}
          <div className="flex h-5 w-full overflow-hidden rounded-md shadow-sm">
            {heatmapLevels.map((level) => (
              <div key={level.level} className="flex-1 w-10" style={{ backgroundColor: level.color }} />
            ))}
          </div>

          {/* Labels below each segment */}
          <div className="flex w-full">
            {heatmapLevels.map((level) => (
              <div key={level.level} className="flex-1 text-center">
                <Typography type="small" className="text-xs">
                  {level.status}
                </Typography>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}