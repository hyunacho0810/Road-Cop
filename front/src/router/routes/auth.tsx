import { RouteObject } from 'react-router-dom'
import { lazy } from 'react'

const LoginPage = lazy(() => import('@/pages/auth/LoginPage'))

export const authRoutes: RouteObject[] = [
  {
    path: 'login',
    element: <LoginPage />,
  },
]
