import SearchBar from "@/components/common/SearchBar"
import Typography from "@/components/ui/typography"

interface VideoQrFormProps {
  onSubmit: (token: string) => void
  isNotFound?: boolean
}

export default function VideoQrForm({ onSubmit, isNotFound }: Readonly<VideoQrFormProps>) {
  return (
    <div className="flex flex-col items-center justify-center">
      {/* 로고 및 타이틀 섹션 */}
      <div className="flex flex-col items-center justify-center">
        <img src="/images/road-cop.png" alt="logo" className="w-[150px]" />
        <Typography type="h1" className="text-police-yellow text-[2.5rem]">
          ROAD-COP
        </Typography>
      </div>

      {/* 검색어 입력 섹션 */}
      <div className="flex flex-col items-center">
        <SearchBar mode="submit" onSubmit={onSubmit} />
        {/* 안내문구 섹션 */}
        <Typography type="h4" className="text-default-white text-center">
          {isNotFound ? (
            <>
              <span className="destructive"> ⚠️ 영상 정보를 찾을 수 없습니다</span>
              <span className="text-police-yellow"> 인증 코드</span>를 다시 확인해주세요.
            </>
          ) : (
            <>
              고지서의 <span className="text-police-yellow"> 인증 코드</span>를 입력해주세요.
            </>
          )}
        </Typography>
      </div>
    </div>
  )
}
