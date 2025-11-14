import { useState } from "react"
import Typography from "@/components/ui/typography"
import { ChevronLeft, ChevronRight } from "lucide-react"
import { heatmapLevels } from "@/utils/getCCTVIcon"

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
        {isOpen && <Typography type="small">범례</Typography>}
      </button>

      {/* 히트맵 정보 (토글 가능) */}
      {isOpen && (
        <div className="p-2 px-2 ">
          {/* Horizontal bar with colored segments */}
          <div className="flex h-5 w-full overflow-hidden rounded-md shadow-sm">
            {heatmapLevels.map(({ color, level }) => (
              <div key={level} className="flex-1 w-10" style={{ backgroundColor: color }} />
            ))}
          </div>

          {/* Labels below each segment */}
          <div className="flex w-full">
            {heatmapLevels.map((level) => (
              <div key={level.level} className="flex-1 text-center">
                <Typography type="small" className="text-xs">
                  {level.label}
                </Typography>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
