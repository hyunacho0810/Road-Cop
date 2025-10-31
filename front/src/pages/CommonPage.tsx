import CarInfo from "@/components/common/CarInfo"
import CCTVSection from "@/components/common/CCTVSection"
import { SideContent } from "@/components/common/SideContent"
import SidebarToggleButton from "@/components/common/SidebarToggleButton"
import ViolationEvent from "@/components/common/ViolationEvent"
import { useState } from "react"
import ViolationEventList from "@/components/common/ViolationEventList"
import ViolationEventChart from "@/components/common/ViolationEventChart"
import SearchBar from "@/components/common/SearchBar"
import ImageSection from "@/components/common/ImageSection"

export default function CommonPage() {
  const [open, setOpen] = useState(true)
  return (
    <div>
      <SearchBar />
      <CCTVSection />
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
        <ViolationEventList />
        <ViolationEventChart />
      </SideContent>
      <SidebarToggleButton open={open} onToggle={() => setOpen(() => !open)} />
    </div>
  )
}
