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
  socket: WebSocket | null
  isConnected: boolean
  stationId: string | null
  connect: (stationId: string) => void
  disconnect: () => void
  updateFromSocket: (data: DashboardSocketData) => void
}

const RECONNECT_DELAY = 3000
const MAX_RECONNECT_ATTEMPTS = 5

export const useDashboardSocketStore = create<DashboardSocketState>((set, get) => {
  let reconnectAttempts = 0
  let reconnectTimeoutId: ReturnType<typeof setTimeout> | null = null

  const connectWebSocket = (stationId: string) => {
    const currentSocket = get().socket
    if (currentSocket && currentSocket.readyState === WebSocket.OPEN) {
      dev.log("WebSocket already connected")
      return
    }

    if (currentSocket) {
      currentSocket.close()
    }

    const wsUrl = `${import.meta.env.VITE_SOCKET_BASE_URL}/ws/${stationId}`
    dev.log("Connecting to WebSocket:", wsUrl)

    try {
      const socket = new WebSocket(wsUrl)

      socket.onopen = () => {
        dev.log("WebSocket connected successfully")
        reconnectAttempts = 0
        set({ isConnected: true, socket, stationId })
      }

      socket.onmessage = (event) => {
        try {
          dev.log("WebSocket message received:", event.data)
          
          let message: unknown
          if (typeof event.data === "string") {
            message = JSON.parse(event.data)
          } else {
            message = event.data
          }

          // 메시지 형식에 따라 처리
          if (message && typeof message === "object") {
            if ("type" in message && message.type === "update" && "payload" in message) {
              // { type: "update", payload: {...} } 형식
              get().updateFromSocket(message.payload as DashboardSocketData)
            } else if ("todayTotal" in message) {
              // 직접 DashboardSocketData 형식
              get().updateFromSocket(message as DashboardSocketData)
            } else {
              dev.log("Unknown message format:", message)
            }
          }
        } catch (error) {
          dev.error("Failed to parse dashboard socket message", error)
        }
      }

      socket.onerror = (error) => {
        dev.error("WebSocket error:", error)
        set({ isConnected: false })
      }

      socket.onclose = (event) => {
        dev.log("WebSocket closed:", event.code, event.reason)
        set({ isConnected: false, socket: null })

        // 정상 종료가 아니고 재연결 시도 횟수가 최대 횟수보다 적으면 재연결
        if (
          event.code !== 1000 &&
          reconnectAttempts < MAX_RECONNECT_ATTEMPTS &&
          get().stationId
        ) {
          reconnectAttempts++
          dev.log(`Attempting to reconnect (${reconnectAttempts}/${MAX_RECONNECT_ATTEMPTS})...`)
          
          reconnectTimeoutId = setTimeout(() => {
            connectWebSocket(get().stationId!)
          }, RECONNECT_DELAY)
        } else if (reconnectAttempts >= MAX_RECONNECT_ATTEMPTS) {
          dev.error("Max reconnection attempts reached")
        }
      }

      set({ socket })
    } catch (error) {
      dev.error("Failed to create WebSocket:", error)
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

    connect: (stationId: string) => {
      if (reconnectTimeoutId) {
        clearTimeout(reconnectTimeoutId)
        reconnectTimeoutId = null
      }
      reconnectAttempts = 0
      connectWebSocket(stationId)
    },

    disconnect: () => {
      if (reconnectTimeoutId) {
        clearTimeout(reconnectTimeoutId)
        reconnectTimeoutId = null
      }
      const socket = get().socket
      if (socket) {
        socket.close(1000, "Manual disconnect")
      }
      set({ socket: null, isConnected: false, stationId: null })
    },

    updateFromSocket: (payload: DashboardSocketData) => {
      dev.log("Updating from socket:", payload)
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

