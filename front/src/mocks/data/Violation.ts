export interface ViolationEventListDataProps {
  violationEventList: {
    todayTotal: number
    todayByType: {
      typeCode: string
      typeName: string
      count: number
    }[]
  }
}

export const ViolationMockData = {
  station: {
    todayTotal: 672,
    todayByType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 114
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 147
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 73
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 120
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 63
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 95
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 60
      }
    ]
  }
}


export const ViolationListMockData = {
total: 16,
page: 1,
size: 10,
totalPages: 2,
items:[
  {
    violationId: 1,
    noticeNumber: "NT-2025-000000",
    violationCode: "NO_TURN_SIGNAL",
    carNumber: "1234567890",
    violationName: "방향지시등 불이행",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 2,
    noticeNumber: "NT-2025-000000",
    violationCode: "SOLID_LINE_CHANGE",
    carNumber: "1234567890",
    violationName: "실선구간 차선변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 3,
    noticeNumber: "NT-2025-000000",
    violationCode: "LANE_CROSSING",
    carNumber: "1234567890",
    violationName: "차선 물기",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 4,
    noticeNumber: "NT-2025-000000",
    violationCode: "DOUBLE_LANE_CHANGE",
    carNumber: "1234567890",
    violationName: "2개 차로 연속 변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 5,
    noticeNumber: "NT-2025-000000",
    violationCode: "SIMULTANEOUS_LANE_CHANGE",
    carNumber: "1234567890",
    violationName: "동시 차로변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
      },
  {
    violationId: 6,
    noticeNumber: "NT-2025-000000",
    violationCode: "CONGESTED_LANE_CHANGE",
    carNumber: "1234567890",
    violationName: "정체구간 차선변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 7,
    noticeNumber: "NT-2025-000000",
    violationCode: "UNSAFE_DISTANCE_CHANGE",
    carNumber: "1234567890",
    violationName: "안전거리 미확보 차선변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 8,
    noticeNumber: "NT-2025-000000",
    violationCode: "NO_TURN_SIGNAL",
    carNumber: "1234567890",
    violationName: "방향지시등 불이행",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 9,
    noticeNumber: "NT-2025-000000",
    violationCode: "SOLID_LINE_CHANGE",
    carNumber: "1234567890",
    violationName: "실선구간 차선변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 10,
    noticeNumber: "NT-2025-000000",
    violationCode: "LANE_CROSSING",
    carNumber: "1234567890",
    violationName: "차선 물기",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 11,
    noticeNumber: "NT-2025-000000",
    violationCode: "DOUBLE_LANE_CHANGE",
    carNumber: "1234567890",
    violationName: "2개 차로 연속 변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 12,
    noticeNumber: "NT-2025-000000",
    violationCode: "CONGESTED_LANE_CHANGE",
    carNumber: "1234567890",
    violationName: "정체구간 차선변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 13,
    noticeNumber: "NT-2025-000000",
    violationCode: "UNSAFE_DISTANCE_CHANGE",
    carNumber: "1234567890",
    violationName: "안전거리 미확보 차선변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 14,
    noticeNumber: "NT-2025-000000",
    violationCode: "NO_TURN_SIGNAL",
    carNumber: "1234567890",
    violationName: "방향지시등 불이행",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 15,
    noticeNumber: "NT-2025-000000",
    violationCode: "SOLID_LINE_CHANGE",
    carNumber: "1234567890",
    violationName: "실선구간 차선변경",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
  {
    violationId: 16,
    noticeNumber: "NT-2025-000000",
    violationCode: "LANE_CROSSING",
    carNumber: "1234567890",
    violationName: "차선 물기",
    detectedAt: "2025-11-06T05:15:13.040Z",
  },
]}