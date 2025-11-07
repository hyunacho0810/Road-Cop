import { createBrowserRouter, Navigate } from "react-router-dom"

import { authRoutes } from "./routes/auth"
import { dashboardRoutes } from "./routes/dashboard"
import { searchRoutes } from "./routes/search"
import { videoQRRoutes } from "./routes/video-qr"

import { lazy } from "react"
import withSuspense from "@/hoc/withSuspense"
import Layout from "@/components/layouts/Layout"
import Loading from "@/components/common/Loading"
import AuthLayout from "@/components/features/auth/AuthLayout"
import CommonPage from "@/pages/CommonPage"
import LayoutCenter from "@/components/layouts/LayoutCenter"
import VideoQRLayout from "@/components/features/video-qr/VideoQRLayout"
import OnboardingPage from "@/pages/onboarding/OnboardingPage"

const ErrorPage = withSuspense(lazy(() => import("@/pages/Error")))
const NotFoundPage = withSuspense(lazy(() => import("@/pages/NotFound")))

export const router = createBrowserRouter([
  {
    path: "/",
    element: <Layout />,
    children: [{ index: true, element: <Navigate to="/dashboard" replace /> }, ...dashboardRoutes, ...searchRoutes]
  },
  {
    element: <AuthLayout />,
    children: [...authRoutes]
  },
  {
    element: <VideoQRLayout />,
    children: [...videoQRRoutes]
  },
  {
    element: <LayoutCenter />,
    children: [
      { path: "error", element: <ErrorPage /> },
      { path: "*", element: <NotFoundPage /> }
    ]
  },
  // 개발용 임시 라우트
  {
    path: "/dev",
    element: <LayoutCenter />,
    children: [
      { index: true, element: <OnboardingPage /> },
      { path: "loading", element: <Loading /> },
      { path: "common", element: <CommonPage /> }
    ]
  }
])
