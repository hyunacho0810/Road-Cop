import { useState } from "react"
import { SideContent } from "@/components/common/SideContent"
import CCTVMap from "@/components/features/dashboard/CCTVMap"
import ViolationEventChart from "@/components/common/ViolationEventChart"
import SidebarToggleButton from "@/components/common/SidebarToggleButton"
import { ViolationMockData } from "@/mocks/data/Violation"
import CCTVList from "@/components/features/dashboard/CCTVList"
import { CCTVMockData } from "@/mocks/data/CCTV"
import CCTVSection from "@/components/common/CCTVSection"
import { Separator } from "@/components/ui/separator"
import { Button } from "@/components/ui/button"
import { useNavigate } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { getDashboardData } from "@/api/dashboard"

export default function DashboardMain() {
  const [isSideContentOpen, setIsSideContentOpen] = useState(true)
  const [selectedCctvId, setSelectedCctvId] = useState<number | null>(null)
  const navigate = useNavigate()
  const violationEventListData = ViolationMockData.station
  const cctvListData = CCTVMockData

  const { data: dashboardData } = useQuery({
    queryKey: ["dashboard"],
    queryFn: getDashboardData
  })

  // CCTV 아이콘 클릭 핸들러
  const handleCctvIconClick = (cctvId: number) => {
    setSelectedCctvId(cctvId)
    setIsSideContentOpen(true)
  }

  // SidebarToggleButton 클릭 핸들러 (무조건 전체 위반 내역으로)
  const handleSidebarToggle = () => {
    setSelectedCctvId(null) // 전체 모드로 리셋
    setIsSideContentOpen((prev) => !prev)
  }

  // 자세히 보기 버튼 클릭 핸들러
  const handleDetailClick = (cctvId: number) => {
    navigate(`/dashboard/violations/${cctvId}`)
  }

  // 선택된 CCTV 정보
  const selectedCctv = selectedCctvId ? cctvListData.find((cctv) => cctv.id === selectedCctvId) : null

  return (
    <div className="page-body has-header">
      <div className="relative w-full h-full">
        {/* 지도 */}
        <CCTVMap cctvList={cctvListData} selectedCctvId={selectedCctvId} onCctvClick={handleCctvIconClick} />

        {/* 대시보드 */}
        <SideContent
          open={isSideContentOpen}
          onOpenChange={setIsSideContentOpen}
          title={selectedCctv ? `${selectedCctv.cctvName}` : "실시간 전체 위반 현황"}
          overlay={false}
          noPortal={true}
        >
          {selectedCctvId ? (
            // ========================== CCTV 상세 정보 모드
            <>
              <CCTVSection cctvId={selectedCctv?.externalKey} cctvKind={selectedCctv?.externalKind} />
              <Separator className="my-2" />
              <ViolationEventChart
                totalCount={selectedCctv?.totalcount ?? 0}
                todayByType={selectedCctv?.byType ?? []}
              />
              <div className="flex justify-center p-4">
                <Button variant="outline" size="sm" className="w-80" onClick={() => handleDetailClick(selectedCctvId)}>
                  자세히 보기
                </Button>
              </div>
            </>
          ) : (
            // ========================== 전체 위반 현황 모드
            <>
              <ViolationEventChart
                totalCount={violationEventListData.todayTotal}
                todayByType={violationEventListData.todayByType}
              />
              <CCTVList cctvList={cctvListData} onCctvClick={handleCctvIconClick} />
            </>
          )}
        </SideContent>
        {!isSideContentOpen && <SidebarToggleButton open={isSideContentOpen} onToggle={handleSidebarToggle} />}
      </div>
    </div>
  )
}
