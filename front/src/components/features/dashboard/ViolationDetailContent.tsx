import ImageSection from "@/components/common/ImageSection"
import InfoSection from "@/components/common/InfoSection"
import Loading from "@/components/common/Loading"
import Typography from "@/components/ui/typography"
import { useViolationDetail } from "@/hooks/queries/useViolations"

/**
 * 위반 상세 정보 컴포넌트 (Accordion 내부에서 사용)
 */
export default function ViolationDetailContent({ violationId }: { readonly violationId: number }) {
    const { data: violationDetailData, isLoading, error } = useViolationDetail({ violationId })
  
    if (isLoading) return <Loading />
    if (error) throw error
    if (!violationDetailData) return null
  
    return (
      <div className="p-4">
        <div className="flex flex-col gap-6">
          {/* 타이틀 섹션 */}
          <div className="py-2">
            <Typography type="h2" className="text-default-black font-bold text-center">
              위반 코드{" "}
              <span className="border-b border-default-black"> &nbsp; {violationDetailData.noticeNumber} &nbsp;</span>{" "}
              상세 정보
            </Typography>
          </div>
  
          {/* 이미지 섹션 */}
          <div className="flex flex-row gap-2">
            <div className="flex-8">
              <ImageSection title="위반 현장" imageSrc={violationDetailData.mediaFiles?.SCENE_IMG || ""} />
            </div>
            <div className="flex flex-col gap-4 flex-4">
                <div className="flex-1 h-2/3">
                    <ImageSection className="w-80" title="차량" imageSrc={violationDetailData.mediaFiles?.CAR_IMG || ""} />
                </div>
                <div className="flex-1 h-1/3">
                    <ImageSection className="w-80" title="번호판" imageSrc={violationDetailData.mediaFiles?.PLATE_IMG || ""} />
                </div>
            </div>
          </div>
          {/* 정보 섹션 */}
          <div>
            <InfoSection type="violation" violationData={violationDetailData} />
          </div>
        </div>
      </div>
    )
  }
  