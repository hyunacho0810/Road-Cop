import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import Typography from "@/components/ui/typography"
import { Button } from "@/components/ui/button"
import { ChevronLeft } from "lucide-react"
import { useNavigate, useParams } from "react-router-dom"
import { Dialog, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog"
import ViolationDetailModal from "@/components/features/dashboard/ViolationDetailModal"
import { formatTime } from "@/utils/format"
import { useViolations } from "@/hooks/queries/useViolations"
import { useServerPagination } from "@/hooks/usePagination"
import { dev } from "@/lib/dev"
import Loading from "@/components/common/Loading"
import { Empty, EmptyContent, EmptyTitle } from "@/components/ui/empty"
import PaginationControls from "@/components/common/PaginationControls"

export default function ViolationList() {
  const { cctvId } = useParams<{ cctvId: string }>()
  const cctvIdNumber = Number(cctvId)
  const navigate = useNavigate()
  const pageSize = 8

  /**
   * 위반 내역 데이터 (서버 사이드 페이지네이션)
   * 초기 데이터 로드 (totalPages를 얻기 위해)
   */
  const { data: initialData } = useViolations({ 
    cctvId: cctvIdNumber, 
    page: 1, 
    size: pageSize 
  })

  /**
   * 서버 사이드 페이지네이션
   */
  const { currentPage, handlePageChange } = useServerPagination({
    initialPage: 1,
    totalPages: initialData?.totalPages ?? 1
  })

  /**
   * 위반 내역 데이터 (서버 사이드 페이지네이션)
   * currentPage가 변경되면 자동으로 API 재호출
   */
  const { data: violationsData, isLoading, error } = useViolations({ 
    cctvId: cctvIdNumber, 
    page: currentPage, 
    size: pageSize 
  })
  dev.log("violationsData", violationsData)

  const displayData = violationsData ?? initialData

  // 로딩 중인 경우
  if (isLoading) {
    return <Loading />
  }

  // 에러 발생 시
  if (error) {
    throw error
  }

  // 데이터가 없는 경우
  if (!displayData) {
    return null
  }

  const { total, cctvName, items, totalPages } = displayData

  // 뒤로가기
  const handleGoBack = () => {
    navigate(-1)
  }

  return (
    <div className="w-full  p-2 bg-default-white flex flex-col flex-1 ">
      <div className="w-[80%] mx-auto flex-1 flex flex-col min-h-0 ">
        {/* 위반 내역 리스트 타이틀 */}
        <div className="flex flex-row gap-4 items-center py-4">
          <Button
            variant="outline"
            size="sm"
            className="flex flex-row gap-2 items-center cursor-pointer"
            onClick={handleGoBack}
          >
            <ChevronLeft className="w-4 h-4" />
          </Button>
          <Typography type="h2">
            <span className="text-police-blue">{cctvName}</span> 위반 내역 리스트
          </Typography>
        </div>
        {/* 위반 목록 */}
        {total === 0 ? (
          <Empty className="flex-col gap-2">
            <EmptyTitle>위반 내역 정보가 존재하지 않습니다.</EmptyTitle>
            <EmptyContent>돌아가시려면 좌측 상단의 뒤로가기 버튼을 클릭해주세요.</EmptyContent>
          </Empty>
        ) : (
        <Table className="w-full [&_table]:table-fixed">
          <TableHeader>
            <TableRow className="hover:bg-transparent">
              <TableHead className="w-[80px] font-bold">번호</TableHead>
              <TableHead className="w-[150px] font-bold">위반 코드</TableHead>
              <TableHead className="w-[150px] font-bold">차량 번호</TableHead>
              <TableHead className="w-[200px] font-bold">위반 유형</TableHead>
              <TableHead className="w-[200px] font-bold">발생 시간</TableHead>
              <TableHead className="w-[120px] font-bold"> </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody className="flex-1">
            {Array.from({ length: pageSize }, (_, index) => {
              const violation = items[index]
              // 최신 단속이 먼저 오므로 번호는 역순으로 계산
              const rowNumber = total - (currentPage - 1) * pageSize - index

              // 데이터가 없는 경우 빈 행 렌더링 (레이아웃 유지를 위해)
              if (!violation) {
                return (
                  <TableRow key={`empty-${total - index}`} className="py-4">
                    <TableCell className="font-medium py-4">
                      <span className="opacity-0 select-none pointer-events-none">-</span>
                    </TableCell>
                    <TableCell className="py-4">
                      <span className="opacity-0 select-none pointer-events-none">-</span>
                    </TableCell>
                    <TableCell className="py-4">
                      <span className="opacity-0 select-none pointer-events-none">-</span>
                    </TableCell>
                    <TableCell className="py-4">
                      <span className="opacity-0 select-none pointer-events-none">-</span>
                    </TableCell>
                    <TableCell className="py-4">
                      <span className="opacity-0 select-none pointer-events-none">-</span>
                    </TableCell>
                    <TableCell className="py-4">
                      <Button variant="outline" size="sm" className="opacity-0 pointer-events-none">
                        상세보기
                      </Button>
                    </TableCell>
                  </TableRow>
                )
              }

              return (
                <TableRow key={violation.violationId} className="py-4">
                  <TableCell className="font-medium py-4">{rowNumber}</TableCell>
                  <TableCell className="py-4 min-w-[200px]">{violation.noticeNumber ?? "처리중인 데이터입니다."}</TableCell>
                  <TableCell className="py-4">{violation.carNumber}</TableCell>
                  <TableCell className="py-4">{violation.violationName}</TableCell>
                  <TableCell className="py-4">{formatTime(violation.detectedAt)}</TableCell>
                  <TableCell className="py-4">
                    {violation.noticeNumber ? (
                      <Dialog>
                        <DialogTrigger asChild>
                          <Button variant="outline" size="sm" className="cursor-pointer min-w-[80px]">
                            상세보기
                          </Button>
                        </DialogTrigger>
                        <DialogTitle/>
                        <DialogDescription/>
                        <ViolationDetailModal violationId={violation.violationId} />
                      </Dialog>
                    ) : (
                      <Button variant="outline" size="sm" disabled className="min-w-[80px]">
                        처리중
                      </Button>
                    )}
                  </TableCell>
                </TableRow>
              )
            })}
          </TableBody>
        </Table>
        )}
      </div>

      {/* 페이지네이션 */}
      {items.length > 0 && (
        <PaginationControls
          currentPage={currentPage}
          totalPages={totalPages}
          onPageChange={handlePageChange}
        />
      )}
    </div>
  )
}
