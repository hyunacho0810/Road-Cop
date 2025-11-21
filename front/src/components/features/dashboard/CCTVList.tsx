import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"
import Typography from "@/components/ui/typography"
import { VideoIcon } from "lucide-react"
import { Fragment } from "react/jsx-runtime"
import { CCTVInfo } from "@/types/dto"
import { useMemo } from "react"

interface CCTVListProps {
  cctvList: CCTVInfo[]
  onCctvClick?: (cctvId: number) => void
}

export default function CCTVList({ cctvList, onCctvClick }: Readonly<CCTVListProps>) {
  const sortedCCTVList = useMemo(() => {
    return [...cctvList].sort((a, b) => {
      const aIsActive = a.isActive !== false // 기본값은 true
      const bIsActive = b.isActive !== false
      
      // 활성화된 항목이 먼저 오도록 (true가 false보다 앞에)
      if (aIsActive !== bIsActive) {
        return aIsActive ? -1 : 1
      }
      
      // 같은 활성화 상태면 total 기준으로 내림차순 정렬
      return b.total - a.total
    })
  }, [cctvList])

  return (
    <>
      <Separator />
      <div className="px-4 mt-4">
        <div className="flex justify-between items-center">
          <Typography type="h2">CCTV 목록</Typography>
          <Typography type="small">총 {sortedCCTVList.length}개</Typography>
        </div>
      </div>
      <ScrollArea className="h-full">
        <div className="px-4">
          <div className="my-2 ">
            {sortedCCTVList.map((item) => {
              const isActive = item.isActive !== false // 기본값은 true
              return (
                <Fragment key={item.id}>
                  <button
                    className={`flex items-center justify-between w-full rounded p-2 disabled:cursor-not-allowed ${
                      isActive ? "cursor-pointer hover:bg-gray-100" : "opacity-50"
                    }`}
                    disabled={!isActive}
                    onClick={() => {
                      if (isActive) {
                        onCctvClick?.(item.id)
                      }
                    }}
                  >
                    <div className="flex flex-row items-start gap-1">
                      <Typography type="small" className={isActive ? "" : "text-gray-400"}>
                        {item.name}
                      </Typography>
                      <Typography type="small" className={isActive ? "text-muted-foreground" : "text-gray-400"}>
                        ({item.total.toLocaleString()})
                      </Typography>
                    </div>
                    <VideoIcon className={`w-5 h-5 ${isActive ? "text-default-black opacity-80" : "text-gray-400"}`} />
                  </button>
                  <Separator />
                </Fragment>
              )
            })}
          </div>
        </div>
      </ScrollArea>
    </>
  )
}
