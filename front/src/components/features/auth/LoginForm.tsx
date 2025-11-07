import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import Typography from "@/components/ui/typography";

export default function LoginForm() {
  return (
    <div className="section min-w-[25vw] gap-4">
    <div className="flex items-center w-full">
      <Label htmlFor="stationCode" className="min-w-[20vw] md:min-w-[10vw] xl:min-w-[5vw]">
        경찰서 코드
      </Label>
      <Input type="text" placeholder="경찰서 코드" id="stationCode" />
    </div>
    <div className="flex items-center w-full">
      <Label htmlFor="password" className="min-w-[20vw] md:min-w-[10vw] xl:min-w-[5vw]">
        비밀번호
      </Label>
      <Input type="password" placeholder="비밀번호" id="password" />
    </div>
    <Typography type="small" className="text-muted-foreground" >
      로그인에 문제가 생겼을 시 관리자에게 문의해주세요.
    </Typography>
    <Button type="submit" variant="secondary" className="w-full py-6 rounded-full cursor-pointer">
      로그인
    </Button>
  </div>
  )
}