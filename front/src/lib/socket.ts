import { io, Socket } from 'socket.io-client'
import { dev } from '@/lib/dev'

const SOCKET_URL = import.meta.env.VITE_SOCKET_URL

export const socket: Socket = io(SOCKET_URL, {
  transports: ['websocket'],
  reconnection: true,
  reconnectionDelay: 1000,
  reconnectionAttempts: 5,
  timeout: 20000,
  autoConnect: false, // 수동으로 연결하도록 설정
})

// 연결 상태 확인용 이벤트 리스너 (개발용)
if (import.meta.env.DEV) {
  socket.on('connect', () => {
    dev.log('Socket connected:', socket.id)
  })

  socket.on('disconnect', () => {
    dev.log('Socket disconnected')
  })

  socket.on('connect_error', (error) => {
    dev.error('Socket connection error:', error)
  })
}

