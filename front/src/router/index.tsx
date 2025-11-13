import { createBrowserRouter, Navigate } from "react-router-dom"

import { authRoutes } from "./routes/auth"
import { dashboardRoutes } from "./routes/dashboard"
import { searchRoutes } from "./routes/search"
import { videoQRRoutes } from "./routes/video-qr"

import { lazy } from "react"
import withSuspense from "@/hoc/withSuspense"
import Layout from "@/components/layouts/Layout"
import AuthLayout from "@/components/features/auth/AuthLayout"
import LayoutCenter from "@/components/layouts/LayoutCenter"
import VideoQRLayout from "@/components/features/video-qr/VideoQRLayout"
import ProtectedRoute from "./ProtectedRoute"
import ErrorWithLayout from "@/components/layouts/ErrorWithLayout"

const ErrorPage = withSuspense(lazy(() => import("@/pages/Error")))
const NotFoundPage = withSuspense(lazy(() => import("@/pages/NotFound")))

export const router = createBrowserRouter([
  {
    path: "/",
    element: (
      <ProtectedRoute>
        <Layout />
      </ProtectedRoute>
    ),
    errorElement: <ErrorWithLayout />,
    children: [{ index: true, element: <Navigate to="/dashboard" replace /> }, ...dashboardRoutes, ...searchRoutes]
  },
  {
    element: <AuthLayout />,
    children: [...authRoutes]
  },
  {
    element: (
      <ProtectedRoute>
        <VideoQRLayout />
      </ProtectedRoute>
    ),
    children: [...videoQRRoutes]
  },
  {
    element: (
      <ProtectedRoute>
        <LayoutCenter />
      </ProtectedRoute>
    ),
    errorElement: <ErrorWithLayout />,
    children: [
      { path: "error", element: <ErrorPage /> },
      { path: "*", element: <NotFoundPage /> }
    ]
  },
])
