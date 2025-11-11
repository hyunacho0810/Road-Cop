import ImageSection from "@/components/common/ImageSection"
import InfoSection from "@/components/common/InfoSection"
import VideoSection from "@/components/common/VideoSection"
import Typography from "@/components/ui/typography"
import { NoticeDetailResponseDTO } from "@/types/dto"

interface NoticeDetailProps {
  noticeData: NoticeDetailResponseDTO
}

export default function NoticeDetail({ noticeData }: Readonly<NoticeDetailProps>) {
  return (
    <div className="w-[90vw] bg-default-white border border-gray-300 rounded-lg p-4">
      <div className="flex flex-col gap-4 ">
        {/* 타이틀 섹션 */}
        <div className="py-2">
          <Typography type="h2" className="text-default-black font-bold text-center">
            위반 코드{" "}
            <span className="border-b border-default-black"> &nbsp; {noticeData.noticeNumber} &nbsp;</span> 상세
            정보
          </Typography>
        </div>

        <div className="flex flex-row gap-4 flex-1 ">
          {/* 영상 섹션 */}
          <div className="flex-2">
            <VideoSection title="위반 영상" videoSrc={noticeData.mediaFiles.VIDEO} />
          </div>
          {/* 이미지 섹션 */}
          <div className="flex flex-col gap-2 flex-1">
            <ImageSection title="차량" imageSrc={noticeData.mediaFiles.CAR_IMG} />
            <ImageSection title="번호판" imageSrc={noticeData.mediaFiles.PLATE_IMG} />
            <ImageSection title="위반 현장" imageSrc={noticeData.mediaFiles.SCENE_IMG} />
          </div>
        </div>
        
        <div className="flex flex-row gap-4 flex-1 min-w-0">
          {/* 위반 내용 섹션 */}
          <div className="flex-1 min-w-0">
            <InfoSection type="notice" noticeData={noticeData} />
          </div>

          {/* 차량 정보 섹션 */}
          <div className="flex-1 min-w-0">
            <InfoSection type="car" noticeData={noticeData} />
          </div>
        </div>
      </div>
    </div>
  )
}
