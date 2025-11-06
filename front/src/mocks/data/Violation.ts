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