import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import Typography from "@/components/ui/typography"
import { Button } from "@/components/ui/button"
import { RefreshCw, ChevronDown, ChevronUp } from "lucide-react"
import { formatTime } from "@/utils/format"
import { useViolations } from "@/hooks/queries/useViolations"
import { useServerPagination } from "@/hooks/usePagination"
import { dev } from "@/lib/dev"
import Loading from "@/components/common/Loading"
import PaginationControls from "@/components/common/PaginationControls"
import ViolationDetailContent from "./ViolationDetailContent"
import { useState, useEffect, useRef, Fragment } from "react"

export default function ViolationList({ cctvId }: { readonly cctvId: number }) {
  const cctvIdNumber = Number(cctvId)
  const pageSize = 8
  const [refreshStatus, setRefreshStatus] = useState<"idle" | "loading" | "success">("idle")
  const [expandedViolationId, setExpandedViolationId] = useState<number | null>(null)
  const prevIsFetchingRef = useRef(false)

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
  const {
    data: violationsData,
    isLoading,
    isFetching,
    error,
    refetch,
    isSuccess
  } = useViolations({
    cctvId: cctvIdNumber,
    page: currentPage,
    size: pageSize
  })
  dev.log("violationsData", violationsData)

  // API 상태에 따라 새로고침 상태 업데이트
  useEffect(() => {
    // isFetching이 true로 변경되었을 때 (로딩 시작)
    if (isFetching && !prevIsFetchingRef.current) {
      setRefreshStatus("loading")
    }
    // isFetching이 false로 변경되고 성공했을 때 (로딩 완료)
    else if (!isFetching && prevIsFetchingRef.current && isSuccess) {
      setRefreshStatus("success")
      // 1초 후 원래 상태로 복귀
      const timer = setTimeout(() => {
        setRefreshStatus("idle")
      }, 1000)
      prevIsFetchingRef.current = isFetching
      return () => clearTimeout(timer)
    }

    // 이전 상태 업데이트
    if (prevIsFetchingRef.current !== isFetching) {
      prevIsFetchingRef.current = isFetching
    }
  }, [isFetching, isSuccess])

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

  const { total, items, totalPages } = displayData

  // 새로고침 핸들러
  const handleRefresh = async () => {
    setRefreshStatus("loading")
    await refetch()
  }

  // 버튼 텍스트 및 상태 결정
  const getButtonText = () => {
    if (refreshStatus === "loading") return "로딩중"
    if (refreshStatus === "success") return "완료"
    return "새로고침"
  }

  const isButtonDisabled = refreshStatus === "loading" || refreshStatus === "success" || isFetching

  return (
    <div className="p-4 w-full h-full flex flex-col">
      <div className="flex flex-col gap-2 flex-1 min-w-0 w-full">
        {/* 타이틀 영역 */}
        <div className="flex items-center gap-4">
          <Typography type="h2">위반 내역 리스트</Typography>
          <Button
            variant="outline"
            size="sm"
            onClick={handleRefresh}
            disabled={isButtonDisabled}
            className="flex items-center gap-2 min-w-[100px]"
          >
            <RefreshCw className={`w-4 h-4 ${refreshStatus === "loading" || isFetching ? "animate-spin" : ""}`} />
            {getButtonText()}
          </Button>
        </div>

        {/* 목록 영역 (스크롤) */}
        {total === 0 ? (
          <div className="text-muted-foreground py-0">위반 내역 정보가 존재하지 않습니다.</div>
        ) : (
          <div className="flex-1 min-h-0 overflow-y-auto pr-1">
            <Table className="w-full [&_table]:table-fixed">
              <TableHeader>
                <TableRow className="hover:bg-transparent">
                  <TableHead className="w-[150px] font-bold">위반 코드</TableHead>
                  <TableHead className="w-[200px] font-bold">위반 유형</TableHead>
                  <TableHead className="w-[200px] font-bold">발생 시간</TableHead>
                  <TableHead className="w-[120px] font-bold"> </TableHead>
                </TableRow>
              </TableHeader>
              <TableBody className="flex-1">
                {Array.from({ length: pageSize }, (_, index) => {
                  const violation = items[index]

                  // 데이터가 없는 경우 빈 행 렌더링 (레이아웃 유지를 위해)
                  if (!violation) {
                    return (
                      <TableRow key={`empty-${total - index}`} className="py-2">
                        <TableCell className="py-2 ">
                          <span className="opacity-0 select-none pointer-events-none">-</span>
                        </TableCell>
                        <TableCell className="py-2">
                          <span className="opacity-0 select-none pointer-events-none">-</span>
                        </TableCell>
                        <TableCell className="py-2">
                          <span className="opacity-0 select-none pointer-events-none">-</span>
                        </TableCell>
                        <TableCell className="py-2">
                          <Button variant="outline" size="sm" className="opacity-0 pointer-events-none ">
                            상세보기
                          </Button>
                        </TableCell>
                      </TableRow>
                    )
                  }

                  const isExpanded = expandedViolationId === violation.violationId

                  return (
                    <Fragment key={violation.violationId}>
                      <TableRow className="py-2 border-b !border-b">
                        <TableCell className="py-2 min-w-[200px]">
                          {violation.noticeNumber ?? "처리중인 데이터입니다."}
                        </TableCell>
                        <TableCell className="py-2">{violation.violationName}</TableCell>
                        <TableCell className="py-2">{formatTime(violation.detectedAt)}</TableCell>
                        <TableCell className="py-2">
                          {violation.noticeNumber ? (
                            <Button
                              variant="outline"
                              size="sm"
                              className="min-w-[80px] flex items-center gap-1"
                              onClick={() => {
                                setExpandedViolationId(isExpanded ? null : violation.violationId)
                              }}
                            >
                              상세보기
                              {isExpanded ? (
                                <ChevronUp className="w-4 h-4" />
                              ) : (
                                <ChevronDown className="w-4 h-4" />
                              )}
                            </Button>
                          ) : (
                            <Button variant="outline" size="sm" disabled className="min-w-[80px]">
                              처리중
                            </Button>
                          )}
                        </TableCell>
                      </TableRow>
                      {violation.noticeNumber && isExpanded && (
                        <TableRow key={`${violation.violationId}-detail`}>
                          <TableCell colSpan={4} className="p-0">
                            <div className="overflow-hidden animate-in slide-in-from-top-1 duration-200">
                              <div className="p-4">
                                <ViolationDetailContent violationId={violation.violationId} />
                              </div>
                            </div>
                          </TableCell>
                        </TableRow>
                      )}
                    </Fragment>
                  )
                })}
              </TableBody>
            </Table>
          </div>
        )}

        {/* 페이지네이션 */}
        {items.length > 0 && (
          <PaginationControls currentPage={currentPage} totalPages={totalPages} onPageChange={handlePageChange} />
        )}
      </div>
    </div>
  )
}
