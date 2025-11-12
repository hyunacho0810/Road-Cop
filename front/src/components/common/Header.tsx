import { LogOut, Search, VideoIcon } from "lucide-react"
import Typography from "@/components/ui/typography"
import { useNavigate } from "react-router-dom"
import { useState, useEffect } from "react"
import { formatCurrentDateTime } from "@/utils/format"
import { logout } from "@/api/auth"
import { useAuthStore } from "@/stores/authStore"

export default function Header() {
  const navigate = useNavigate()
  const [currentTime, setCurrentTime] = useState(new Date())
  const stationName = useAuthStore.getState().station?.stationName

  // CCTV 클릭 핸들러
  const goToDashboard = () => {
    navigate("/dashboard")
  }

  // 검색 클릭 핸들러
  const goToSearch = () => {
    navigate("/search")
  }

  // 로그아웃 클릭 핸들러
  const handleLogoutClick = () => {
    logout()
  }

  // 1초마다 시간 업데이트
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date())
    }, 1000)

    return () => clearInterval(timer)
  }, [])

  return (
    <div className="page-header flex items-center justify-between">
      {/* 왼쪽: 로고와 브랜드 */}
      <button className="flex items-center gap-3 cursor-pointer" onClick={goToDashboard}>
        <img src="/images/road-cop.png" alt="Road-Cop" className="w-10" />
        <Typography type="h1" className="text-police-yellow">
          ROAD-COP
        </Typography>
      </button>

      {/* 가운데: 위치 */}
      <Typography type="h1" className="text-police-yellow">
        {stationName}
      </Typography>

      {/* 오른쪽: 날짜/시간과 액션 */}
      <div className="flex items-center gap-4">
        <Typography type="small" className="text-default-white">
          {formatCurrentDateTime(currentTime)}
        </Typography>
        <div className="flex items-center gap-4">
          <div>
            <VideoIcon className="h-5 w-5 icon-btn-white" onClick={goToDashboard} />
            <span className="sr-only">Dashboard</span>
          </div>
          <div>
            <Search className="h-5 w-5 icon-btn-white" onClick={goToSearch} />
            <span className="sr-only">검색</span>
          </div>
          <div>
            <LogOut className="h-5 w-5 icon-btn-white" onClick={handleLogoutClick} />
            <span className="sr-only">로그아웃</span>
          </div>
        </div>
      </div>
    </div>
  )
}
