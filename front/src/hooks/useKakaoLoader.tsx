import Loading from "@/components/common/Loading"
import { dev } from "@/lib/dev"
import { useKakaoLoader as useKakaoLoaderOrigin } from "react-kakao-maps-sdk"
import { useNavigate } from "react-router-dom"

<<<<<<< HEAD
=======
/**
 * 카카오맵 로드 훅
 * @see {@link https://react-kakao-maps-sdk.jaeseokim.dev/}
 * @see {@link https://apis.map.kakao.com/web/sample/mapRelayout/}
 */

>>>>>>> 8408eb8a9e40ff0310495264713b6111123c72cf
export default function useKakaoLoader() {
  const navigate = useNavigate()

  const [loading, error] = useKakaoLoaderOrigin({
    appkey: import.meta.env.VITE_KAKAO_MAP_API_KEY,
    libraries: ["clusterer", "drawing", "services"],
  })


  dev.log('useKakaoLoader', loading, error)

  if (loading) {
    return <Loading />
  }

  if (error) {
    dev.error("카카오맵 로드 에러:", error)
    navigate("/error")
  }
}