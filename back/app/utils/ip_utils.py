"""
IP 주소 검증 유틸리티
"""
import ipaddress
from typing import Optional


def is_ip_in_range(client_ip: str, allowed_range: Optional[str]) -> bool:
    """
    클라이언트 IP가 허용된 IP 범위 내에 있는지 확인
    
    Args:
        client_ip: 클라이언트 IP 주소 (예: "192.168.1.100")
        allowed_range: 허용된 IP 범위 (예: "192.168.1.0/24" 또는 "192.168.1.100")
                      None이면 모든 IP 허용
    
    Returns:
        bool: IP가 허용 범위 내에 있으면 True, 아니면 False
    """
    # allowed_range가 None이거나 빈 문자열이면 모든 IP 허용
    if not allowed_range:
        return True
    
    try:
        # 클라이언트 IP 객체 생성
        client_ip_obj = ipaddress.ip_address(client_ip)
        
        # CIDR 표기법인지 확인 (예: 192.168.1.0/24)
        if '/' in allowed_range:
            # 네트워크 범위로 파싱
            network = ipaddress.ip_network(allowed_range, strict=False)
            return client_ip_obj in network
        else:
            # 단일 IP 주소로 파싱
            allowed_ip = ipaddress.ip_address(allowed_range)
            return client_ip_obj == allowed_ip
            
    except ValueError as e:
        # IP 주소나 범위가 잘못된 형식인 경우
        print(f"IP 검증 오류: {e}")
        return False


def get_client_ip(request) -> str:
    """
    FastAPI Request 객체에서 클라이언트 IP 추출
    
    프록시 환경을 고려하여 X-Forwarded-For 헤더를 우선 확인
    
    Args:
        request: FastAPI Request 객체
    
    Returns:
        str: 클라이언트 IP 주소
    """
    # 프록시 환경에서 실제 클라이언트 IP 확인
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # X-Forwarded-For는 쉼표로 구분된 IP 리스트일 수 있음
        # 첫 번째 IP가 실제 클라이언트 IP
        return forwarded_for.split(",")[0].strip()
    
    # X-Real-IP 헤더 확인 (일부 프록시에서 사용)
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip
    
    # 직접 연결된 클라이언트 IP
    return request.client.host if request.client else "unknown"