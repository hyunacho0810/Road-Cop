// 개발 모드일 때만 로그를 출력하는 유틸리티 함수
export const dev = {
  log: (...args: unknown[]) => {
    if (import.meta.env.DEV) {
      console.log('[DEV]', ...args)
    }
  },
  warn: (...args: unknown[]) => {
    if (import.meta.env.DEV) {
      console.warn('[DEV]', ...args)
    }
  },
  error: (...args: unknown[]) => {
    if (import.meta.env.DEV) {
      console.error('[DEV]', ...args)
    }
  },
  group: (label: string, fn: () => void) => {
    if (import.meta.env.DEV) {
      console.group(`[DEV] ${label}`)
      fn()
      console.groupEnd()
    }
  },
  table: (data: unknown) => {
    if (import.meta.env.DEV) {
      console.table(data)
    }
  },
  time: (label: string) => {
    if (import.meta.env.DEV) {
      console.time(`[DEV] ${label}`)
    }
  },
  timeEnd: (label: string) => {
    if (import.meta.env.DEV) {
      console.timeEnd(`[DEV] ${label}`)
    }
  }
}
  