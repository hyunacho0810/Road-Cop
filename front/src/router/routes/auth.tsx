import { RouteObject } from 'react-router-dom'
import { Suspense, lazy } from 'react'
import Loading from '@/components/common/Loading'

const LoginPage = lazy(() => import('@/pages/auth/LoginPage'))

export const authRoutes: RouteObject[] = [
  {
    path: 'login',
    element: (
      <Suspense fallback={<Loading />}>
        <LoginPage />
      </Suspense>
    ),
  },
]
