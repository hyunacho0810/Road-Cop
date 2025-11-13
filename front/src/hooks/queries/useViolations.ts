import { useQuery } from "@tanstack/react-query"
import { getViolationDetail, getViolations } from "@/api/violations"
import { ViolationDetailRequestDTO, ViolationListRequestDTO } from "@/types/dto"

// 비정상 주행 이벤트 목록 조회
export const useViolations = (request: ViolationListRequestDTO) =>
  useQuery({
    queryKey: ["violations", request],
    queryFn: () => getViolations(request), 
  })

// 비정상 주행 이벤트 목록 상세 조회
export const useViolationDetail = (request: ViolationDetailRequestDTO) =>
  useQuery({
    queryKey: ["violationDetail", request],
    queryFn: () => getViolationDetail(request),
  })