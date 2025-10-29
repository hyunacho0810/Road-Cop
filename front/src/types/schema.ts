import { z } from "zod"

/**
 * 경찰서 정보 스키마
 * 로그인에 사용하는 유저 정보. 하나의 경찰서가 하나의 유저
 */
export const PoliceStationSchema = z.object({
  id: z.number(),
  station_code: z.string(), // 로그인 ID로 사용할 경찰서 식별코드
  password: z.string(), // 비밀번호
  station_name: z.string(), // 경찰서 이름
  allowed_ip_range: z.string().nullable(), // 로그인 허용 IP 주소 범위
  address: z.string().nullable(), // 경찰서 실제 주소
  boundary_polygon: z.any().nullable(), // 경찰서의 관할구역 경계 (JSON)
  created_at: z.string(), // ISO 8601 timestamp
  updated_at: z.string() // ISO 8601 timestamp
})

export type PoliceStation = z.infer<typeof PoliceStationSchema>

/**
 * CCTV 정보 스키마
 */
export const CCTVSchema = z.object({
  id: z.number(),
  station_fk: z.number().nullable(), // 이 CCTV의 관할 경찰서 FK
  cctv_name: z.string(), // CCTV 이름
  external_kind: z.string(), // 외부제공 기관
  external_key: z.string(), // 외부제공 CCTV ID
  x_coord: z.number(), // X좌표
  y_coord: z.number(), // Y좌표
  address: z.string().nullable() // CCTV 실제 주소
})

export type CCTV = z.infer<typeof CCTVSchema>

/**
 * 비정상주행 타입 정보 스키마
 */
export const ViolationTypeSchema = z.object({
  id: z.number(),
  code: z.string(), // 비정상주행 코드 (NO_TURN_SIGNAL, SOLID_LINE_CHANGE, etc.)
  violation_name: z.string(), // 비정상주행 이름
  description: z.string(), // 비정상주행 설명
  law: z.string().nullable(), // 비정상주행 관계 법령
  fine_amount: z.number(), // 위반 과태료 (단위: 원)
  created_at: z.string() // ISO 8601 timestamp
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
  type_fk: z.number().nullable(), // 비정상주행 타입 FK
  cctv_fk: z.number().nullable(), // CCTV FK
  license_plate: z.string(), // 차량번호
  detected_at: z.string(), // 비정상주행 이벤트 발생 시각
  status: ViolationEventStatus, // 비정상주행 이벤트 처리 상태
  expiration_date: z.string(), // 파일 만료일시
  created_at: z.string(), // ISO 8601 timestamp
  updated_at: z.string() // ISO 8601 timestamp
})

export type ViolationEvent = z.infer<typeof ViolationEventSchema>

/**
 * 관계 데이터를 포함한 비정상주행 이벤트 스키마
 */
export const ViolationEventWithRelationsSchema = ViolationEventSchema.extend({
  violation_type: ViolationTypeSchema.optional(),
  cctv: CCTVSchema.optional(),
  media_files: z.array(z.lazy(() => MediaFileSchema)).optional()
})

export type ViolationEventWithRelations = z.infer<typeof ViolationEventWithRelationsSchema>

/**
 * 파일 타입 enum
 */
export const FileType = z.enum([
  "VIDEO", // 영상
  "IMAGE" // 이미지
])

export type FileTypeType = z.infer<typeof FileType>

/**
 * 비정상주행 관련 영상/이미지 파일 정보 스키마
 */
export const MediaFileSchema = z.object({
  id: z.number(),
  event_fk: z.number().nullable(), // 비정상주행 이벤트 FK
  file_type: FileType, // 파일 타입: 영상 or 이미지
  file_path_s3: z.string(), // S3에 저장된 파일 경로
  file_name: z.string(), // S3에 저장된 파일 이름
  file_size: z.number(), // 파일 크기 (bytes)
  created_at: z.string() // ISO 8601 timestamp
})

export type MediaFile = z.infer<typeof MediaFileSchema>

/**
 * TCS 경찰교통전산을 가정한 차량 정보 스키마
 */
export const CarInfoSchema = z.object({
  id: z.string(), // PK, 차량 번호
  car_type: z.string(), // 차량 종류
  name: z.string(), // 소유자 이름
  address: z.string(), // 소유자 주소
  phone_number: z.number() // 소유자 전화번호
})

export type CarInfo = z.infer<typeof CarInfoSchema>

/**
 * S3에 저장된 비정상주행 이벤트 영상 조회를 위한 QR코드 정보 스키마
 */
export const VideoQRSchema = z.object({
  qr_token: z.string(), // PK, QR코드 접근 권한 확인용 고유 토큰
  qr_url: z.string(), // QR코드를 생성하기 위한 URL
  expires_at: z.string(), // 영상 저장기한 만료일시
  created_at: z.string() // ISO 8601 timestamp
})

export type VideoQR = z.infer<typeof VideoQRSchema>

/**
 * 비정상주행 이벤트를 기반으로 발급되는 고지서 정보 스키마
 */
export const NoticeSchema = z.object({
  id: z.number(),
  event_fk: z.number().nullable(), // 비정상주행 이벤트 FK
  station_fk: z.number().nullable(), // 경찰서 FK
  car_fk: z.string().nullable(), // 차량번호 FK
  qr_fk: z.string().nullable(), // QR코드 고유 토큰 FK
  notice_number: z.string(), // 고지서 번호
  due_date: z.string(), // 과태료 납부 기한
  created_at: z.string(), // ISO 8601 timestamp
  expires_at: z.string() // 이의제기 기한
})

export type Notice = z.infer<typeof NoticeSchema>

/**
 * 관계 데이터를 포함한 고지서 정보 스키마
 */
export const NoticeWithRelationsSchema = NoticeSchema.extend({
  violation_event: ViolationEventSchema.optional(),
  police_station: PoliceStationSchema.optional(),
  car_info: CarInfoSchema.optional(),
  video_qr: VideoQRSchema.optional()
})

export type NoticeWithRelations = z.infer<typeof NoticeWithRelationsSchema>
