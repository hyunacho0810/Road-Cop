import { Cctv, LogOut, Search } from "lucide-react"
import Typography from "@/components/ui/typography"

export default function Header() {
  return (
    <div className="page-header flex items-center justify-between">
      {/* 왼쪽: 로고와 브랜드 */}
      <div className="flex items-center gap-3">
          <img src="/images/road-cop.png" alt="Road-Cop" className="w-10" />
          <Typography type="h1" className="text-police-yellow">ROAD-COP</Typography>
      </div> 

      {/* 가운데: 위치 */}
      <Typography type="h1" className="text-police-yellow">서울강남경찰서</Typography>

      {/* 오른쪽: 날짜/시간과 액션 */}
      <div className="flex items-center gap-4">
        <Typography type="small" className="text-default-white">2025-10-19 (일) 14:20</Typography>
        <div className="flex items-center gap-4">
          <div>
            <Cctv className="h-5 w-5 icon-btn-white"/>
            <span className="sr-only">CCTV</span>
          </div>
          <div>
            <Search className="h-5 w-5 icon-btn-white"/>
            <span className="sr-only">검색</span>
          </div>
          <div>
            <LogOut className="h-5 w-5 icon-btn-white"/>
            <span className="sr-only">로그아웃</span>
          </div>
        </div>
      </div>
    </div>
  )
}
