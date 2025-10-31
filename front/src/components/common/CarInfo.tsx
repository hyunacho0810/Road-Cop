import { Item, ItemActions, ItemContent, ItemDescription, ItemGroup, ItemTitle } from "@/components/ui/item"
import { Button } from "@/components/ui/button"

const carInfo = [
  {
    id: 1,
    title: "차량 번호",
    description: "157고 4895",
  },
  {
    id: 2,
    title: "차량 종류",
    description: "소형",
  },
  {
    id: 3,
    title: "소유자",
    description: "김강쥐",
  },
  {
    id: 4,
    title: "주소",
    description: "서울시 광진구 자양동",
  },
  {
    id: 5,
    title: "전화번호",
    description: "010-1234-5678",
  },
]

export default function CarInfo() {
  return (
    <div className="section min-w-[50vw]">
        <ItemGroup className="w-full">
          {carInfo.map((item) => (
            <Item key={item.id}>
              <ItemContent direction="row">
                <ItemTitle className="text-police-blue font-bold">{item.title}</ItemTitle>
                <ItemDescription>{item.description}</ItemDescription>
              </ItemContent>
            </Item>
          ))}
      </ItemGroup>
    </div>
  )
}
