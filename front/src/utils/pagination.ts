/**
 * 페이지네이션에서 표시할 페이지 번호 배열을 생성합니다.
 * 최대 5개의 페이지 번호만 표시하고, 나머지는 ellipsis로 표시합니다.
 * 
 * @param currentPage 현재 페이지 번호
 * @param totalPages 전체 페이지 수
 * @param maxVisible 최대 표시할 페이지 번호 개수 (기본값: 5)
 * @returns 페이지 번호와 'ellipsis' 문자열이 포함된 배열
 */
export function getVisiblePages(
    currentPage: number,
    totalPages: number,
    maxVisible: number = 5
  ): (number | 'ellipsis')[] {

      // 전체 페이지가 5개 이하면 모두 표시
    if (totalPages <= maxVisible) {
      return Array.from({ length: totalPages }, (_, i) => i + 1)
    }
  
    const pages: (number | 'ellipsis')[] = []
  
    if (currentPage <= 3) {
      // 앞쪽: 1 2 3 4 5 ... 마지막
      for (let i = 1; i <= maxVisible; i++) {
        pages.push(i)
      }
      pages.push('ellipsis')
      pages.push(totalPages)
    } else if (currentPage >= totalPages - 2) {
      // 뒤쪽: 1 ... 마지막-4 마지막-3 마지막-2 마지막-1 마지막
      pages.push(1)
      pages.push('ellipsis')
      for (let i = totalPages - (maxVisible - 1); i <= totalPages; i++) {
        pages.push(i)
      }
    } else {
      // 중간: 1 ... 현재-1 현재 현재+1 ... 마지막
      pages.push(1)
      pages.push('ellipsis')
      pages.push(currentPage - 1)
      pages.push(currentPage)
      pages.push(currentPage + 1)
      pages.push('ellipsis')
      pages.push(totalPages)
    }
  
    return pages
  }