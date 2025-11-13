import {
  Pagination,
  PaginationContent,
  PaginationItem,
  PaginationLink,
  PaginationNext,
  PaginationPrevious,
  PaginationEllipsis
} from "@/components/ui/pagination"

interface PaginationControlsProps {
  currentPage: number
  totalPages: number
  onPageChange: (page: number) => void
}

export default function PaginationControls({
  currentPage,
  totalPages,
  onPageChange
}: Readonly<PaginationControlsProps>) {
  const canGoPrevious = currentPage > 1
  const canGoNext = currentPage < totalPages

  // visiblePages 계산
  const getVisiblePages = (): (number | "ellipsis")[] => {
    // 페이지가 7개 이하면 모두 표시
    if (totalPages <= 7) {
      return Array.from({ length: totalPages }, (_, i) => i + 1)
    }

    // 페이지가 많을 경우 ellipsis 표시
    const pages: (number | "ellipsis")[] = []
    
    // 첫 페이지
    pages.push(1)
    
    // 현재 페이지 주변
    if (currentPage > 3) {
      pages.push("ellipsis")
    }
    
    const startPage = Math.max(2, currentPage - 1)
    const endPage = Math.min(totalPages - 1, currentPage + 1)
    
    for (let i = startPage; i <= endPage; i++) {
      if (i !== 1 && i !== totalPages) {
        pages.push(i)
      }
    }
    
    if (currentPage < totalPages - 2) {
      pages.push("ellipsis")
    }
    
    // 마지막 페이지
    if (totalPages > 1) {
      pages.push(totalPages)
    }

    return pages
  }

  const visiblePages = getVisiblePages()

  return (
    <Pagination className="flex-shrink-0 mt-2">
      <PaginationContent>
        <PaginationItem>
          <PaginationPrevious
            href="#"
            className="rounded-none"
            onClick={(e) => {
              e.preventDefault()
              if (canGoPrevious) {
                onPageChange(currentPage - 1)
              }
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
                  onPageChange(page)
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
              if (canGoNext) {
                onPageChange(currentPage + 1)
              }
            }}
            style={{
              pointerEvents: canGoNext ? "auto" : "none",
              opacity: canGoNext ? 1 : 0.5
            }}
          />
        </PaginationItem>
      </PaginationContent>
    </Pagination>
  )
}

