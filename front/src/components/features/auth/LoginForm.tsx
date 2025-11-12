import { login } from "@/api/auth"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import Typography from "@/components/ui/typography"
import { dev } from "@/lib/dev"
import { useMemo, useState } from "react"
import { useLocation, useNavigate } from "react-router-dom"

export default function LoginForm() {
  const navigate = useNavigate()
  const location = useLocation()
  const [stationCode, setStationCode] = useState<string>("")
  const [password, setPassword] = useState<string>("")
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const defaultErrorMessage = useMemo(() => "아이디 또는 비밀번호가 일치하지 않습니다.", [])

  const from = (location.state as { from?: { pathname: string } })?.from?.pathname ?? "/dashboard"

  // 로그인 핸들러

  const handleLogin = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setErrorMessage(null)
    try {
      const response = await login({ stationCode, password })
      dev.log(response)
      navigate(from, { replace: true })
    } catch (error) {
      dev.log(error)
      setErrorMessage(defaultErrorMessage)
    }
  }

  // station code 변경 핸들러
  const handleStationCodeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setErrorMessage(null)
    setStationCode(e.target.value)
  }

  // password 변경 핸들러
  const handlePasswordChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setErrorMessage(null)
    setPassword(e.target.value)
  }

  return (
    <form className="section min-w-[25vw] gap-4" onSubmit={handleLogin}>
      <div className="flex items-center w-full">
        <Label htmlFor="stationCode" className="min-w-[20vw] md:min-w-[10vw] xl:min-w-[5vw]">
          경찰서 코드
        </Label>
        <Input
          type="text"
          placeholder="경찰서 코드"
          id="stationCode"
          value={stationCode}
          onChange={handleStationCodeChange}
        />
      </div>
      <div className="flex items-center w-full">
        <Label htmlFor="password" className="min-w-[20vw] md:min-w-[10vw] xl:min-w-[5vw]">
          비밀번호
        </Label>
        <Input type="password" placeholder="비밀번호" id="password" value={password} onChange={handlePasswordChange} />
      </div>
      {errorMessage && (
        <Typography type="small" className="text-destructive">
          {errorMessage}
        </Typography>
      )}
      <Typography type="small" className="text-muted-foreground">
        로그인에 문제가 생겼을 시 관리자에게 문의해주세요.
      </Typography>
      <Button type="submit" variant="secondary" className="w-full py-6 rounded-full cursor-pointer">
        로그인
      </Button>
    </form>
  )
}
