import { RouteObject } from 'react-router-dom'
import {lazy } from 'react'
import ProtectedRoute from '../ProtectedRoute'
import withSuspense from '@/hoc/withSuspense'

const DashboardMain = withSuspense(lazy(() => import('@/pages/dashboard/DashboardMain')))
const ViolationList = withSuspense(lazy(() => import('@/pages/dashboard/violations/ViolationList')))

export const dashboardRoutes: RouteObject[] = [
  {
    path: 'dashboard',
    children: [
      {
        index: true,
        element: (
          <ProtectedRoute>
            <DashboardMain />
          </ProtectedRoute>
        ),
      },
      {
        path: 'violations/:cctvId',
        element: (
          <ProtectedRoute>
            <ViolationList />
          </ProtectedRoute>
        ),
      },
    ]
  }
]