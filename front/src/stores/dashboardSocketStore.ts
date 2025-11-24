import { create } from "zustand"
import { Socket } from "socket.io-client"
import { DashboardSocketData } from "@/types/dto"
import { dev } from "@/lib/dev"
import { createSocket } from "@/lib/socket"

/**
 * 위반 유형별 집계
 */
interface AggregatedViolationByType {
  typeName: string
  count: number
}

/**
 * CCTV 상태 집계
 */
interface AggregatedCctvStatus {
  total: number
  byType: Record<string, AggregatedViolationByType>
}

/**
 * 대시보드 소켓 상태
 */
interface DashboardSocketState {
  todayTotal: number
  todayByType: Record<string, AggregatedViolationByType>
  cctvStatus: Record<number, AggregatedCctvStatus>
  socket: Socket | null
  isConnected: boolean
  stationId: string | null
  connect: (stationId: string) => void
  disconnect: () => void
  updateFromSocket: (data: DashboardSocketData) => void
}


export const useDashboardSocketStore = create<DashboardSocketState>((set, get) => {
  /**
   * 대시보드 소켓 연결
   */
  const connectSocket = (stationId: string) => {
    const currentSocket = get().socket
    if (currentSocket?.connected) {
      console.log("Socket already connected")
      return
    }

    // 기존 소켓이 있으면 연결 해제
    if (currentSocket) {
      currentSocket.removeAllListeners()
      currentSocket.disconnect()
    }

    try {
      const socket = createSocket({ stationId })

      socket.on('connect', () => {
        set({ isConnected: true, socket, stationId })
      })

      socket.on('disconnect', () => {
        set({ isConnected: false })
      })

      socket.on('connect_error', () => {
        set({ isConnected: false })
      })

      // 대시보드 업데이트 이벤트 리스너
      socket.on('update', (data: unknown) => {
        try {
          console.log("Socket.IO message received:", data)
          
          // 메시지 형식에 따라 처리
          if (data && typeof data === "object") {
            if ("type" in data && data.type === "update" && "payload" in data) {
              // { type: "update", payload: {...} } 형식
              get().updateFromSocket(data.payload as DashboardSocketData)
            } else if ("todayTotal" in data) {
              // 직접 DashboardSocketData 형식
              get().updateFromSocket(data as DashboardSocketData)
            } else {
              console.log("Unknown message format:", data)
            }
          }
        } catch (error) {
          dev.error("Failed to parse dashboard socket message", error)
        }
      })

      set({ socket })
    } catch (error) {
      dev.error("Failed to create Socket.IO:", error)
      set({ isConnected: false, socket: null })
    }
  }

  return {
    todayTotal: 0,
    todayByType: {},
    cctvStatus: {},
    socket: null,
    isConnected: false,
    stationId: null,

    /**
     * 대시보드 소켓 연결
     */
    connect: (stationId: string) => {
      connectSocket(stationId)
    },

    /**
     * 대시보드 소켓 연결 해제
     */
    disconnect: () => {
      const socket = get().socket
      if (socket) {
        socket.removeAllListeners()
        socket.disconnect()
      }
      set({ socket: null, isConnected: false, stationId: null })
    },

    /**
     * 대시보드 소켓 데이터 업데이트
     */
    updateFromSocket: (payload: DashboardSocketData) => {
      console.log("Updating from socket:", payload)
      set((state) => {
        const nextTodayByType = {
          ...state.todayByType,
          [payload.todayByType.typeCode]: {
            typeName: payload.todayByType.typeName,
            count: payload.todayByType.count,
          },
        }

        const previousCctvByType = state.cctvStatus[payload.updatedCctv.id]?.byType ?? {}
        const nextCctvByType = {
          ...previousCctvByType,
          [payload.updatedCctv.byType.typeCode]: {
            typeName: payload.updatedCctv.byType.typeName,
            count: payload.updatedCctv.byType.count,
          },
        }

        return {
          todayTotal: payload.todayTotal,
          todayByType: nextTodayByType,
          cctvStatus: {
            ...state.cctvStatus,
            [payload.updatedCctv.id]: {
              total: payload.updatedCctv.total,
              byType: nextCctvByType,
            },
          },
        }
      })
    },
  }
})

