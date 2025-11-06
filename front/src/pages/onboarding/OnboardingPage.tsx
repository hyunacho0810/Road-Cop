import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";

export default function OnboardingPage() {
  const navigate = useNavigate();

  return (
    <div className="flex flex-col gap-4">
      <h1>OnboardingPage</h1>
      {/* TODO: UI 작업용 임시 버튼 -> 구현 후 삭제 필요 */}
      <div>
      <Button onClick={() => navigate('/login')}>Login</Button>
      <Button onClick={() => navigate('/dashboard')}>Dashboard</Button>
      <Button onClick={() => navigate('/dashboard/violations')}>Violations</Button>
      <Button onClick={() => navigate('/dashboard/violations/1')}>Violation Detail</Button>
      <Button onClick={() => navigate('/search')}>Search</Button>
      <Button onClick={() => navigate('/video-qr')}>Video QR</Button>
      <Button onClick={() => navigate('/error')}>Error</Button>
      <Button onClick={() => navigate('/not-found')}>Not Found</Button>
      <Button onClick={() => navigate('/loading')}>Loading</Button>
      <Button onClick={() => navigate('/common')}>Common</Button>
      </div>
    </div>
  )
}

