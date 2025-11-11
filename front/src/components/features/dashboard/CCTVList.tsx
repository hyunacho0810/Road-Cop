import { getDashboardData } from "@/api/dashboard"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"
import Typography from "@/components/ui/typography"
import { dev } from "@/lib/dev"
import { CCTVListDataProps } from "@/mocks/data/CCTV"
import { useQuery } from "@tanstack/react-query"
import { VideoIcon } from "lucide-react"
import { useEffect } from "react"
import { Fragment } from "react/jsx-runtime"

interface CCTVListProps extends CCTVListDataProps {
  onCctvClick?: (cctvId: number) => void
}

export default function CCTVList({ cctvList, onCctvClick }: Readonly<CCTVListProps>) {
  const { data: dashboardData } = useQuery({
    queryKey: ["dashboard"],
    queryFn: getDashboardData
  })



  return (
    <>
      <Separator />
      <div className="px-4 mt-4">
        <div className="flex justify-between items-center">
          <Typography type="h2">CCTV 목록</Typography>
          <Typography type="small">총 {cctvList.length}개</Typography>
        </div>
      </div>
      <ScrollArea className="h-72">
        <div className="px-4">
          <div className="my-2">
            {cctvList.map((item) => (
              <Fragment key={item.id}>
                <button
                  className="flex items-center justify-between w-full cursor-pointer hover:bg-gray-100 rounded p-2"
                  onClick={() => {
                    onCctvClick?.(item.id)
                  }}
                >
                  <Typography type="small">{item.cctvName}</Typography>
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
