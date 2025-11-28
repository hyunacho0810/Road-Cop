import { useState, useRef, useMemo, useEffect } from "react"
import { Search } from "lucide-react"
import SearchBar from "@/components/common/SearchBar"
import { Dialog, DialogContent, DialogDescription, DialogTrigger } from "@/components/ui/dialog"
import { DialogTitle } from "@radix-ui/react-dialog"
import { getViolationNoticeBySearch } from "@/api/search"
import { NoticeDetailResponseDTO } from "@/types/dto"
import NoticeDetail from "@/components/features/search/NoticeDetail"
import Loading from "@/components/common/Loading"
import { dev } from "@/lib/dev"

export default function ViolationSearchDialog() {
  // 검색 Dialog 상태
  const [isSearchDialogOpen, setIsSearchDialogOpen] = useState(false)
  const [searchValue, setSearchValue] = useState("")
  const [searchError, setSearchError] = useState<string | null>(null)

  // 결과 Dialog 상태
  const [isResultDialogOpen, setIsResultDialogOpen] = useState(false)
  const [noticeData, setNoticeData] = useState<NoticeDetailResponseDTO | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const lastNoticeNumberRef = useRef<string | null>(null)
  const lastErrorNoticeNumberRef = useRef<string | null>(null)

  // 검색 Dialog가 열릴 때 lastNoticeNumberRef 초기화 (에러는 유지)
  useEffect(() => {
    if (isSearchDialogOpen) {
      lastNoticeNumberRef.current = null
      // 에러는 유지 (같은 코드를 다시 검색할 때 에러 메시지가 계속 떠있어야 함)
    }
  }, [isSearchDialogOpen])

  // API 호출하여 실제 데이터 가져오기
  const fetchNoticeData = async (noticeNumber: string) => {
    setIsLoading(true)
    setNoticeData(null)
    setSearchError(null)
    await getViolationNoticeBySearch(noticeNumber)
      .then((data) => {
        dev.log("noticeData 정보 조회 결과", data)
        setNoticeData(data)
        setIsSearchDialogOpen(false)
        setIsResultDialogOpen(true)
        setSearchValue("")
        lastErrorNoticeNumberRef.current = null // 성공하면 에러 코드 초기화
      })
      .catch((error) => {
        dev.error("noticeData 정보 조회 실패", error)
        setNoticeData(null)
        const errorMessage = "위반 정보가 존재하지 않습니다. 정확한 위반 코드를 입력해주세요."
        setSearchError(errorMessage)
        lastErrorNoticeNumberRef.current = noticeNumber // 에러가 발생한 코드 저장
      })
      .finally(() => {
        setIsLoading(false)
      })
  }

  // 검색 핸들러
  const handleSearch = (query: string) => {
    const trimmed = query.trim()
    setSearchValue(query)
    
    // 같은 코드를 다시 검색하려고 하면 (이미 에러가 발생한 코드)
    if (trimmed && trimmed === lastErrorNoticeNumberRef.current) {
      setSearchError("위반 정보가 존재하지 않습니다. 정확한 위반 코드를 입력해주세요.")
      return
    }
    
    // 입력값이 변경되면 에러 초기화
    if (trimmed !== lastErrorNoticeNumberRef.current) {
      setSearchError(null)
    }
    
    if (trimmed === lastNoticeNumberRef.current) {
      return
    }
    if (trimmed) {
      lastNoticeNumberRef.current = trimmed
      fetchNoticeData(trimmed)
    } else {
      setNoticeData(null)
      lastNoticeNumberRef.current = null
      lastErrorNoticeNumberRef.current = null
    }
  }

  // 결과 콘텐츠 메모이제이션
  const resultContent = useMemo(() => {
    if (isLoading) {
      return <Loading />
    }

    if (noticeData) {
      return <NoticeDetail noticeData={noticeData} />
    }

    return null
  }, [isLoading, noticeData])

  return (
    <>
      {/* 검색 Dialog */}
      <Dialog open={isSearchDialogOpen} onOpenChange={setIsSearchDialogOpen}>
        <DialogTrigger className="flex">
          <Search className="h-5 w-5 icon-btn-white" />
          <span className="sr-only">검색</span>
        </DialogTrigger>
        <DialogContent className="px-4 gap-2">
          <DialogTitle className="mb-0">위반 코드 검색</DialogTitle>
          <DialogDescription className="mb-0">예)RN-20250000-0-000000</DialogDescription>
          {searchError && !isLoading && <div className="text-sm text-red-500">{searchError}</div>}
          <div className="flex items-center gap-2">
            <div className="flex-1">
              <SearchBar
                mode="mini-submit"
                value={searchValue}
                onChange={(value) => {
                  setSearchValue(value)
                  // 입력값이 변경되면 에러 초기화 (같은 에러 코드가 아닌 경우)
                  const trimmed = value.trim()
                  if (trimmed !== lastErrorNoticeNumberRef.current) {
                    setSearchError(null)
                  }
                  if (!trimmed) {
                    setNoticeData(null)
                    lastErrorNoticeNumberRef.current = null
                  }
                }}
                onSubmit={handleSearch}
              />
            </div>
          </div>
          {isLoading && (
            <div className="flex justify-center py-4">
              <Loading />
            </div>
          )}
        </DialogContent>
      </Dialog>

      {/* 결과 Dialog */}
      <Dialog open={isResultDialogOpen} onOpenChange={setIsResultDialogOpen}>
        <DialogContent className="min-w-[70vw] max-h-[95vh] overflow-y-auto rounded-lg flex flex-col p-4">
          {resultContent}
        </DialogContent>
      </Dialog>
    </>
  )
}
