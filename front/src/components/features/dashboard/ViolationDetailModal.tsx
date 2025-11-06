import { DialogContent } from "@/components/ui/dialog"
import ImageSection from "@/components/common/ImageSection"
import InfoSection from "@/components/common/InfoSection"
import { ViolationDetailMockData } from "@/mocks/data/Violation"
import Typography from "../../ui/typography"

interface ViolationDetailModalProps {
  cctvId: number
  violationId: number
}

export default function ViolationDetailModal({ cctvId, violationId }: ViolationDetailModalProps) {
  // TODO: cctvId와 violationId를 사용하여 실제 데이터를 가져오도록 구현
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const _ = { cctvId, violationId }
  const violationData = ViolationDetailMockData

  return (
    <DialogContent className="w-auto sm:max-w-none max-w-[calc(100%-2rem)] max-h-[90vh] overflow-y-auto">
      <div className="flex flex-col gap-6 min-w-fit">
        {/* 타이틀 섹션 */}
        <div className="py-2">
          <Typography type="h2" className="text-default-black font-bold text-center">
            위반 코드 <span className="border-b border-default-black"> &nbsp; {violationData.noticeNumber} &nbsp;</span> 상세
            정보
          </Typography>
        </div>

        {/* 이미지 섹션 */}
        <div className="flex flex-row gap-2">
          <div className="flex-1">
            <ImageSection title="위반 현장" imageSrc={violationData.mediaFiles.sceneImage} />
          </div>
          <div className="flex flex-col gap-4 flex-1">
            <ImageSection title="번호판" imageSrc={violationData.mediaFiles.plateImage} />
            <ImageSection title="차량" imageSrc={violationData.mediaFiles.carImage} />
          </div>
        </div>
        {/* 정보 섹션 */}
        <div>
          <InfoSection type="violation" violationData={violationData} />
        </div>
      </div>
    </DialogContent>
  )
}
