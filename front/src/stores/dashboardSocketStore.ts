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
    // console.log("[DashboardSocket] connectSocket called with stationId:", stationId)
    dev.log("[DashboardSocket] connectSocket called with stationId:", stationId)
    
    const currentSocket = get().socket
    const currentState = get()
    
    // console.log("[DashboardSocket] Current socket state:", {
    //   hasSocket: !!currentSocket,
    //   isConnected: currentState.isConnected,
    //   socketId: currentSocket?.id,
    //   currentStationId: currentState.stationId
    // })
    dev.log("[DashboardSocket] Current socket state:", {
      hasSocket: !!currentSocket,
      isConnected: currentState.isConnected,
      socketId: currentSocket?.id,
      currentStationId: currentState.stationId
    })
    
    if (currentSocket?.connected) {
      // console.log("[DashboardSocket] Socket already connected, skipping")
      dev.log("[DashboardSocket] Socket already connected, skipping")
      return
    }

    // 기존 소켓이 있으면 연결 해제
    if (currentSocket) {
      // console.log("[DashboardSocket] Cleaning up existing socket")
      dev.log("[DashboardSocket] Cleaning up existing socket")
      currentSocket.removeAllListeners()
      currentSocket.disconnect()
    }

    try {
      // console.log("[DashboardSocket] Creating new socket with stationId:", stationId)
      dev.log("[DashboardSocket] Creating new socket with stationId:", stationId)
      
      const socket = createSocket({ stationId })
      
      // console.log("[DashboardSocket] Socket instance created:", {
      //   id: socket.id,
      //   connected: socket.connected,
      //   disconnected: socket.disconnected
      // })
      dev.log("[DashboardSocket] Socket instance created:", {
        id: socket.id,
        connected: socket.connected,
        disconnected: socket.disconnected
      })

      socket.on('connect', () => {
        // console.log("[DashboardSocket] Socket connected successfully:", {
        //   socketId: socket.id,
        //   stationId: stationId,
        //   transport: socket.io.engine.transport.name
        // })
        dev.log("[DashboardSocket] Socket connected successfully:", {
          socketId: socket.id,
          stationId: stationId,
          transport: socket.io.engine.transport.name
        })
        set({ isConnected: true, socket, stationId })
      })

      socket.on('disconnect', (reason) => {
        // console.log("[DashboardSocket] Socket disconnected:", {
        //   reason: reason,
        //   stationId: stationId,
        //   socketId: socket.id
        // })
        dev.log("[DashboardSocket] Socket disconnected:", {
          reason: reason,
          stationId: stationId,
          socketId: socket.id
        })
        set({ isConnected: false })
      })

      socket.on('connect_error', (error: unknown) => {
        const errorInfo: Record<string, unknown> = {
          message: error instanceof Error ? error.message : String(error),
          stationId: stationId
        }
        
        // Socket.IO 에러 객체의 추가 속성 확인
        if (error && typeof error === 'object') {
          const errorObj = error as Record<string, unknown>
          if ('type' in errorObj) errorInfo.type = errorObj.type
          if ('description' in errorObj) errorInfo.description = errorObj.description
          if ('context' in errorObj) errorInfo.context = errorObj.context
          if ('data' in errorObj) errorInfo.data = errorObj.data
        }
        
        // console.error("[DashboardSocket] Socket connection error:", errorInfo)
        dev.error("[DashboardSocket] Socket connection error:", errorInfo)
        set({ isConnected: false })
      })

      socket.on('reconnect', (attemptNumber) => {
        // console.log("[DashboardSocket] Socket reconnected:", {
        //   attemptNumber: attemptNumber,
        //   socketId: socket.id,
        //   stationId: stationId
        // })
        dev.log("[DashboardSocket] Socket reconnected:", {
          attemptNumber: attemptNumber,
          socketId: socket.id,
          stationId: stationId
        })
        set({ isConnected: true, socket, stationId })
      })

      socket.on('reconnect_attempt', (attemptNumber) => {
        // console.log("[DashboardSocket] Socket reconnect attempt:", {
        //   attemptNumber: attemptNumber,
        //   stationId: stationId
        // })
        dev.log("[DashboardSocket] Socket reconnect attempt:", {
          attemptNumber: attemptNumber,
          stationId: stationId
        })
      })

      socket.on('reconnect_error', (error: unknown) => {
        const errorInfo: Record<string, unknown> = {
          message: error instanceof Error ? error.message : String(error),
          stationId: stationId
        }
        
        // Socket.IO 에러 객체의 추가 속성 확인
        if (error && typeof error === 'object') {
          const errorObj = error as Record<string, unknown>
          if ('type' in errorObj) errorInfo.type = errorObj.type
          if ('description' in errorObj) errorInfo.description = errorObj.description
          if ('data' in errorObj) errorInfo.data = errorObj.data
        }
        
        // console.error("[DashboardSocket] Socket reconnect error:", errorInfo)
        dev.error("[DashboardSocket] Socket reconnect error:", errorInfo)
      })

      socket.on('reconnect_failed', () => {
        // console.error("[DashboardSocket] Socket reconnect failed - max attempts reached", {
        //   stationId: stationId
        // })
        dev.error("[DashboardSocket] Socket reconnect failed - max attempts reached", {
          stationId: stationId
        })
        set({ isConnected: false })
      })

      // 대시보드 업데이트 이벤트 리스너
      socket.on('update', (data: unknown) => {
        try {
          // console.log("[DashboardSocket] Socket.IO message received:", {
          //   data: data,
          //   dataType: typeof data,
          //   stationId: stationId,
          //   socketId: socket.id
          // })
          dev.log("[DashboardSocket] Socket.IO message received:", {
            data: data,
            dataType: typeof data,
            stationId: stationId,
            socketId: socket.id
          })
          
          // 메시지 형식에 따라 처리
          if (data && typeof data === "object") {
            if ("type" in data && data.type === "update" && "payload" in data) {
              // { type: "update", payload: {...} } 형식
              // console.log("[DashboardSocket] Processing wrapped update format")
              dev.log("[DashboardSocket] Processing wrapped update format")
              get().updateFromSocket(data.payload as DashboardSocketData)
            } else if ("todayTotal" in data) {
              // 직접 DashboardSocketData 형식
              // console.log("[DashboardSocket] Processing direct DashboardSocketData format")
              dev.log("[DashboardSocket] Processing direct DashboardSocketData format")
              get().updateFromSocket(data as DashboardSocketData)
            } else {
              // console.warn("[DashboardSocket] Unknown message format:", data)
              dev.warn("[DashboardSocket] Unknown message format:", data)
            }
          } else {
            // console.warn("[DashboardSocket] Received non-object data:", data)
            dev.warn("[DashboardSocket] Received non-object data:", data)
          }
        } catch (error) {
          // console.error("[DashboardSocket] Failed to parse dashboard socket message:", {
          //   error: error,
          //   data: data,
          //   stationId: stationId
          // })
          dev.error("[DashboardSocket] Failed to parse dashboard socket message:", {
            error: error,
            data: data,
            stationId: stationId
          })
        }
      })

      // console.log("[DashboardSocket] Event listeners registered, setting socket in state")
      dev.log("[DashboardSocket] Event listeners registered, setting socket in state")
      set({ socket })
    } catch (error) {
      // console.error("[DashboardSocket] Failed to create Socket.IO:", {
      //   error: error,
      //   errorMessage: error instanceof Error ? error.message : String(error),
      //   errorStack: error instanceof Error ? error.stack : undefined,
      //   stationId: stationId
      // })
      dev.error("[DashboardSocket] Failed to create Socket.IO:", {
        error: error,
        errorMessage: error instanceof Error ? error.message : String(error),
        errorStack: error instanceof Error ? error.stack : undefined,
        stationId: stationId
      })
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
      // console.log("[DashboardSocket] connect() called with stationId:", stationId)
      dev.log("[DashboardSocket] connect() called with stationId:", stationId)
      connectSocket(stationId)
    },

    /**
     * 대시보드 소켓 연결 해제
     */
    disconnect: () => {
      // console.log("[DashboardSocket] disconnect() called")
      dev.log("[DashboardSocket] disconnect() called")
      const socket = get().socket
      const currentState = get()
      
      // console.log("[DashboardSocket] Disconnecting socket:", {
      //   hasSocket: !!socket,
      //   socketId: socket?.id,
      //   isConnected: currentState.isConnected,
      //   stationId: currentState.stationId
      // })
      dev.log("[DashboardSocket] Disconnecting socket:", {
        hasSocket: !!socket,
        socketId: socket?.id,
        isConnected: currentState.isConnected,
        stationId: currentState.stationId
      })
      
      if (socket) {
        socket.removeAllListeners()
        socket.disconnect()
        // console.log("[DashboardSocket] Socket disconnected and listeners removed")
        dev.log("[DashboardSocket] Socket disconnected and listeners removed")
      }
      set({ socket: null, isConnected: false, stationId: null })
    },

    /**
     * 대시보드 소켓 데이터 업데이트
     */
    updateFromSocket: (payload: DashboardSocketData) => {
      // console.log("[DashboardSocket] updateFromSocket() called with payload:", {
      //   todayTotal: payload.todayTotal,
      //   todayByType: payload.todayByType,
      //   updatedCctv: payload.updatedCctv
      // })
      dev.log("[DashboardSocket] updateFromSocket() called with payload:", {
        todayTotal: payload.todayTotal,
        todayByType: payload.todayByType,
        updatedCctv: payload.updatedCctv
      })
      
      set((state) => {
        const previousState = {
          todayTotal: state.todayTotal,
          todayByTypeKeys: Object.keys(state.todayByType),
          cctvStatusKeys: Object.keys(state.cctvStatus)
        }
        
        // console.log("[DashboardSocket] Previous state:", previousState)
        dev.log("[DashboardSocket] Previous state:", previousState)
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

        const newState = {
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
        
        // console.log("[DashboardSocket] State updated:", {
        //   newTodayTotal: newState.todayTotal,
        //   newTodayByTypeKeys: Object.keys(newState.todayByType),
        //   newCctvStatusKeys: Object.keys(newState.cctvStatus),
        //   updatedCctvId: payload.updatedCctv.id,
        //   updatedCctvTotal: payload.updatedCctv.total
        // })
        dev.log("[DashboardSocket] State updated:", {
          newTodayTotal: newState.todayTotal,
          newTodayByTypeKeys: Object.keys(newState.todayByType),
          newCctvStatusKeys: Object.keys(newState.cctvStatus),
          updatedCctvId: payload.updatedCctv.id,
          updatedCctvTotal: payload.updatedCctv.total
        })
        
        return newState
      })
    },
  }
})

