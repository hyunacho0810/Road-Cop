#!/bin/bash

# Blue-Green 롤백 스크립트

set -e

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "======================================"
echo "Blue-Green Rollback Script"
echo "======================================"

NGINX_CONTAINER="nginxserver"
SERVICE_ENV_FILE="/etc/nginx/conf.d/service-env.inc"

# 현재 활성 서비스 확인
CURRENT_SERVICE=$(docker exec $NGINX_CONTAINER cat $SERVICE_ENV_FILE 2>/dev/null | grep -oP '(?<=set \$service_url )\w+' || echo "blue")

echo -e "${YELLOW}현재 활성 서비스: $CURRENT_SERVICE${NC}"

# 롤백 타겟 결정
if [ "$CURRENT_SERVICE" == "blue" ]; then
    ROLLBACK_TARGET="green"
else
    ROLLBACK_TARGET="blue"
fi

echo -e "${RED}롤백 타겟: $ROLLBACK_TARGET${NC}"
echo ""
read -p "정말로 $ROLLBACK_TARGET으로 롤백하시겠습니까? (y/n): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "롤백이 취소되었습니다."
    exit 0
fi

# Nginx upstream 전환
echo ""
echo "Nginx를 $ROLLBACK_TARGET으로 전환 중..."
docker exec $NGINX_CONTAINER sh -c "echo 'set \$service_url $ROLLBACK_TARGET;' > $SERVICE_ENV_FILE"
docker exec $NGINX_CONTAINER nginx -s reload

echo -e "${GREEN}✅ 롤백 완료: $CURRENT_SERVICE → $ROLLBACK_TARGET${NC}"
echo ""
echo "현재 활성 서비스: $ROLLBACK_TARGET"

