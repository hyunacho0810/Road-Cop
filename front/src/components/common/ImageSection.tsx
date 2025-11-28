import { useEffect, useState } from "react"
import { Table, TableBody, TableCell, TableRow } from "@/components/ui/table"
import Typography from "../ui/typography"

interface ImageSectionProps {
  imageSrc: string
  title: string
  className?: string
}

export default function ImageSection({ imageSrc, title, className }: Readonly<ImageSectionProps>) {
  const [hasError, setHasError] = useState(false)


  useEffect(() => {
    setHasError(false)
  }, [imageSrc])
  
  /** 이미지 로드 실패 시 에러 상태 설정 */
  const handleImageError = () => {
    setHasError(true)
  }

  const showErrorMessage = !imageSrc || hasError

  return (
    <div className="bg-default-white border border-gray-300 h-full">
      <Table>
        <TableBody>
          <TableRow className="border-b">
            <TableCell className="font-bold text-police-blue bg-gray-50 text-center p-2">
              {title}
            </TableCell>
          </TableRow>
          <TableRow>
            <TableCell className="p-4">
              <div className="flex items-center justify-center">
                {showErrorMessage ? (
                  <div className="flex items-center justify-center">
                    <Typography type="p">이미지가 없습니다.</Typography>
                  </div>
                ) : (
                  <img
                    src={imageSrc}
                    alt={title}
                    className={`max-w-full max-h-full object-contain ${className}`}
                    onError={handleImageError}
                  />
                )}
              </div>
            </TableCell>
          </TableRow>
        </TableBody>
      </Table>
    </div>
  )
}
