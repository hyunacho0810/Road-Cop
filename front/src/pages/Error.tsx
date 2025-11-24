import { Button } from "@/components/ui/button";
import Typography from "@/components/ui/typography";
import { Link } from "react-router-dom";

export default function ErrorPage() {
  return (
      <div>
        <div className="flex flex-col items-center justify-center">
        <img src="/images/road-cop-error.png" alt="not-found" className="w-1/4 h-1/4 " />
        <Typography type="h1">요청을 처리하는 중 문제가 발생했습니다.</Typography>
        <Typography type="p">서비스 이용에 불편을 드려 죄송합니다.</Typography>
        <Typography type="p">잠시 후 다시 시도하시거나 문제가 반복되면 관리자에게 문의해주세요.</Typography>
        <Button variant="outline" size="lg" className="mt-4">
          <Link to="/">홈으로 이동</Link>
        </Button>  
        </div>
    </div>
  )
}