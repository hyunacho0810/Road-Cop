import { Item, ItemContent, ItemDescription, ItemGroup, ItemTitle } from "../ui/item"
import Typography from "../ui/typography"

const violationEventList = [
  {
    id: 1,
    title: "방향지시등 불이행",
    count: 18,
  },
  {
    id: 2,
    title: "실선구간 차선변경",
    count: 15,
  },
  {
    id: 3,
    title: "동시 차로변경",
    count: 12,
  },
  {
    id: 4,
    title: "차선 물기",
    count: 12,
  },
  {
    id: 5,
    title: "2개 차로 연속 변경",
    count: 9,
  },
  {
    id: 6,
    title: "정체구간 차선변경",
    count:14,
  },
  {
    id: 7,
    title: "안전거리 미확보 차선변경",
    count: 16,
  },
]

export default function ViolationEventList() {
  return (
    <div className="p-4">
      <Typography type="h2">비정상 주행 탐지 내역</Typography>
      <div>
        <Typography type="h4">총 <span className="text-red-500">95</span>건</Typography>
        <ItemGroup className="w-full">
          {violationEventList.map((item) => (
            <Item key={item.id} className="p-0 py-1">
              <ItemContent direction="row">
                <ItemTitle className="text-default-black font-bold ">{item.title}</ItemTitle>
                <ItemDescription className="text-default-black"> <span className="text-red-500">{item.count}</span> 건</ItemDescription>
              </ItemContent>
            </Item>
          ))}
        </ItemGroup>
      </div>
    </div>
  )
}
