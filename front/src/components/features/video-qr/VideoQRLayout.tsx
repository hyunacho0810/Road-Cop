import BackgroundDeco from '@/components/common/BackgroundDeco'
import { Outlet } from 'react-router-dom'

export default function VideoQRLayout() {
  return (
    <div className="relative min-h-screen w-full">
      {/* Background layer */}
      <BackgroundDeco />
      {/* Foreground content */}
      <main className="relative z-10 page-body-center h-screen">
        <Outlet />
      </main>
    </div>
  )
}