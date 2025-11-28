import { io, Socket } from 'socket.io-client'
import { dev } from '@/lib/dev'

/**
 * Socket.IO 연결 옵션
 */
interface SocketOptions {
  stationId?: string
  autoConnect?: boolean
  reconnection?: boolean
  reconnectionDelay?: number
  reconnectionAttempts?: number
  timeout?: number
}

/**
 * Socket.IO 인스턴스를 생성합니다.
 * 
 * @param options Socket 연결 옵션
 * @returns Socket 인스턴스
 */
export function createSocket(options: SocketOptions = {}): Socket {
  const {
    stationId,
    autoConnect = true,
    reconnection = true,
    reconnectionDelay = 1000,
    reconnectionAttempts = 5,
    timeout = 20000,
  } = options

  const socketUrl = import.meta.env.VITE_SOCKET_BASE_URL
  dev.log("Creating Socket.IO connection:", socketUrl, stationId ? `with stationId: ${stationId}` : "")

  const socket = io(socketUrl, {
    transports: ['websocket'],
    reconnection,
    reconnectionDelay,
    reconnectionAttempts,
    timeout,
    autoConnect,
    query: stationId ? { stationId } : undefined,
  })

  // 연결 상태 로깅
  socket.on('connect', () => {
    dev.log('Socket connected:', socket.id)
  })

  socket.on('disconnect', (reason) => {
    dev.log('Socket disconnected:', reason)
  })

  socket.on('connect_error', (error) => {
    dev.error('Socket connection error:', error)
  })

  return socket
}

