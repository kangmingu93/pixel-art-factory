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

MIN_PYTHON_MINOR=10
VENV_PYTHON=".venv/bin/python"
INSTALL_LOG="$(mktemp -t pixel-factory-setup)"

# 주어진 인터프리터가 Python 3.10 이상인지 확인
is_supported_python() {
    "$1" -c "import sys; sys.exit(0 if sys.version_info >= (3, $MIN_PYTHON_MINOR) else 1)" &> /dev/null
}

# 3.10 이상인 python 실행 파일을 찾는다 (시스템 python3가 3.9인 macOS 대응)
find_python() {
    for candidate in python3.13 python3.12 python3.11 python3.10 python3; do
        if command -v "$candidate" &> /dev/null && is_supported_python "$candidate"; then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}

# 가상환경 생성
if [ "$FORCE" = true ] && [ -d ".venv" ]; then
    print_warning "기존 가상환경을 삭제합니다..."
    rm -rf .venv
fi

if [ -d ".venv" ] && ! is_supported_python "$VENV_PYTHON"; then
    print_error "기존 .venv의 Python이 3.$MIN_PYTHON_MINOR 미만이거나 손상되었습니다. --force로 재설치하세요."
    exit 1
fi

if [ ! -d ".venv" ]; then
    echo "🔧 가상환경 생성 중..."
    if PYTHON_BIN=$(find_python); then
        "$PYTHON_BIN" -m venv .venv
    elif command -v uv &> /dev/null; then
        uv venv --python "3.12" .venv
    else
        print_error "Python 3.$MIN_PYTHON_MINOR 이상이 필요합니다. (현재 python3: $(python3 --version 2>&1 || echo '없음'))"
        echo "  설치: brew install python@3.12  또는  brew install uv"
        exit 1
    fi
    print_success "가상환경 생성 완료"
else
    print_success "가상환경이 이미 존재합니다"
fi

PYTHON_VERSION=$("$VENV_PYTHON" --version 2>&1 | awk '{print $2}')
echo -e "Python 버전: ${CYAN}$PYTHON_VERSION${NC}"

# 의존성 설치 (uv로 만든 venv에는 pip이 없으므로 uv 우선, 실패 시 로그 출력)
echo "📦 의존성 설치 중..."
if command -v uv &> /dev/null; then
    INSTALL_CMD=(uv pip install --python "$VENV_PYTHON" -e ".[dev]")
else
    "$VENV_PYTHON" -m pip install --upgrade pip > "$INSTALL_LOG" 2>&1 || true
    INSTALL_CMD=("$VENV_PYTHON" -m pip install -e ".[dev]")
fi

if ! "${INSTALL_CMD[@]}" >> "$INSTALL_LOG" 2>&1; then
    print_error "의존성 설치 실패. 로그:"
    tail -n 20 "$INSTALL_LOG"
    exit 1
fi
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
