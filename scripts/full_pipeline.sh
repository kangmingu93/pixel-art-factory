#!/bin/bash
set -euo pipefail

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

show_help() {
    echo "사용법: ./scripts/full_pipeline.sh [옵션]"
    echo ""
    echo "옵션:"
    echo "  --config FILE   설정 파일 경로 (기본: config/daily_config.yaml)"
    echo "  --category CAT  이미지 카테고리"
    echo "  --palettes PAL  팔레트들 (쉼표 구분)"
    echo "  --count N       생성할 이미지 수"
    echo "  --help          이 도움말을 표시합니다"
    echo ""
    echo "예시:"
    echo "  ./scripts/full_pipeline.sh --config config/daily_config.yaml"
    echo "  ./scripts/full_pipeline.sh --category \"음식\" --palettes neon,warm --count 30"
}

# 기본값
CONFIG_FILE=""
CATEGORY=""
PALETTES=""
COUNT=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --help|-h)
            show_help
            exit 0
            ;;
        --config)
            CONFIG_FILE="$2"
            shift 2
            ;;
        --category)
            CATEGORY="$2"
            shift 2
            ;;
        --palettes)
            PALETTES="$2"
            shift 2
            ;;
        --count)
            COUNT="$2"
            shift 2
            ;;
        *)
            echo -e "${RED}알 수 없는 옵션: $1${NC}"
            show_help
            exit 1
            ;;
    esac
done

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

echo -e "${CYAN}🎮 Pixel Art Factory - 전체 파이프라인${NC}"
echo "=================================="

if [ -n "$CONFIG_FILE" ]; then
    echo -e "📄 설정 파일: ${CYAN}$CONFIG_FILE${NC}"
    pixel-factory daily --config "$CONFIG_FILE"
else
    CMD="pixel-factory pipeline"
    [ -n "$CATEGORY" ] && CMD="$CMD --category \"$CATEGORY\""
    [ -n "$PALETTES" ] && CMD="$CMD --palettes $PALETTES"
    [ -n "$COUNT" ] && CMD="$CMD --count $COUNT"

    if [ -z "$CATEGORY" ]; then
        echo -e "${YELLOW}카테고리가 지정되지 않았습니다. 기본 설정 파일을 사용합니다.${NC}"
        pixel-factory daily --config config/daily_config.yaml
    else
        echo -e "📂 카테고리: ${CYAN}$CATEGORY${NC}"
        echo -e "🎨 팔레트: ${CYAN}${PALETTES:-기본}${NC}"
        echo -e "🔢 개수: ${CYAN}${COUNT:-10}${NC}"
        eval "$CMD"
    fi
fi

echo ""
echo "=================================="
echo -e "${GREEN}✅ 파이프라인 실행 완료!${NC}"
