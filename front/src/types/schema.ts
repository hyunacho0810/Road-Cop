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
  boundaryPolygon: z.any().nullable(), // 경찰서의 관할구역 경계 (JSON)
  createdAt: z.string(), // ISO 8601 timestamp
  updatedAt: z.string() // ISO 8601 timestamp
})

export type PoliceStation = z.infer<typeof PoliceStationSchema>

/**
 * CCTV 정보 스키마
 */
export const CCTVSchema = z.object({
  id: z.number(),
  stationFk: z.number().nullable(), // 이 CCTV의 관할 경찰서 FK
  cctvName: z.string(), // CCTV 이름
  externalKind: z.string(), // 외부제공 기관
  externalKey: z.string(), // 외부제공 CCTV ID
  xCoord: z.number(), // X좌표
  yCoord: z.number(), // Y좌표
  address: z.string().nullable(), // CCTV 실제 주소
  deviceToken: z.string().nullable(), // 엣지 디바이스 통신 인증용 JWT 토큰
  tokenIssuedAt: z.string().nullable(), // 토큰 발급 시각
  lastHeartbeat: z.string().nullable(), // 마지막 통신 시각
  isActive: z.boolean() // 디바이스 활성화 상태
})

export type CCTV = z.infer<typeof CCTVSchema>

/**
 * 비정상주행 타입 정보 스키마
 */
export const ViolationTypeSchema = z.object({
  id: z.number(),
  code: z.string(), // 비정상주행 코드 (NO_TURN_SIGNAL, SOLID_LINE_CHANGE, etc.)
  violationName: z.string(), // 비정상주행 이름
  description: z.string(), // 비정상주행 설명
  law: z.string().nullable(), // 비정상주행 관계 법령
  fineAmount: z.number(), // 위반 과태료 (단위: 원)
  createdAt: z.string() // ISO 8601 timestamp
})

export type ViolationType = z.infer<typeof ViolationTypeSchema>

/**
 * 비정상주행 코드 enum
 */
export const ViolationCode = z.enum([
  "NO_TURN_SIGNAL", // 방향지시등 불이행
  "SOLID_LINE_CHANGE", // 실선구간 차선변경
  "SIMULTANEOUS_LANE_CHANGE", // 동시 차로변경
  "LANE_CROSSING", // 차선 물기
  "DOUBLE_LANE_CHANGE", // 2개 차로 연속 변경
  "CONGESTED_LANE_CHANGE", // 정체구간 차선변경
  "UNSAFE_DISTANCE_CHANGE" // 안전거리 미확보 차선변경
])

export type ViolationCodeType = z.infer<typeof ViolationCode>

export const ViolationCodeList = {
  NO_TURN_SIGNAL: "방향지시등 불이행",
  SOLID_LINE_CHANGE: "실선구간 차선변경",
  SIMULTANEOUS_LANE_CHANGE: "동시 차로변경",
  LANE_CROSSING: "차선 물기",
  DOUBLE_LANE_CHANGE: "2개 차로 연속 변경",
  CONGESTED_LANE_CHANGE: "정체구간 차선변경",
  UNSAFE_DISTANCE_CHANGE: "안전거리 미확보 차선변경"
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

export type ViolationEvent = z.infer<typeof ViolationEventSchema>

/**
 * 관계 데이터를 포함한 비정상주행 이벤트 스키마
 */
export const ViolationEventWithRelationsSchema = ViolationEventSchema.extend({
  violationType: ViolationTypeSchema.optional(),
  cctv: CCTVSchema.optional(),
  mediaFiles: z.array(z.lazy(() => MediaFileSchema)).optional()
})

export type ViolationEventWithRelations = z.infer<typeof ViolationEventWithRelationsSchema>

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
 