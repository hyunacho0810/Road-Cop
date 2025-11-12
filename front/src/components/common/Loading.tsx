import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/components/ui/empty"
import { Spinner } from "@/components/ui/spinner"
import { cn } from "@/lib/utils"

type LoadingProps = {
  readonly type?: "white"
}

export default function Loading({ type }: LoadingProps) {
  return (
    <Empty>
      <EmptyHeader>
        <EmptyMedia variant="default">
          <Spinner className={cn(type === "white" ? "text-default-white" : "default", "size-20")} />
        </EmptyMedia>
        <EmptyTitle className={type === "white" ? "text-default-white" : "default"}>요청을 처리중입니다.</EmptyTitle>
        <EmptyDescription className={type === "white" ? "text-default-white" : "default"}>
          요청을 처리중입니다. 잠시만 기다려주세요.
        </EmptyDescription>
      </EmptyHeader>
    </Empty>
  )
}
