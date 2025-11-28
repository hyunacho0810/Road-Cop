import { Item, ItemContent, ItemDescription, ItemGroup, ItemTitle } from "../ui/item"
import Typography from "@/components/ui/typography"
import { ViolationEventListDataProps } from "@/mocks/data/Violation"

export default function ViolationEventList({ violationEventList }: Readonly<ViolationEventListDataProps>) {
  return (
    <div className="p-4">
      <Typography type="h2">비정상 주행 탐지 내역</Typography>
      <div>
        <Typography type="h4">
          총 <span className="text-red-500">{violationEventList.todayTotal}</span>건
        </Typography>
        <ItemGroup className="w-full">
          {/*   ⚠️ SonarQube 경고 무시: 
              현재 데이터에 고유 id 값이 없어서 index를 key로 사용했습니다.
              배열 순서가 변경되지 않는 한 안전하며, 
              추후 item에 고유 id가 생기면 key를 교체해야 합니다. */}
          {violationEventList.todayByType.map((item, index) => (
            <Item key={index} className="p-0 py-1">
              <ItemContent direction="row">
                <ItemTitle className="text-default-black font-bold ">{item.typeName}</ItemTitle>
                <ItemDescription className="text-default-black">
                  {" "}
                  <span className="text-red-500">{item.count}</span> 건
                </ItemDescription>
              </ItemContent>
            </Item>
          ))}
        </ItemGroup>
      </div>
    </div>
  )
}
