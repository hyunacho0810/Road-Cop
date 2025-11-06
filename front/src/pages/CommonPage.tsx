import CarInfo from "@/components/common/CarInfo"
import { SideContent } from "@/components/common/SideContent"
import SidebarToggleButton from "@/components/common/SidebarToggleButton"
import ViolationEvent from "@/components/common/ViolationEvent"
import { useState } from "react"
import ViolationEventList from "@/components/common/ViolationEventList"
import ViolationEventChart from "@/components/common/ViolationEventChart"
import SearchBar from "@/components/common/SearchBar"
import ImageSection from "@/components/common/ImageSection"
import { ViolationMockData } from "@/mocks/data/Violation"
import CCTVSectionTest from "@/components/common/CCTVSectionTest"

export default function CommonPage() {
  const [open, setOpen] = useState(true)
  const violationEventListData = ViolationMockData.station

  return (
    <div>
      <SearchBar />
      <CCTVSectionTest />
      <div className="section min-w-[50vw]">
        <div className="flex flex-row gap-4">
        <ImageSection />
        <ImageSection />
        <ImageSection />
        </div>
      </div>
      <ViolationEvent />
      <CarInfo />
      <SideContent open={open} onOpenChange={setOpen} title="온보딩" overlay={false}>
        <ViolationEventList violationEventList={ViolationMockData.station} />
        <ViolationEventChart                 totalCount={violationEventListData.todayTotal}
                todayByType={violationEventListData.todayByType} />
      </SideContent>
      <SidebarToggleButton open={open} onToggle={() => setOpen(() => !open)} />
    </div>
  )
}
