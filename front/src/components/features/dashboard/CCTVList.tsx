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
  const sortedCCTVList = useMemo(() => [...cctvList].sort((a, b) => b.total - a.total), [cctvList])

  return (
    <>
      <Separator />
      <div className="px-4 mt-4">
        <div className="flex justify-between items-center">
          <Typography type="h2">CCTV 목록</Typography>
          <Typography type="small">총 {sortedCCTVList.length}개</Typography>
        </div>
      </div>
      <ScrollArea className="h-72">
        <div className="px-4">
          <div className="my-2">
            {sortedCCTVList.map((item) => (
              <Fragment key={item.id}>
                <button
                  className="flex items-center justify-between w-full cursor-pointer hover:bg-gray-100 rounded p-2"
                  onClick={() => {
                    onCctvClick?.(item.id)
                  }}
                >
                  <div className="flex flex-row items-start gap-1">
                    <Typography type="small">{item.name}</Typography>
                    <Typography type="small" className="text-muted-foreground">
                      ({item.total.toLocaleString()})
                    </Typography>
                  </div>
                  <VideoIcon className="w-5 h-5 text-default-black opacity-80" />
                </button>
                <Separator />
              </Fragment>
            ))}
          </div>
        </div>
      </ScrollArea>
    </>
  )
}
