import { useState, useMemo, useEffect, useCallback } from 'react'
import { getVisiblePages } from '@/utils/pagination'
import type { ViolationEvent } from '@/types/dto'

/**
 * 클라이언트 사이드 페이지네이션 옵션
 */
interface UseClientPaginationOptions {
  items: ViolationEvent[]
  initialPage: number
  size: number
  totalPages: number
}

/**
 * 서버 사이드 페이지네이션 옵션
 */
interface UseServerPaginationOptions {
  initialPage: number
  totalPages: number
}

/**
 * 공통 페이지네이션 로직
 */
function usePaginationLogic(currentPage: number, totalPages: number, setCurrentPage: (page: number) => void) {
  const handlePageChange = useCallback(
    (page: number) => {
      if (page >= 1 && page <= totalPages) {
        setCurrentPage(page)
      }
    },
    [totalPages, setCurrentPage]
  )

  const canGoPrevious = currentPage > 1
  const canGoNext = currentPage < totalPages

  return {
    handlePageChange,
    canGoPrevious,
    canGoNext
  }
}

/**
 * 페이지네이션 반환 타입 (클라이언트 사이드)
 */
interface UseClientPaginationReturn {
  currentPage: number
  currentItems: ViolationEvent[]
  visiblePages: (number | 'ellipsis')[]
  startIndex: number
  handlePageChange: (page: number) => void
  canGoPrevious: boolean
  canGoNext: boolean
}

/**
 * 페이지네이션 반환 타입 (서버 사이드)
 */
interface UseServerPaginationReturn {
  currentPage: number
  visiblePages: (number | 'ellipsis')[]
  handlePageChange: (page: number) => void
  canGoPrevious: boolean
  canGoNext: boolean
}

/**
 * 클라이언트 사이드 페이지네이션 훅
 * 모든 데이터를 한 번에 가져와서 클라이언트에서 페이지네이션 처리
 */
export function usePagination({
  items,
  initialPage,
  size,
  totalPages,
}: UseClientPaginationOptions): UseClientPaginationReturn {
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

  const { handlePageChange, canGoPrevious, canGoNext } = usePaginationLogic(
    currentPage,
    totalPages,
    setCurrentPage
  )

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

/**
 * 서버 사이드 페이지네이션 훅
 * 페이지 변경 시 서버에서 데이터를 가져옴
 */
export function useServerPagination({
  initialPage,
  totalPages: initialTotalPages,
}: UseServerPaginationOptions): UseServerPaginationReturn {
  const [currentPage, setCurrentPage] = useState(initialPage)
  const [totalPages, setTotalPages] = useState(initialTotalPages)

  // totalPages가 외부에서 변경되면 업데이트
  useEffect(() => {
    setTotalPages(initialTotalPages)
  }, [initialTotalPages])

  const visiblePages = useMemo(
    () => getVisiblePages(currentPage, totalPages),
    [currentPage, totalPages]
  )

  const { handlePageChange, canGoPrevious, canGoNext } = usePaginationLogic(
    currentPage,
    totalPages,
    setCurrentPage
  )

  return {
    currentPage,
    visiblePages,
    handlePageChange,
    canGoPrevious,
    canGoNext,
  }
}