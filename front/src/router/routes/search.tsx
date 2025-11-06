import { RouteObject } from 'react-router-dom'
import { lazy } from 'react'
import ProtectedRoute from '../ProtectedRoute'
import withSuspense from '@/hoc/withSuspense'

const SearchMain = withSuspense(lazy(() => import('@/pages/search/SearchMain')))

export const searchRoutes: RouteObject[] = [
  {
    path: 'search',
    element: (
      <ProtectedRoute>
          <SearchMain />
      </ProtectedRoute>
    ),
  },
]
