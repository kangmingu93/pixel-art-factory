#!/bin/bash
set -euo pipefail

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

show_help() {
    echo "사용법: ./scripts/daily_run.sh [카테고리] [팔레트들] [개수]"
    echo ""
    echo "인자:"
    echo "  카테고리   이미지 카테고리 (기본: 동물)"
    echo "  팔레트들   쉼표 구분 팔레트 (기본: pastel,retro)"
    echo "  개수       생성할 이미지 수 (기본: 20)"
    echo ""
    echo "옵션:"
    echo "  --help    이 도움말을 표시합니다"
    echo ""
    echo "예시:"
    echo "  ./scripts/daily_run.sh \"동물\" \"pastel,retro\" 20"
    echo "  ./scripts/daily_run.sh \"음식\" \"neon,warm\" 30"
}

for arg in "$@"; do
    case $arg in
        --help|-h)
            show_help
            exit 0
            ;;
    esac
done

# 기본값
CATEGORY="${1:-동물}"
PALETTES="${2:-pastel,retro}"
COUNT="${3:-20}"

# 프로젝트 루트
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

# 환경 체크
if [ ! -d ".venv" ]; then
    echo -e "${RED}❌ 가상환경이 없습니다. 먼저 ./scripts/setup.sh를 실행하세요.${NC}"
    exit 1
fi

source .venv/bin/activate

# 날짜 폴더
TODAY=$(date +%Y-%m-%d)
echo -e "${CYAN}🎮 Pixel Art Factory - 일일 생산${NC}"
echo "=================================="
echo -e "📅 날짜: ${CYAN}$TODAY${NC}"
echo -e "📂 카테고리: ${CYAN}$CATEGORY${NC}"
echo -e "🎨 팔레트: ${CYAN}$PALETTES${NC}"
echo -e "🔢 개수: ${CYAN}$COUNT${NC}"
echo ""

# 파이프라인 실행
pixel-factory pipeline \
    --category "$CATEGORY" \
    --palettes "$PALETTES" \
    --count "$COUNT"

echo ""
echo "=================================="
echo -e "${GREEN}✅ 일일 생산 완료!${NC}"
echo -e "📂 출력: ${CYAN}output/${NC}"
