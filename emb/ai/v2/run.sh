#!/bin/bash
# Road-Cop v2 통합 서비스 실행 스크립트

# 색상 코드
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "======================================================================"
echo "🚗 Road-Cop v2 통합 서비스"
echo "======================================================================"

# 프로젝트 루트로 이동
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

echo "프로젝트 루트: $PROJECT_ROOT"
cd "$PROJECT_ROOT" || exit 1

# venv 활성화
if [ -f "$SCRIPT_DIR/venv/bin/activate" ]; then
    echo "✓ venv 활성화 중..."
    source "$SCRIPT_DIR/venv/bin/activate"
else
    echo -e "${RED}❌ venv가 없습니다: $SCRIPT_DIR/venv${NC}"
    exit 1
fi

# GStreamer Python 바인딩 확인
python -c "import gi; gi.require_version('Gst', '1.0'); from gi.repository import Gst" 2>/dev/null
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}⚠️  GStreamer Python 바인딩이 없습니다. CSI 카메라를 사용할 수 없습니다.${NC}"
    echo "HLS 스트림만 사용 가능합니다."
fi

# 서비스 실행
echo -e "${GREEN}✓ 서비스 시작...${NC}"
echo ""
python -m emb.ai.v2.run_integrated_service

echo ""
echo "======================================================================"
echo "서비스 종료됨"
echo "======================================================================"
