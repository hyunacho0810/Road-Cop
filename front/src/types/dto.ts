import { CCTVInfo, StationInfo, TotalViolationType, ViolationType, ViolationTypeCode } from "./schema"

/**
 * 경찰서 정보 DTO
 * 로그인에 사용하는 유저 정보. 하나의 경찰서가 하나의 유저
 * {
    "stationCode": "RC-1234567-ABC123",
    "password": "securePassword123!"
  }

 */
export interface LoginRequestDTO {
  stationCode: string
  password: string
}

export interface LoginResponseDTO {
  accessToken: string
  refreshToken: string
  station: StationInfo
}



/**
 * 비정상주행 타입 정보 DTO
 */

export interface ViolationListRequestDTO {
  cctvId: number
  page: number
  size: number
}


export interface ViolationEvent {
  violationId: number,
  violationCode: string,
  carNumber: string,
  violationName: string,
  detectedAt: string,
  noticeNumber: string | null
}

export interface ViolationListResponseDTO {
  cctvName:string
  items: ViolationEvent[]
  total: number
  page: number
  size: number
  totalPages: number
}

export interface ViolationDetailRequestDTO {
  violationId: number
}

export interface ViolationDetailResponseDTO {
  noticeNumber: string,
  code: string,
  carNumber: string,
  violationName: string,
  detectedAt: string,
  law: string | null,
  mediaFiles: {
    SCENE_IMG: string,
    PLATE_IMG: string,
    CAR_IMG: string
  }
}


/**
 * CCTV 정보 DTO
 */

export interface CCTVInfo {
  id: number,
  name: string,
  xCoord: number,
  yCoord: number,
  externalUrl: string,
  total: number,
  byType: ViolationTypeCode[],
  isActive?: boolean // 디바이스 활성화 상태
}


/**
 * 대시보드 정보 DTO
 */
export interface DashboardResponseDTO {
  cctvList: CCTVInfo[],
  typeList: ViolationType[],
  status: TotalViolationType
}

/**
 * S3에 저장된 비정상주행 이벤트 영상 조회를 위한 QR코드 정보 DTO
 */
export interface VideoQRNoticeRequestDTO {
  noticeId: string,
  qrToken: string
}

export interface VideoQRNoticeResponseDTO {
  noticeNumber: string,
  videoUrl: string,
  expiresAt: string
}


/**
 * 비정상주행 이벤트를 기반으로 발급되는 고지서 정보 DTO
 */

export interface NoticeDetailRequestDTO {
  noticeNumber: string
}

export interface NoticeDetailResponseDTO {
  detectedAt: string,
  dueDate: string,
  fineAmount: number,
  licensePlate: string,
  name: string,
  address: string,
  phoneNumber: string,
  law: string,
  mediaFiles: {
    CAR_IMG: string,
    PLATE_IMG: string,
    SCENE_IMG: string,
    VIDEO: string
    },
  noticeId: number,
  noticeNumber: string,
  status: string,
  violationId: number,
  violationType: string
}


/**
 * 영상 QR 정보 DTO
 */

export interface VideoQRRequestDTO {
  noticeId: number,
  qrToken: string
}

export interface VideoQRResponseDTO {
  noticeNumber: string,
  videoUrl: string,
  dueDate: string
}

/** 
 * WebSocket 정보 DTO
 */
export interface DashboardSocketData {
  todayTotal: number // 경찰서 전체 이벤트 수
  todayByType: {
    typeCode: string
    typeName: string
    count: number
  }
  updatedCctv: {
    id: number
    total: number
    byType: {
      typeCode: string
      typeName: string
      count: number
    }
  }
}