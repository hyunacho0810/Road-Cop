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
  password: z.string(),
})

export type LoginRequestDTO = z.infer<typeof LoginRequestDTO>


/**
 * CCTV 정보 DTO
 */


/**
 * 비정상주행 타입 정보 DTO
 */

//
export const ViolationListRequestDTO = z.object({
  cctvId: z.number(),
  page: z.number(),
  size: z.number(),
})


export const ViolationListResponseDTO = z.object({
  items: z.array(z.object({
    violationId: z.number(),
    violationCode: z.string(),
    carNumber: z.string(),
    violationName: z.string(),
    detectedAt: z.string(),
  })),
  total: z.number(),
  page: z.number(),
  size: z.number(),
  totalPages: z.number(),
})

export const ViolationDetailRequestDTO = z.object({
  cctvId: z.number(),
  violationId: z.number(),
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
    carImage: z.string(),
  }),
})

export type ViolationListRequestDTO = z.infer<typeof ViolationListRequestDTO>
export type ViolationListResponseDTO = z.infer<typeof ViolationListResponseDTO>
export type ViolationDetailRequestDTO = z.infer<typeof ViolationDetailRequestDTO>
export type ViolationDetailResponseDTO = z.infer<typeof ViolationDetailResponseDTO>

/**
 * CCTV가 감지한 비정상주행 이벤트 DTO
 */

/**
 * 관계 데이터를 포함한 비정상주행 이벤트 DTO
 */



/**
 * 비정상주행 관련 영상/이미지 파일 정보 DTO
 */


/**
 * TCS 경찰교통전산을 가정한 차량 정보 DTO
 */


/**
 * S3에 저장된 비정상주행 이벤트 영상 조회를 위한 QR코드 정보 DTO
 */


/**
 * 비정상주행 이벤트를 기반으로 발급되는 고지서 정보 DTO
 */

export const NoticeDetailRequestDTO = z.object({
  noticeNumber : z.string(),
})

export const NoticeDetailResponseDTO = z.object({
  detactedAt: z.string(),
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
    video: z.string(),
  }),
  noticeId: z.number(),
  noticeNumber: z.string(),
  qrUrl: z.string(),
  status: z.string(),
  violationId: z.number(),
  violationType: z.string(),
})



export type NoticeDetailRequestDTO = z.infer<typeof NoticeDetailRequestDTO>
export type NoticeDetailResponseDTO = z.infer<typeof NoticeDetailResponseDTO>

/**
 * 관계 데이터를 포함한 고지서 정보 DTO
 */
