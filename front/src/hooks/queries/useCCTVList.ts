import { getDashboardData } from "@/api/dashboard"
import { useQuery } from "@tanstack/react-query"

export function useCCTVList() {
  return useQuery({
    queryKey: ["cctvList"],
    queryFn: getDashboardData,
    select: (data) => data?.cctvList ?? [] //  cctvList만 추출
  })
}
