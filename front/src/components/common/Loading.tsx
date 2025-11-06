import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/components/ui/empty";
import { Spinner } from "@/components/ui/spinner";

export default function Loading() {
  return (
    <Empty>
    <EmptyHeader>
      <EmptyMedia variant="default">
        <Spinner />
      </EmptyMedia>
      <EmptyTitle>요청을 처리중입니다.</EmptyTitle>
      <EmptyDescription>
        요청을 처리중입니다. 잠시만 기다려주세요.
      </EmptyDescription>
    </EmptyHeader>
  </Empty>
  )
}