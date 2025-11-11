import { z } from "zod"

/**
 * 경찰서 정보 스키마
 * 로그인에 사용하는 유저 정보. 하나의 경찰서가 하나의 유저
 */
export const PoliceStationSchema = z.object({
  id: z.number(),
  stationCode: z.string(), // 로그인 ID로 사용할 경찰서 식별코드
  password: z.string(), // 비밀번호
  stationName: z.string(), // 경찰서 이름
  allowedIpRange: z.string().nullable(), // 로그인 허용 IP 주소 범위
  address: z.string().nullable(), // 경찰서 실제 주소
  createdAt: z.string(), // ISO 8601 timestamp
  updatedAt: z.string() // ISO 8601 timestamp
})

export const StationInfo = z.object({
  stationId: z.number(),
  stationName: z.string(),
  address: z.string()
})

export type StationInfo = z.infer<typeof StationInfo>
export type PoliceStation = z.infer<typeof PoliceStationSchema>

/**
 * 비정상주행 타입 정보 스키마
 */

export const ViolationTypeCode = z.object({
  typeCode: z.string(),
  typeName: z.string(),
  count: z.number()
})

export const ViolationType = z.object({
  id: z.number(),
  code: z.string(),
  name: z.string(),
  description: z.string(),
  law: z.string().nullable(),
  fineAmount: z.number()
})

export const TotalViolationType = z.object({
  todayTotal: z.number(),
  todayByType: z.array(ViolationTypeCode)
})

export const ViolationTypeSchema = z.object({
  id: z.number(),
  code: z.string(), // 비정상주행 코드 (NO_TURN_SIGNAL, SOLID_LINE_CHANGE, etc.)
  violationName: z.string(), // 비정상주행 이름
  description: z.string(), // 비정상주행 설명
  law: z.string().nullable(), // 비정상주행 관계 법령
  fineAmount: z.number(), // 위반 과태료 (단위: 원)
  createdAt: z.string() // ISO 8601 timestamp
})

export type ViolationTypeCode = z.infer<typeof ViolationTypeCode>
export type ViolationType = z.infer<typeof ViolationType>
export type TotalViolationType = z.infer<typeof TotalViolationType>
export type ViolationTypeSchema = z.infer<typeof ViolationTypeSchema>

/**
 * 비정상주행 코드 enum
 */
export const ViolationCode = z.enum([
  "SOLID_LINE_CHANGE", // 실선구간 차선변경
  "SIMULTANEOUS_LANE_CHANGE", // 동시 차로변경
  "LANE_CROSSING", // 차선 물기
  "DOUBLE_LANE_CHANGE", // 2개 차로 연속 변경
  "CENTER_LINE", // 중앙선 침범
  "STOP_LINE", // 정지선 침범
  "TAILGATING", // 꼬리물기
])

export type ViolationCodeType = z.infer<typeof ViolationCode>

export const ViolationCodeList = {
  SOLID_LINE_CHANGE: "실선구간 차선변경",
  SIMULTANEOUS_LANE_CHANGE: "동시 차로변경",
  LANE_CROSSING: "차선 물기",
  DOUBLE_LANE_CHANGE: "2개 차로 연속 변경",
  CENTER_LINE:"중앙선 침범",
  STOP_LINE:"정지선 침범",
  TAILGATING:"꼬리물기"
} satisfies Record<ViolationCodeType, string>

/**
 * 비정상주행 이벤트 처리 상태 enum
 */
export const ViolationEventStatus = z.enum([
  "PENDING", // 대기중
  "APPROVED", // 승인됨
  "REJECTED", // 반려됨
  "PROCESSED" // 처리완료
])

export type ViolationEventStatusType = z.infer<typeof ViolationEventStatus>

/**
 * CCTV 정보 스키마
 */
export const CCTVSchema = z.object({
  id: z.number(),
  stationFk: z.number().nullable(), // 이 CCTV의 관할 경찰서 FK
  cctvName: z.string(), // CCTV 이름
  xCoord: z.number(), // X좌표
  yCoord: z.number(), // Y좌표
  externalUrl: z.string(), // 외부제공 CCTV URL
  deviceToken: z.string(), // 현재 활성화된 JWT 토큰
  tokenIssuedAt: z.string(), // 토큰 발급 시각
  lastHeartbeat: z.string(), // 마지막 통신 시각
  isActive: z.boolean() // 디바이스 활성화 상태
})

