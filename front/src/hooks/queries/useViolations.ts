import { useQuery } from "@tanstack/react-query"
import { getViolations } from "@/api/violations"
import { ViolationListRequestDTO } from "@/types/dto"

export const useViolations = (request: ViolationListRequestDTO) =>
  useQuery({
    queryKey: ["violations", request],
    queryFn: () => getViolations(request), 
    refetchOnWindowFocus: true,
  })
