import { SideContent } from "@/components/common/SideContent"
import SidebarToggleButton from "@/components/common/SidebarToggleButton"
import { useState } from "react"
import ViolationEventList from "@/components/common/ViolationEventList"
import ViolationEventChart from "@/components/common/ViolationEventChart"
import SearchBar from "@/components/common/SearchBar"
import ImageSection from "@/components/common/ImageSection"
import { ViolationMockData } from "@/mocks/data/Violation"
import CCTVSectionTest from "@/components/common/CCTVSectionTest"
import InfoSection from "@/components/common/InfoSection"

export default function CommonPage() {
  const [open, setOpen] = useState(true)
  const violationEventListData = ViolationMockData.station
  const violationData = {
    noticeNumber: "NT-2025-000000",
    code: "NO_TURN_SIGNAL",
    carNumber: "12가3456",
    violationName: "방향지시등 불이행",
    detectedAt: "2025-11-06T05:15:13.040Z",
    law: "도로교통법 제38조",
    fineAmount: 30000,
    dueDate: "2025-11-06T05:15:13.040Z",
    mediaFiles: { sceneImage: "/sample/scene_img.png", plateImage: "/sample/plate_img.png", carImage: "/sample/violation_ex.png" }
  }

  return (
    <div>
      <SearchBar />
      <CCTVSectionTest />
      <div className="section min-w-[50vw]">
        <div className="flex flex-row gap-4">
        <ImageSection title="위반 현장" imageSrc="/sample/violation_ex.png" />
        <ImageSection title="번호판" imageSrc="/sample/violation_ex.png" />
        <ImageSection title="차량" imageSrc="/sample/violation_ex.png" />
        </div>
      </div>
      <InfoSection type="violation" violationData={violationData} />
      <SideContent open={open} onOpenChange={setOpen} title="온보딩" overlay={false}>
        <ViolationEventList violationEventList={ViolationMockData.station} />
        <ViolationEventChart                 totalCount={violationEventListData.todayTotal}
                todayByType={violationEventListData.todayByType} />
      </SideContent>
      <SidebarToggleButton open={open} onToggle={() => setOpen(() => !open)} />
    </div>
  )
}