export const CCTVInfo = z.object({
  id: z.number(),
  stationFk: z.number().nullable(), // 이 CCTV의 관할 경찰서 FK
  name: z.string(), // CCTV 이름
  xCoord: z.number(), // X좌표
  yCoord: z.number(), // Y좌표
  externalUrl: z.string(), // 외부제공 CCTV URL
  total: z.number(), // 총 비정상주행 이벤트 수
  byType: z.array(ViolationType) // 비정상주행 타입 리스트
})

/**
 * CCTV가 감지한 비정상주행 이벤트 스키마
 */
export const ViolationEventSchema = z.object({
  id: z.number(),
  typeFk: z.number().nullable(), // 비정상주행 타입 FK
  cctvFk: z.number().nullable(), // CCTV FK
  licensePlate: z.string(), // 차량번호
  detectedAt: z.string(), // 비정상주행 이벤트 발생 시각
  status: ViolationEventStatus, // 비정상주행 이벤트 처리 상태
  expirationDate: z.string(), // 파일 만료일시
  createdAt: z.string(), // ISO 8601 timestamp
  updatedAt: z.string() // ISO 8601 timestamp
})


export type ViolationEventSchema = z.infer<typeof ViolationEventSchema>


/**
 * 파일 타입 enum
 */
export const FileType = z.enum([
  "VIDEO", // 영상
  "PLATE_IMG", // 차량번호 이미지
  "CAR_IMG", // 차량 이미지
  "SCENE_IMG" // 장면 이미지
])

export type FileTypeType = z.infer<typeof FileType>

/**
 * 비정상주행 관련 영상/이미지 파일 정보 스키마
 */
export const MediaFileSchema = z.object({
  id: z.number(),
  violationFk: z.number().nullable(), // 비정상주행 이벤트 FK
  fileType: FileType, // 파일 타입: VIDEO / PLATE_IMG / CAR_IMG / SCENE_IMG
  filePathS3: z.string(), // S3에 저장된 파일 경로
  fileName: z.string(), // S3에 저장된 파일 이름
  fileSize: z.number(), // 파일 크기 (bytes)
  createdAt: z.string() // ISO 8601 timestamp
})

export type MediaFile = z.infer<typeof MediaFileSchema>

/**
 * TCS 경찰교통전산을 가정한 차량 정보 스키마
 */
export const CarInfoSchema = z.object({
  id: z.string(), // PK, 차량 번호
  carType: z.string(), // 차량 종류
  name: z.string(), // 소유자 이름
  address: z.string(), // 소유자 주소
  phoneNumber: z.string() // 소유자 전화번호
})

export type CarInfo = z.infer<typeof CarInfoSchema>

/**
 * S3에 저장된 비정상주행 이벤트 영상 조회를 위한 QR코드 정보 스키마
 */
export const VideoQRSchema = z.object({
  qrToken: z.string(), // PK, QR코드 접근 권한 확인용 고유 토큰
  qrUrl: z.string(), // QR코드를 생성하기 위한 URL
  expiresAt: z.string(), // 영상 저장기한 만료일시
  createdAt: z.string() // ISO 8601 timestamp
})

export type VideoQR = z.infer<typeof VideoQRSchema>

/**
 * 비정상주행 이벤트를 기반으로 발급되는 고지서 정보 스키마
 */
export const NoticeSchema = z.object({
  id: z.number(),
  violationFk: z.number().nullable(), // 비정상주행 이벤트 FK
  stationFk: z.number().nullable(), // 경찰서 FK
  carFk: z.string().nullable(), // 차량번호 FK
  qrFk: z.string().nullable(), // QR코드 고유 토큰 FK
  noticeNumber: z.string(), // 고지서 번호
  dueDate: z.string(), // 과태료 납부 기한
  createdAt: z.string(), // ISO 8601 timestamp
  expiresAt: z.string() // 이의제기 기한
})

export type Notice = z.infer<typeof NoticeSchema>

/**
 * 관계 데이터를 포함한 고지서 정보 스키마
 */
export const NoticeWithRelationsSchema = NoticeSchema.extend({
  violationEvent: ViolationEventSchema.optional(),
  policeStation: PoliceStationSchema.optional(),
  carInfo: CarInfoSchema.optional(),
  videoQR: VideoQRSchema.optional()
})

export type NoticeWithRelations = z.infer<typeof NoticeWithRelationsSchema>
