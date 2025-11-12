import { NoticeDetailResponseDTO, VideoQRNoticeResponseDTO, VideoQRResponseDTO, ViolationDetailResponseDTO } from "@/types/dto"
import { formatDateTime, formatFineAmount } from "@/utils/format"
import { Table, TableBody, TableCell, TableRow } from "@/components/ui/table"

type InfoSectionType = "violation" | "car" | "notice" | "video-qr"

interface InfoSectionProps {
  type: InfoSectionType
  violationData?: ViolationDetailResponseDTO
  noticeData?: NoticeDetailResponseDTO
  videoQrData?: VideoQRResponseDTO
}

export default function InfoSection({ type, violationData, noticeData, videoQrData }: Readonly<InfoSectionProps>) {
  const getItems = () => {
    if (type === "violation" && violationData) {
      return [
        {
          id: 1,
          title: "위반 내용",
          description: violationData.violationName
        },
        {
          id: 2,
          title: "위반 일시",
          description: formatDateTime(violationData.detectedAt)
        },
        {
          id: 3,
          title: "적용 법조",
          description: violationData.law
        },
        {
          id: 4,
          title: "차량 번호",
          description: violationData.carNumber
        }
      ]
    }
    if (type === "notice" && noticeData) {
      return [
        {
          id: 1,
          title: "위반 내용",
          description: noticeData.violationType
        },
        {
          id: 2,
          title: "위반 일시",
          description: formatDateTime(noticeData.detectedAt)
        },
        {
          id: 3,
          title: "적용 법조",
          description: noticeData.law
        },
        {
          id: 4,
          title: "과태료",
          description: formatFineAmount(noticeData.fineAmount)
        },
        {
          id: 5,
          title: "과태료 납부 기한",
          description: formatDateTime(noticeData.dueDate)
        }
      ]
    }

    if (type === "car" && noticeData) {
      return [
        {
          id: 1,
          title: "차량 번호",
          description: noticeData.licensePlate
        },
        {
          id: 2,
          title: "소유자 이름",
          description: noticeData.name
        },
        {
          id: 3,
          title: "주소",
          description: noticeData.address
        },
        {
          id: 4,
          title: "전화번호",
          description: noticeData.phoneNumber
        }
      ]
    }
    if (type === "video-qr" && videoQrData) {
      return [
        {
          id: 1,
          title: "고지서 번호",
          description: videoQrData.noticeNumber
        },
        {
          id: 2,
          title: "과태료 납부 기한",
          description: formatDateTime(videoQrData.dueDate)
        }
      ]
    }

    return []
  }

  const items = getItems()

  return (
    <div className="border border-gray-300 h-full flex flex-col">
      <Table>
        <TableBody>
          {items.map((item) => (
            <TableRow key={item.id} className="border-b last:border-b-0">
              <TableCell className="font-bold text-police-blue bg-gray-50 px-4 whitespace-normal">
                {item.title}
              </TableCell>
              <TableCell className="text-default-black whitespace-normal break-words">{item.description}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}
