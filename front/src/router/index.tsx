import { createBrowserRouter } from "react-router-dom"

import { authRoutes } from "./routes/auth"
import { dashboardRoutes } from "./routes/dashboard"
import { searchRoutes } from "./routes/search"
import { videoQRRoutes } from "./routes/video-qr"

import { lazy } from "react"
import withSuspense from "@/hoc/withSuspense"
import OnboardingPage from "@/pages/onboarding/OnboardingPage"
import Layout from "@/components/layouts/Layout"
import Loading from "@/components/common/Loading"
import AuthLayout from "@/components/features/auth/AuthLayout"
import CommonPage from "@/pages/CommonPage"
import LayoutCenter from "@/components/layouts/LayoutCenter"

const ErrorPage = withSuspense(lazy(() => import("@/pages/Error")))
const NotFoundPage = withSuspense(lazy(() => import("@/pages/NotFound")))

export const router = createBrowserRouter([
  {
    path: "/",
    element: <LayoutCenter />,
    children: [
      { index: true, element: <OnboardingPage /> },
      { path: "error", element: <ErrorPage /> },
      { path: "*", element: <NotFoundPage /> },
      // TODO: UI 작업용 임시 라우트 -> 구현 후 삭제 필요
      { path: "loading", element: <Loading /> },
      { path: "common", element: <CommonPage /> }
    ]
  },
  {
    element: <Layout />,
    children: [...dashboardRoutes, ...searchRoutes, ...videoQRRoutes]
  },
  {
    element: <AuthLayout />,
    children: [...authRoutes]
  }
])
