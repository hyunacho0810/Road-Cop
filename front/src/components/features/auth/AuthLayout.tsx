import BackgroundDeco from '@/components/common/BackgroundDeco'
import { Navigate, Outlet } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'

export default function AuthLayout() {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)

  // 로그인한 사용자는 대시보드로 리다이렉트
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }

  return (
    <div className="relative min-h-screen w-full">
      {/* Background layer */}
      <BackgroundDeco />
      {/* Foreground content */}
      <div className="relative z-10 page-body-center h-screen">
        <Outlet />
      </div>
    </div>
  )
}