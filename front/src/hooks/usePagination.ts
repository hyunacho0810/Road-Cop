import { useState, useMemo } from 'react'
import { getVisiblePages } from '@/utils/pagination'
import type { ViolationEvent } from '@/types/dto'

/**
 * 페이지네이션 훅
 * @param items 아이템 리스트
 * @param initialPage 초기 페이지
 * @param size 페이지 당 아이템 수
 * @param totalPages 총 페이지 수
 * @returns 
 */
interface UsePaginationOptions {
  items: ViolationEvent[]
  initialPage: number
  size: number
  totalPages: number
}

/**
 * 페이지네이션 반환 타입
 * @param currentPage 현재 페이지
 * @param currentItems 현재 페이지의 아이템 리스트
 * @param visiblePages 보이는 페이지 번호 리스트
 * @param startIndex 현재 페이지의 시작 인덱스
 * @param handlePageChange 페이지 변경 핸들러
 * @param canGoPrevious 이전 페이지 이동 가능 여부
 * @param canGoNext 다음 페이지 이동 가능 여부
 */
interface UsePaginationReturn {
  currentPage: number
  currentItems: ViolationEvent[]
  visiblePages: (number | 'ellipsis')[]
  startIndex: number
  handlePageChange: (page: number) => void
  canGoPrevious: boolean
  canGoNext: boolean
}

export function usePagination({
  items,
  initialPage,
  size,
  totalPages,
}: UsePaginationOptions): UsePaginationReturn {
  const [currentPage, setCurrentPage] = useState(initialPage)

  const startIndex = useMemo(() => (currentPage - 1) * size, [currentPage, size])
  const endIndex = useMemo(() => startIndex + size, [startIndex, size])
  
  const currentItems = useMemo(
    () => items.slice(startIndex, endIndex),
    [items, startIndex, endIndex]
  )

  const visiblePages = useMemo(
    () => getVisiblePages(currentPage, totalPages),
    [currentPage, totalPages]
  )

  const handlePageChange = (page: number) => {
    if (page >= 1 && page <= totalPages) {
      setCurrentPage(page)
    }
  }

  const canGoPrevious = currentPage > 1
  const canGoNext = currentPage < totalPages

  return {
    currentPage,
    currentItems,
    visiblePages,
    startIndex,
    handlePageChange,
    canGoPrevious,
    canGoNext,
  }
}