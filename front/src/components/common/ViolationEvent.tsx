import { Item, ItemContent, ItemDescription, ItemGroup, ItemTitle } from "@/components/ui/item"

const violationEvent = [
  {
    id: 1,
    title: "위반 내용",
    description: "방향 지시등 불이행",
  },
  {
    id: 2,
    title: "위반 일시",
    description: "2025년 01월 01일 12시 00분 00초",
  },
  {
    id: 3,
    title: "적용 법조",
    description: "도로교통법 제 5조",
  },
  {
    id: 4,
    title: "과태료",
    description: "30,000원",
  },

]

export default function ViolationEvent() {
  return (
    <div className="section min-w-[50vw]">
        <ItemGroup className="w-full">
          {violationEvent.map((item) => (
            <Item key={item.id}>
              <ItemContent direction="row">
                <ItemTitle className="text-police-blue font-bold ">{item.title}</ItemTitle>
                <ItemDescription className="text-default-black">{item.description}</ItemDescription>
              </ItemContent>
            </Item>
          ))}
      </ItemGroup>
    </div>
  )
}
