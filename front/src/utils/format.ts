/**
 * 날짜 포맷팅 함수
 * ISO 8601 형식의 날짜 문자열을 "2025년 01월 01일 12시 00분 00초" 형식으로 변환
 * 
 * @param dateString ISO 8601 형식의 날짜 문자열 (예: "2025-11-06T05:15:13.040Z")
 * @returns 포맷팅된 날짜 문자열 (예: "2025년 11월 06일 05시 15분 13초")
 */
export const formatDateTime = (dateString: string): string => {
  const date = new Date(dateString)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  
  return `${year}년 ${month}월 ${day}일 ${hours}시 ${minutes}분 ${seconds}초`
}


  // 날짜/시간 포맷팅
  export const formatCurrentDateTime = (date: Date) => {
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    const seconds = String(date.getSeconds()).padStart(2, '0')
    
    const weekdays = ['일', '월', '화', '수', '목', '금', '토']
    const weekday = weekdays[date.getDay()]
    
    return `${year}-${month}-${day} (${weekday}) ${hours}:${minutes}:${seconds}`
  }

/**
 * 날짜 포매팅 함수
 * ISO 8601 형식의 날짜 문자열을 "13:00:00" 형식으로 변환
 */
export const formatTime = (dateString: string): string => {
  const date = new Date(dateString)
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  return `${hours}:${minutes}:${seconds}`
}

/**
 * 과태료 포맷팅 함수
 * 숫자를 한국어 형식의 통화 문자열로 변환
 * 
 * @param amount 과태료 금액 (단위: 원)
 * @returns 포맷팅된 금액 문자열 (예: "30,000원")
 */
export const formatFineAmount = (amount: number): string => {
  return `${amount.toLocaleString('ko-KR')}원`
}

