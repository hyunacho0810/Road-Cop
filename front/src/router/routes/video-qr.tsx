import { RouteObject } from 'react-router-dom'
import { lazy } from 'react'
import ProtectedRoute from '../ProtectedRoute'
import withSuspense from '@/hoc/withSuspense'
import Loading from '@/components/common/Loading'

const VideoQRMain = withSuspense(lazy(() => import('@/pages/video-qr/VideoQRMain')), { fallback: <Loading type="white" /> })

export const videoQRRoutes: RouteObject[] = [
  {
    path: 'notices/:noticeId/video-qr',
    element: (
      <ProtectedRoute>
          <VideoQRMain />
      </ProtectedRoute>
    ),
  },
]
