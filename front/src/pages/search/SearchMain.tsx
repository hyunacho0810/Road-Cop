import { useMemo, useRef, useState } from "react"
import SearchBar from "@/components/common/SearchBar"
import NoticeDetail from "@/components/features/search/NoticeDetail"
import { NoticeDetailResponseDTO } from "@/types/dto"
import { getViolationNoticeBySearch } from "@/api/search"
import { dev } from "@/lib/dev"
import Loading from "@/components/common/Loading"
import { Empty, EmptyDescription, EmptyTitle } from "@/components/ui/empty"

export default function SearchMain() {
  const [searchValue, setSearchValue] = useState("")
  const [showResult, setShowResult] = useState(false)
  const [noticeData, setNoticeData] = useState<NoticeDetailResponseDTO | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const lastNoticeNumberRef = useRef<string | null>(null)

  // API 호출하여 실제 데이터 가져오기
  const fetchNoticeData = async (noticeNumber: string) => {
    setIsLoading(true)
    setShowResult(true)
    setNoticeData(null)
    await getViolationNoticeBySearch(noticeNumber)
      .then((data) => {
        dev.log("noticeData 정보 조회 결과", data)
        setNoticeData(data)
      })
      .catch((error) => {
        dev.error("noticeData 정보 조회 실패", error)
        setNoticeData(null)
      })
      .finally(() => {
        setIsLoading(false)
      })
  }

  // 검색 핸들러
  const handleSearch = (query: string) => {
    const trimmed = query.trim()
    setSearchValue(query)
    if (trimmed === lastNoticeNumberRef.current) {
      return
    }
    if (trimmed) {
      lastNoticeNumberRef.current = trimmed
      fetchNoticeData(trimmed)
    } else {
      setShowResult(false)
      setNoticeData(null)
      lastNoticeNumberRef.current = null
    }
  }

  // 결과 콘텐츠 메모이제이션
  const resultContent = useMemo(() => {
    if (!showResult) {
      return null
    }

    if (isLoading) {
      return <Loading />
    }

    if (noticeData) {
      return <NoticeDetail noticeData={noticeData} />
    }

    return (
      <Empty className="gap-2">
        <EmptyTitle>위반 정보가 존재하지 않습니다.</EmptyTitle>
        <EmptyDescription>정확한 위반 코드를 입력해주세요.</EmptyDescription>
      </Empty>
    )
  }, [showResult, isLoading, noticeData])


  
  return (
    <div className="w-full h-full flex flex-col items-center py-4">
      <div className="flex-shrink-0">
        <SearchBar
          mode="search"
          value={searchValue}
          onSubmit={handleSearch}
          onChange={(value) => {
            setSearchValue(value)
            if (!value.trim()) {
              setShowResult(false)
              setNoticeData(null)
            }
          }}
        />
      </div>
      <div className="flex-1 w-full flex items-start justify-center pt-4 overflow-auto">{resultContent}</div>
    </div>
  )
}
