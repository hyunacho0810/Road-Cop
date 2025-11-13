import { Table, TableBody, TableCell, TableRow } from "@/components/ui/table"
import { useEffect, useState } from "react"
import Typography from "../ui/typography"

interface VideoSectionProps {
  videoSrc: string
  title: string
}

export default function VideoSection({ videoSrc, title }: Readonly<VideoSectionProps>) {
  const [hasError, setHasError] = useState(false)

  useEffect(() => {
    setHasError(false)
  }, [videoSrc])

  /** 이미지 로드 실패 시 에러 상태 설정 */
  const handleVideoError = () => {
    setHasError(true)
  }

  const showErrorMessage = !videoSrc || hasError

  return (
    <div className="bg-default-white border border-gray-300 h-full">
      <Table>
        <TableBody>
          <TableRow className="border-b">
            <TableCell className="font-bold text-police-blue bg-gray-50 text-center p-2">{title}</TableCell>
          </TableRow>
          <TableRow>
            <TableCell className="p-4">
              {showErrorMessage ? (
                <div className="flex items-center justify-center">
                  <Typography type="p">영상이 없습니다.</Typography>
                </div>
              ) : (
                <video className="w-full " src={videoSrc} controls muted onError={handleVideoError} />
              )}
            </TableCell>
          </TableRow>
        </TableBody>
      </Table>
    </div>
  )
}
