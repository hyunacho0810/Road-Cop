import { z } from "zod"

/**
 * 경찰서 정보 DTO
 * 로그인에 사용하는 유저 정보. 하나의 경찰서가 하나의 유저
 * {
    "stationCode": "RC-1234567-ABC123",
    "password": "securePassword123!"
  }

 */
export const LoginRequestDTO = z.object({
  stationCode: z.string(),
  password: z.string()
})

const StationInfoDTO = z.object({
  stationName: z.string(),
  address: z.string().nullable().optional()
})

export const LoginResponseDTO = z.object({
  accessToken: z.string(),
  refreshToken: z.string(),
  station: StationInfoDTO
})


const StationInfoDTO = z.object({
  stationName: z.string(),
  address: z.string().nullable().optional(),
})

export const LoginResponseDTO = z.object({
  accessToken: z.string(),
  refreshToken: z.string(),
  station: StationInfoDTO,
})


export type LoginRequestDTO = z.infer<typeof LoginRequestDTO>
export type LoginResponseDTO = z.infer<typeof LoginResponseDTO>

/**
 * 비정상주행 타입 정보 DTO
 */

const ViolationTypeCode = z.object({
  typeCode: z.string(),
  typeName: z.string(),
  count: z.number()
})

const ViolationType = z.object({
  id: z.number(),
  code: z.string(),
  name: z.string(),
  description: z.string(),
  law: z.string().nullable(),
  fineAmount: z.number()
})

const totalViolationType = z.object({
  todayTotal: z.number(),
  todayByType: z.array(ViolationTypeCode)
})

export const ViolationListRequestDTO = z.object({
  cctvId: z.number(),
  page: z.number(),
  size: z.number()
})

export const ViolationListResponseDTO = z.object({
  items: z.array(
    z.object({
      violationId: z.number(),
      violationCode: z.string(),
      carNumber: z.string(),
      violationName: z.string(),
      detectedAt: z.string()
    })
  ),
  total: z.number(),
  page: z.number(),
  size: z.number(),
  totalPages: z.number()
})

export const ViolationDetailRequestDTO = z.object({
  cctvId: z.number(),
  violationId: z.number()
})

export const ViolationDetailResponseDTO = z.object({
  noticeNumber: z.string(),
  code: z.string(),
  carNumber: z.string(),
  violationName: z.string(),
  detectedAt: z.string(),
  law: z.string().nullable(),
  mediaFiles: z.object({
    sceneImage: z.string(),
    plateImage: z.string(),
    carImage: z.string()
  })
})

export type ViolationListRequestDTO = z.infer<typeof ViolationListRequestDTO>
export type ViolationListResponseDTO = z.infer<typeof ViolationListResponseDTO>
export type ViolationDetailRequestDTO = z.infer<typeof ViolationDetailRequestDTO>
export type ViolationDetailResponseDTO = z.infer<typeof ViolationDetailResponseDTO>

/**
 * CCTV 정보 DTO
 */

const CCTVInfo = z.object({
  id: z.number(),
  name: z.string(),
  xCoord: z.number(),
  yCoord: z.number(),
  externalUrl: z.string(),
  total: z.number(),
  byType: z.array(ViolationTypeCode)
})

/**
 * 대시보드 정보 DTO
 */
export const DashboardResponseDTO = z.object({
  cctvList: z.array(CCTVInfo),
  typeList: z.array(ViolationType),
  status: totalViolationType
})

export type DashboardResponseDTO = z.infer<typeof DashboardResponseDTO>
/**
 * S3에 저장된 비정상주행 이벤트 영상 조회를 위한 QR코드 정보 DTO
 */
export const VideoQRNoticeRequestDTO = z.object({
  noticeId: z.string(),
  qrToken: z.string()
})

export const VideoQRNoticeResponseDTO = z.object({
  noticeNumber: z.string(),
  videoUrl: z.string(),
  expiresAt: z.string()
})

export type VideoQRNoticeRequestDTO = z.infer<typeof VideoQRNoticeRequestDTO>
export type VideoQRNoticeResponseDTO = z.infer<typeof VideoQRNoticeResponseDTO>

/**
 * 비정상주행 이벤트를 기반으로 발급되는 고지서 정보 DTO
 */

export const NoticeDetailRequestDTO = z.object({
  noticeNumber: z.string()
})

export const NoticeDetailResponseDTO = z.object({
  detectedAt: z.string(),
  dueDate: z.string(),
  fineAmount: z.number(),
  licensePlate: z.string(),
  name: z.string(),
  address: z.string(),
  phoneNumber: z.string(),
  law: z.string(),
  mediaFiles: z.object({
    car: z.string(),
    plate: z.string(),
    scene: z.string(),
    video: z.string()
  }),
  noticeId: z.number(),
  noticeNumber: z.string(),
  status: z.string(),
  violationId: z.number(),
  violationType: z.string()
})

export type NoticeDetailRequestDTO = z.infer<typeof NoticeDetailRequestDTO>
export type NoticeDetailResponseDTO = z.infer<typeof NoticeDetailResponseDTO>
