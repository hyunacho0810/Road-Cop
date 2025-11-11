import { create } from "zustand"
import { DashboardSocketData } from "@/types/dto"
import { dev } from "@/lib/dev"

interface AggregatedViolationByType {
  typeName: string
  count: number
}

interface AggregatedCctvStatus {
  total: number
  byType: Record<string, AggregatedViolationByType>
}

interface DashboardSocketState {
  todayTotal: number
  todayByType: Record<string, AggregatedViolationByType>
  cctvStatus: Record<number, AggregatedCctvStatus>
  connect: (stationId: string) => void
  updateFromSocket: (data: DashboardSocketData) => void
}

export const useDashboardSocketStore = create<DashboardSocketState>((set, get) => ({
  todayTotal: 0,
  todayByType: {},
  cctvStatus: {},

  connect: (stationId: string) => {
    dev.log('stationID 정보:', stationId)
    const socket = new WebSocket(`${import.meta.env.VITE_SOCKET_BASE_URL}/ws/${stationId}`)
    dev.log('socket 정보:', socket)
    socket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data)

        if (message?.type === "update" && message.payload) {
          get().updateFromSocket(message.payload as DashboardSocketData)
        }
      } catch (error) {
        dev.log("Failed to parse dashboard socket message", error)
      }
    }

    socket.onerror = (error) => {
      dev.log("Dashboard socket error", error)
    }
  },

  updateFromSocket: (payload: DashboardSocketData) =>
    set((state) => {
      const nextTodayByType = {
        ...state.todayByType,
        [payload.todayByType.typeCode]: {
          typeName: payload.todayByType.typeName,
          count: payload.todayByType.count
        }
      }

      const previousCctvByType = state.cctvStatus[payload.updatedCctv.id]?.byType ?? {}
      const nextCctvByType = {
        ...previousCctvByType,
        [payload.updatedCctv.byType.typeCode]: {
          typeName: payload.updatedCctv.byType.typeName,
          count: payload.updatedCctv.byType.count
        }
      }

      return {
        todayTotal: payload.todayTotal,
        todayByType: nextTodayByType,
        cctvStatus: {
          ...state.cctvStatus,
          [payload.updatedCctv.id]: {
            total: payload.updatedCctv.total,
            byType: nextCctvByType
          }
        }
      }
    })
}))

