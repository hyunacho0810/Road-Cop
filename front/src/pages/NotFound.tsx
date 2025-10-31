import { Button } from "@/components/ui/button";
import Typography from "@/components/ui/typography";
import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
      <div>
        <div className="flex flex-col items-center justify-center">
        <img src="/images/road-cop-error.png" alt="not-found" className="w-1/4 h-1/4 " />
        <Typography type="h1">페이지를 찾을 수 없습니다.</Typography>
        <Typography type="p">존재하지 않는 주소를 입력하셨거나</Typography>
        <Typography type="p">요청하신 페이지의 주소가 변경, 삭제되어 찾을 수 없습니다.</Typography>
        <Button variant="outline" size="lg" className="mt-4">
          <Link to="/">홈으로 이동</Link>
        </Button>
        </div>
    </div>
  )
}