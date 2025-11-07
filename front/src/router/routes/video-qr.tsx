import { RouteObject } from 'react-router-dom'
import { lazy } from 'react'
import ProtectedRoute from '../ProtectedRoute'
import withSuspense from '@/hoc/withSuspense'

const VideoQRMain = withSuspense(lazy(() => import('@/pages/video-qr/VideoQRMain')))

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
