import LoginForm from "@/components/features/auth/LoginForm"
import Typography from "@/components/ui/typography"

const LoginPage = () => {
  return (
    <>
      {/* 로고 및 타이틀 부분 */}
      <div className="flex flex-col items-center justify-center py-2">
        <img src="/images/road-cop.png" alt="logo" width="150vw" />
        <div className="flex flex-col items-center justify-center">
          <Typography type="h1" className="text-police-yellow text-[2.5rem]">
            ROAD-COP
          </Typography>
        </div>
      </div>

      {/* 로그인 폼 부분 */}
      <LoginForm />
    </>
  )
}

export default LoginPage
