#!/bin/bash

# CCTV 교통 법규 위반 시스템 Blue-Green 배포 스크립트

set -e  # 에러 발생 시 중단

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "======================================"
echo "Blue-Green Deployment Script"
echo "======================================"

# Nginx 컨테이너 이름 설정
NGINX_CONTAINER="nginxserver"
SERVICE_ENV_FILE="/etc/nginx/conf.d/service-env.inc"

# 1. 현재 활성화된 서비스 확인
echo ""
echo -e "${BLUE}[1/7] 현재 활성 서비스 확인 중...${NC}"

# Docker exec로 Nginx 컨테이너 내부의 service-env.inc 읽기
CURRENT_SERVICE=$(docker exec $NGINX_CONTAINER cat $SERVICE_ENV_FILE 2>/dev/null | grep -oP '(?<=set \$service_url )\w+' || echo "blue")

echo -e "${GREEN}현재 활성 서비스: $CURRENT_SERVICE${NC}"

# 2. 배포할 타겟 결정
if [ "$CURRENT_SERVICE" == "blue" ]; then
    TARGET="green"
    TARGET_PORT=8081
    TARGET_CONTAINER="backend-green"
else
    TARGET="blue"
    TARGET_PORT=8080
    TARGET_CONTAINER="backend-blue"
fi

echo -e "${YELLOW}배포 타겟: $TARGET (포트 $TARGET_PORT)${NC}"

# 3. 새 이미지 빌드
echo ""
echo -e "${BLUE}[2/7] Docker 이미지 빌드 중...${NC}"
docker-compose build $TARGET_CONTAINER

# 4. 타겟 컨테이너 재시작
echo ""
echo -e "${BLUE}[3/7] $TARGET 컨테이너 재시작 중...${NC}"
docker-compose up -d $TARGET_CONTAINER

# 5. 컨테이너 시작 대기
echo ""
echo -e "${BLUE}[4/7] 컨테이너 시작 대기 중...${NC}"
sleep 10

# 6. 헬스체크
echo ""
echo -e "${BLUE}[5/7] 헬스체크 진행 중...${NC}"

MAX_RETRY=15
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRY ]; do
    if curl -f -s http://localhost:$TARGET_PORT/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ 헬스체크 성공!${NC}"
        break
    fi
    
    RETRY_COUNT=$((RETRY_COUNT + 1))
    echo -e "${YELLOW}헬스체크 대기 중... ($RETRY_COUNT/$MAX_RETRY)${NC}"
    sleep 3
    
    if [ $RETRY_COUNT -eq $MAX_RETRY ]; then
        echo -e "${RED}❌ 헬스체크 실패! 배포를 중단합니다.${NC}"
        echo "로그를 확인하세요: docker logs $TARGET_CONTAINER"
        exit 1
    fi
done

# 7. Nginx upstream 전환
echo ""
echo -e "${BLUE}[6/7] Nginx upstream을 $TARGET으로 전환 중...${NC}"

# service-env.inc 파일 업데이트
docker exec $NGINX_CONTAINER sh -c "echo 'set \$service_url $TARGET;' > $SERVICE_ENV_FILE"

# Nginx reload
docker exec $NGINX_CONTAINER nginx -s reload

echo -e "${GREEN}✅ Nginx upstream 전환 완료: $CURRENT_SERVICE → $TARGET${NC}"

# 8. 최종 확인
echo ""
echo -e "${BLUE}[7/7] 최종 배포 상태 확인...${NC}"
sleep 2

# 외부 접근 테스트 (Nginx를 통한 접근)
if curl -f -s http://localhost/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 외부 접근 테스트 성공!${NC}"
else
    echo -e "${YELLOW}⚠️  외부 접근 테스트 실패 (Nginx 설정 확인 필요)${NC}"
fi

# 9. 컨테이너 상태 출력
echo ""
echo "======================================"
echo -e "${GREEN}배포 완료!${NC}"
echo "======================================"
echo ""
echo "컨테이너 상태:"
docker-compose ps

echo ""
echo "활성 서비스: $TARGET"
echo "이전 서비스 ($CURRENT_SERVICE)는 롤백을 위해 유지됩니다."
echo ""
echo "유용한 명령어:"
echo "  - 로그 확인: docker logs -f $TARGET_CONTAINER"
echo "  - 롤백: ./rollback.sh"
echo "  - 전체 상태: docker-compose ps"
echo ""

