#!/bin/bash
set -euo pipefail

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

print_header() {
    echo -e "${CYAN}🎮 Pixel Art Factory - 환경 설정${NC}"
    echo "=================================="
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

show_help() {
    echo "사용법: ./scripts/setup.sh [옵션]"
    echo ""
    echo "옵션:"
    echo "  --help    이 도움말을 표시합니다"
    echo "  --force   기존 가상환경을 삭제하고 재설치합니다"
    echo ""
    echo "설명:"
    echo "  Python 가상환경을 생성하고 의존성을 설치합니다."
    echo "  기본 디렉토리 구조와 설정 파일을 초기화합니다."
}

# 인자 파싱
FORCE=false
for arg in "$@"; do
    case $arg in
        --help|-h)
            show_help
            exit 0
            ;;
        --force)
            FORCE=true
            ;;
    esac
done

print_header

# 프로젝트 루트로 이동
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

# Python 확인
if ! command -v python3 &> /dev/null; then
    print_error "Python3가 설치되어 있지 않습니다."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "Python 버전: ${CYAN}$PYTHON_VERSION${NC}"

# 가상환경 생성
if [ "$FORCE" = true ] && [ -d ".venv" ]; then
    print_warning "기존 가상환경을 삭제합니다..."
    rm -rf .venv
fi

if [ ! -d ".venv" ]; then
    echo "🔧 가상환경 생성 중..."
    python3 -m venv .venv
    print_success "가상환경 생성 완료"
else
    print_success "가상환경이 이미 존재합니다"
fi

# 가상환경 활성화
source .venv/bin/activate

# 의존성 설치
echo "📦 의존성 설치 중..."
pip install --upgrade pip > /dev/null 2>&1
pip install -e ".[dev]" > /dev/null 2>&1
print_success "의존성 설치 완료"

# 디렉토리 구조 생성
echo "📁 디렉토리 구조 확인 중..."
mkdir -p output/{images,metadata,classified}
mkdir -p assets/modules/{heads,bodies,accessories,backgrounds}
mkdir -p assets/palettes
mkdir -p config
print_success "디렉토리 구조 확인 완료"

# 완료
echo ""
echo "=================================="
print_success "설치 완료!"
echo ""
echo -e "  활성화: ${CYAN}source .venv/bin/activate${NC}"
echo -e "  실행:   ${CYAN}pixel-factory --help${NC}"
echo -e "  테스트: ${CYAN}pytest${NC}"
