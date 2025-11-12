import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";

export default function OnboardingPage() {
  const navigate = useNavigate();

  return (
    <div className="flex flex-col gap-4">
      <h1>OnboardingPage</h1>
      {/* 개발용 네비게이션 버튼 */}
      <div className="flex flex-wrap gap-2 justify-center">
        <Button onClick={() => navigate('/login')}>Login</Button>
        <Button onClick={() => navigate('/dashboard')}>Dashboard</Button>
        <Button onClick={() => navigate('/dashboard/violations/1')}>Violation List</Button>
        <Button onClick={() => navigate('/search')}>Search</Button>
        <Button onClick={() => navigate('/video-qr')}>Video QR</Button>
        <Button onClick={() => navigate('/error')}>Error</Button>
        <Button onClick={() => navigate('/dev/loading')}>Loading</Button>
        <Button onClick={() => navigate('/dev/common')}>Common</Button>
      </div>
    </div>
  )
}

