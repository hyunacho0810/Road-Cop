import {
  Pagination,
  PaginationContent,
  PaginationItem,
  PaginationLink,
  PaginationNext,
  PaginationPrevious,
  PaginationEllipsis
} from "@/components/ui/pagination"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import Typography from "@/components/ui/typography"
import { Button } from "@/components/ui/button"
import { ChevronLeft } from "lucide-react"
import { useNavigate, useParams } from "react-router-dom"
import { usePagination } from "@/hooks/usePagination"
import { Dialog, DialogTrigger } from "@/components/ui/dialog"
import ViolationDetailModal from "@/components/features/dashboard/ViolationDetailModal"
import { formatTime } from "@/utils/format"
import { useViolations } from "@/hooks/queries/useViolations"
import { dev } from "@/lib/dev"
import { ViolationEvent } from "@/types/dto"
import Loading from "@/components/common/Loading"
import ErrorPage from "@/pages/Error"
import { emptyPaginationSource, PaginationSource } from "@/types/api"
import { Empty, EmptyContent, EmptyTitle } from "@/components/ui/empty"

export default function ViolationList() {
  const { cctvId } = useParams<{ cctvId: string }>()
  const cctvIdNumber = Number(cctvId)
  const navigate = useNavigate()

  /**
   * 위반 내역 데이터
   */
  const { data: violationsData, isLoading, error } = useViolations({ cctvId: cctvIdNumber, page: 1, size: 8 })
  dev.log("violationsData", violationsData)

  /**
   * 페이지네이션 소스
   */
  const paginationSource: PaginationSource = violationsData
    ? {
        items: violationsData.items,
        initialPage: violationsData.page,
        size: violationsData.size,
        totalPages: violationsData.totalPages
      }
    : emptyPaginationSource

  const { currentPage, currentItems, visiblePages, startIndex, handlePageChange, canGoPrevious, canGoNext } =
    usePagination({
      items: paginationSource.items as ViolationEvent[],
      initialPage: paginationSource.initialPage,
      size: paginationSource.size,
      totalPages: paginationSource.totalPages
    })

  // 로딩 중인 경우
  if (isLoading) {
    return <Loading />
  }

  // 에러 발생 시
  if (error) {
    return <ErrorPage />
  }

  // 데이터가 없는 경우
  if (!violationsData) {
    return null
  }

  const { total, cctvName, size } = violationsData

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
        {currentItems.length === 0 ? (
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
            {Array.from({ length: size }, (_, index) => {
              const violation = currentItems[index]
              // 최신 단속이 먼저 오므로 번호는 역순으로 계산
              const rowNumber = total - startIndex - index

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
                  <TableCell className="py-4">{violation.noticeNumber}</TableCell>
                  <TableCell className="py-4">{violation.carNumber}</TableCell>
                  <TableCell className="py-4">{violation.violationName}</TableCell>
                  <TableCell className="py-4">{formatTime(violation.detectedAt)}</TableCell>
                  <TableCell className="py-4">
                    <Dialog>
                      <DialogTrigger asChild>
                        <Button variant="outline" size="sm">
                          상세보기
                        </Button>
                      </DialogTrigger>
                      <ViolationDetailModal cctvId={cctvIdNumber} violationId={violation.violationId} />
                    </Dialog>
                  </TableCell>
                </TableRow>
              )
            })}
          </TableBody>
        </Table>
        )}
      </div>

      {/* 페이지네이션 */}
      {currentItems.length > 0 && (
      <Pagination className="flex-shrink-0 mt-2">
        <PaginationContent>
          <PaginationItem>
            <PaginationPrevious
              href="#"
              className="rounded-none"
              onClick={(e) => {
                e.preventDefault()
                handlePageChange(currentPage - 1)
              }}
              style={{
                pointerEvents: canGoPrevious ? "auto" : "none",
                opacity: canGoPrevious ? 1 : 0.5
              }}
            />
          </PaginationItem>
          {visiblePages.map((page, index) => {
            if (page === "ellipsis") {
              // ellipsis의 고유 key 생성 (앞뒤 페이지 번호 기반)
              const prevPage = visiblePages[index - 1]
              const nextPage = visiblePages[index + 1]
              return (
                <PaginationItem key={`ellipsis-${prevPage}-${nextPage}`}>
                  <PaginationEllipsis />
                </PaginationItem>
              )
            }
            return (
              <PaginationItem key={page}>
                <PaginationLink
                  href="#"
                  isActive={currentPage === page}
                  className={
                    currentPage === page
                      ? "border-primary! rounded-none border-0 border-b-2 bg-transparent! !shadow-none"
                      : "rounded-none"
                  }
                  onClick={(e) => {
                    e.preventDefault()
                    if (typeof page === "number") {
                      handlePageChange(page)
                    }
                  }}
                >
                  {page}
                </PaginationLink>
              </PaginationItem>
            )
          })}
          <PaginationItem>
            <PaginationNext
              href="#"
              className="rounded-none"
              onClick={(e) => {
                e.preventDefault()
                handlePageChange(currentPage + 1)
              }}
              style={{
                pointerEvents: canGoNext ? "auto" : "none",
                opacity: canGoNext ? 1 : 0.5
              }}
            />
          </PaginationItem>
        </PaginationContent>
      </Pagination>
      )}
    </div>
  )
}
