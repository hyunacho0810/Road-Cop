import { DialogContent } from "@/components/ui/dialog"
import ImageSection from "@/components/common/ImageSection"
import InfoSection from "@/components/common/InfoSection"
import Typography from "../../ui/typography"
import { ViolationDetailRequestDTO } from "@/types/dto"
import { useViolationDetail } from "@/hooks/queries/useViolations"
import Loading from "@/components/common/Loading"


export default function ViolationDetailModal({ violationId }: Readonly<ViolationDetailRequestDTO>) {

  const { data: violationDetailData, isLoading, error } = useViolationDetail({ violationId })
  
  // 로딩 중일 때 로딩 컴포넌트 렌더링
  if (isLoading) return <Loading />
  // 에러가 발생했을 때 에러 처리
  if (error) throw error
  // 데이터가 없을 때 빈 상태 렌더링


  return (
    <DialogContent className="w-[90vw] md:w-[60vw] sm:max-w-none max-w-[calc(100%-2rem)] max-h-[90vh] overflow-y-auto">
      <div className="flex flex-col gap-6 min-w-fit">
        {/* 타이틀 섹션 */}
        <div className="py-2">
          <Typography type="h2" className="text-default-black font-bold text-center">
            위반 코드 <span className="border-b border-default-black"> &nbsp; {violationDetailData?.noticeNumber} &nbsp;</span> 상세
            정보
          </Typography>
        </div>

        {/* 이미지 섹션 */}
        <div className="flex flex-row gap-2">
          <div className="flex-1">
            <ImageSection title="위반 현장" imageSrc={violationDetailData?.mediaFiles?.SCENE_IMG || ""} />
          </div>
          <div className="flex flex-col gap-4 flex-1">
            <ImageSection title="번호판" imageSrc={violationDetailData?.mediaFiles?.PLATE_IMG || ""} />
            <ImageSection title="차량" imageSrc={violationDetailData?.mediaFiles?.CAR_IMG || ""} />
          </div>
        </div>
        {/* 정보 섹션 */}
        <div>
          <InfoSection type="violation" violationData={violationDetailData} />
        </div>
      </div>
    </DialogContent>
  )
}
