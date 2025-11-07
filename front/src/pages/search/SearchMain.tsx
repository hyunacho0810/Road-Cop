import { useState } from "react"
import SearchBar from "@/components/common/SearchBar"
import NoticeDetail from "@/components/features/search/NoticeDetail"

export default function SearchMain() {
  const [searchQuery, setSearchQuery] = useState("")
  const [showResult, setShowResult] = useState(false)

  // 검색 핸들러
  const handleSearch = (query: string) => {
    setSearchQuery(query)
    if (query.trim()) {
      // TODO: API 호출하여 실제 데이터 가져오기 (현재는 mock 데이터 사용)
      setShowResult(true)
    } else {
      setShowResult(false)
    }
  }

  return (
    <div className="w-full h-full flex flex-col items-center py-4">
      <div className="flex-shrink-0">
        <SearchBar 
          mode="search" 
          onSubmit={handleSearch}
          onChange={(value) => {
            if (!value.trim()) {
              setShowResult(false)
            }
          }}
        />
      </div>
      {showResult && searchQuery && (
        <div className="flex-1 w-full flex items-start justify-center pt-4 overflow-auto">
          <NoticeDetail />
        </div>
      )}
    </div>
  )
}
