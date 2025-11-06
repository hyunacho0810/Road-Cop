export interface CCTVListDataProps {
  cctvList: {
    id: number
    stationFk: number
    cctvName: string
    externalKind: string
    externalKey: string
    xCoord: number
    yCoord: number
    address: string
    totalcount: number
  }[]
}

export const CCTVMockData = [
  {
    id: 1,
    stationFk: 3,
    cctvName: "경동시장R",
    externalKind: "Seoul",
    externalKey: "L010353",
    xCoord: 127.03847,
    yCoord: 37.57803,
    address: "동대문구 약령시로 21길 29",
    totalcount: 156,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 25
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 32
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 18
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 28
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 15
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 22
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 16
      }
    ]
  },
  {
    id: 2,
    stationFk: 3,
    cctvName: "고려대역",
    externalKind: "Seoul",
    externalKey: "L010024",
    xCoord: 127.03619,
    yCoord: 37.58991,
    address: "동대문구 약령시로 21길 29",
    totalcount: 20,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 4
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 5
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 2
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 3
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 2
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 3
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 1
      }
    ]
  },
  {
    id: 3,
    stationFk: 3,
    cctvName: "떡전교",
    externalKind: "Seoul",
    externalKey: "L010086",
    xCoord: 127.05176,
    yCoord: 37.5857,
    address: "동대문구 약령시로 21길 29",
    totalcount: 5,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 1
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 1
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 0
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 1
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 1
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 1
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 0
      }
    ]
  },
  {
    id: 4,
    stationFk: 3,
    cctvName: "배봉초교",
    externalKind: "Seoul",
    externalKey: "L010108",
    xCoord: 127.06861,
    yCoord: 37.57882,
    address: "동대문구 약령시로 21길 29",
    totalcount: 10,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 2
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 2
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 1
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 2
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 1
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 1
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 1
      }
    ]
  },
  {
    id: 5,
    stationFk: 3,
    cctvName: "시립동부병원",
    externalKind: "Seoul",
    externalKey: "L010168",
    xCoord: 127.03056,
    yCoord: 37.57379,
    address: "동대문구 약령시로 21길 29",
    totalcount: 13,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 2
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 3
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 1
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 2
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 2
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 2
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 1
      }
    ]
  },
  {
    id: 6,
    stationFk: 3,
    cctvName: "신설로터리",
    externalKind: "Seoul",
    externalKey: "L010178",
    xCoord: 127.0236,
    yCoord: 37.57557,
    address: "동대문구 약령시로 21길 29",
    totalcount: 23,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 4
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 5
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 2
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 4
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 2
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 4
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 2
      }
    ]
  },
  {
    id: 7,
    stationFk: 3,
    cctvName: "안암오거리",
    externalKind: "Seoul",
    externalKey: "L010187",
    xCoord: 127.02972,
    yCoord: 37.58266,
    address: "동대문구 약령시로 21길 29",
    totalcount: 89,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 15
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 20
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 10
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 16
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 8
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 12
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 8
      }
    ]
  },
  {
    id: 8,
    stationFk: 3,
    cctvName: "장안R",
    externalKind: "Seoul",
    externalKey: "L010272",
    xCoord: 127.07193,
    yCoord: 37.5725,
    address: "동대문구 약령시로 21길 29",
    totalcount: 99,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 17
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 22
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 11
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 18
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 9
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 13
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 9
      }
    ]
  },
  {
    id: 9,
    stationFk: 3,
    cctvName: "전농",
    externalKind: "Seoul",
    externalKey: "L010277",
    xCoord: 127.05787,
    yCoord: 37.57775,
    address: "동대문구 약령시로 21길 29",
    totalcount: 34,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 6
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 8
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 4
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 6
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 3
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 5
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 2
      }
    ]
  },
  {
    id: 10,
    stationFk: 3,
    cctvName: "중랑교",
    externalKind: "Seoul",
    externalKey: "L010286",
    xCoord: 127.06956,
    yCoord: 37.59211,
    address: "동대문구 약령시로 21길 29",
    totalcount: 23,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 4
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 5
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 2
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 4
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 2
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 4
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 2
      }
    ]
  },
  {
    id: 11,
    stationFk: 3,
    cctvName: "청계8가",
    externalKind: "Seoul",
    externalKey: "L010299",
    xCoord: 127.02354,
    yCoord: 37.57205,
    address: "동대문구 약령시로 21길 29",
    totalcount: 12,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 2
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 3
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 1
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 2
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 1
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 2
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 1
      }
    ]
  },
  {
    id: 12,
    stationFk: 3,
    cctvName: "청량리",
    externalKind: "Seoul",
    externalKey: "L010304",
    xCoord: 127.046,
    yCoord: 37.58,
    address: "동대문구 약령시로 21길 29",
    totalcount: 65,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 11
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 14
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 7
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 12
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 6
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 9
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 6
      }
    ]
  },
  {
    id: 13,
    stationFk: 3,
    cctvName: "태양아파트",
    externalKind: "Seoul",
    externalKey: "L010311",
    xCoord: 127.04411,
    yCoord: 37.57223,
    address: "동대문구 약령시로 21길 29",
    totalcount: 45,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 8
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 10
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 5
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 8
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 4
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 6
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 4
      }
    ]
  },
  {
    id: 14,
    stationFk: 3,
    cctvName: "회기역",
    externalKind: "Seoul",
    externalKey: "L010337",
    xCoord: 127.05591,
    yCoord: 37.59022,
    address: "동대문구 약령시로 21길 29",
    totalcount: 78,
    byType: [
      {
        typeCode: "NO_TURN_SIGNAL",
        typeName: "방향지시등 불이행",
        count: 13
      },
      {
        typeCode: "SOLID_LINE_CHANGE",
        typeName: "실선구간 차선변경",
        count: 17
      },
      {
        typeCode: "SIMULTANEOUS_LANE_CHANGE",
        typeName: "동시 차로변경",
        count: 9
      },
      {
        typeCode: "LANE_CROSSING",
        typeName: "차선 물기",
        count: 14
      },
      {
        typeCode: "DOUBLE_LANE_CHANGE",
        typeName: "2개 차로 연속 변경",
        count: 7
      },
      {
        typeCode: "CONGESTED_LANE_CHANGE",
        typeName: "정체구간 차선변경",
        count: 11
      },
      {
        typeCode: "UNSAFE_DISTANCE_CHANGE",
        typeName: "안전거리 미확보 차선변경",
        count: 7
      }
    ]
  }
]
