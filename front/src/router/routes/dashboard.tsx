import { RouteObject } from 'react-router-dom'
import {lazy } from 'react'
import ProtectedRoute from '../ProtectedRoute'
import withSuspense from '@/hoc/withSuspense'

const DashboardMain = withSuspense(lazy(() => import('@/pages/dashboard/DashboardMain')))
const ViolationList = withSuspense(lazy(() => import('@/pages/dashboard/violations/ViolationList')))
const ViolationDetail = withSuspense(lazy(() => import('@/pages/dashboard/violations/ViolationDetail')))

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
  {
    path: 'violations/:cctvId/:violationId',
    element: (
      <ProtectedRoute>
          <ViolationDetail />
      </ProtectedRoute>
    ),
  },
]
  }]