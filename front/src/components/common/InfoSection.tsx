import { Item, ItemContent, ItemDescription, ItemGroup, ItemTitle } from "@/components/ui/item"
import { NoticeDetailResponseDTO, ViolationDetailResponseDTO } from "@/types/dto"
import { formatDateTime, formatFineAmount } from "@/utils/format"

type InfoSectionType = "violation" | "car" | "notice"

interface InfoSectionProps {
  type: InfoSectionType
  violationData?: ViolationDetailResponseDTO
  noticeData?: NoticeDetailResponseDTO
}

export default function InfoSection({ type, violationData, noticeData }: InfoSectionProps) {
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
          description: formatDateTime(noticeData.detactedAt)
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

    return []
  }

  const items = getItems()

  return (
    <div className="border border-gray-300 rounded-lg p-4">
      <ItemGroup className="w-full">
        {items.map((item) => (
          <Item key={item.id}>
            <ItemContent direction="row">
              <ItemTitle className="text-police-blue font-bold">{item.title}</ItemTitle>
              <ItemDescription className="text-default-black">{item.description}</ItemDescription>
            </ItemContent>
          </Item>
        ))}
      </ItemGroup>
    </div>
  )
}
