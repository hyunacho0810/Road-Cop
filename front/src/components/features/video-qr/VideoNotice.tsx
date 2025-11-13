import InfoSection from "@/components/common/InfoSection"
import VideoSection from "@/components/common/VideoSection"
import Typography from "@/components/ui/typography"
import { VideoQRResponseDTO } from "@/types/dto"

interface VideoNoticeProps {
  videoQrData: VideoQRResponseDTO
}

export default function VideoNotice({ videoQrData }: Readonly<VideoNoticeProps>) {
  return (
    <div className="bg-default-white border border-gray-300 rounded-lg p-4">
      <div className="flex flex-col gap-4 flex-1 min-w-0 w-full max-w-[60vw]">
        <InfoSection type="video-qr" videoQrData={videoQrData} />
        <div>
          <VideoSection title="단속 영상" videoSrc={videoQrData.videoUrl} />
        </div>
        <Typography type="p" className="text-default-black text-center">
          해당 영상은 <span className="text-destructive">개인정보 보호를 위한 마스킹 처리</span>를 했음을 알려드립니다.
        </Typography>
      </div>
    </div>
  )
}
