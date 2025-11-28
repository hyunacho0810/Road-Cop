import { RouteObject } from 'react-router-dom'
import { lazy } from 'react'
import Loading from '@/components/common/Loading'
import withSuspense from '@/hoc/withSuspense'

const LoginPage = withSuspense(lazy(() => import('@/pages/auth/LoginPage')), { fallback: <Loading type="white" /> })

export const authRoutes: RouteObject[] = [
  {
    path: 'login',
    element: <LoginPage />,
  },
]
