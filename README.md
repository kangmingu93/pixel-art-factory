![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![Pillow](https://img.shields.io/badge/Pillow-10%2B-yellow)
![Click](https://img.shields.io/badge/Click-8%2B-brightgreen)

# 🎮 Pixel Art Factory

> 도트(픽셀 아트) 이미지 자동 생산 · 편집 · 키워드 생성 · 분류 파이프라인

미리캔버스, 클라우드픽 등 디자인 에셋 마켓에 올릴 픽셀 아트 이미지를 **자동으로 대량 생산**하는 CLI 도구입니다.

---

## 📋 목차

- [주요 기능](#-주요-기능)
- [아키텍처](#️-아키텍처)
- [빠른 시작](#-빠른-시작)
- [사용법](#-사용법)
- [에셋 가이드](#-에셋-가이드)
- [개발자 가이드](#-개발자-가이드)
- [Claude Code 연동](#-claude-code-연동)
- [출력 구조](#-출력-구조)
- [FAQ](#-faq)
- [라이선스](#-라이선스)

---

## ✨ 주요 기능

| 기능 | 설명 |
|------|------|
| 🎨 **자동 생성** | 모듈 에셋(머리/몸/소품/배경)을 랜덤 조합하여 도트 이미지 대량 생성 |
| 🔄 **팔레트 스왑** | 파스텔, 레트로, 네온 등 다양한 팔레트로 색상 변환 |
| ✂️ **이미지 편집** | 리사이즈, 좌우 반전, 밝기/대비 조정 배치 처리 |
| 🏷️ **키워드 생성** | 이미지당 30개 키워드 자동 생성 (한글 + 영문) |
| 📁 **자동 분류** | 카테고리/팔레트/사이즈별 폴더 자동 분류 |
| 📊 **메타데이터** | CSV 형식으로 메타데이터 및 키워드 저장 |
| 🚀 **일일 자동화** | 하나의 명령으로 전체 파이프라인 실행 |

---

## 🏗️ 아키텍처

### 클린 아키텍처

```
┌─────────────────────────────────────────────┐
│              Interface (CLI)                 │  ← Click + Rich
├─────────────────────────────────────────────┤
│              Use Cases                       │  ← 비즈니스 로직
│  Generate │ Edit │ Keywords │ Classify │ Run │
├─────────────────────────────────────────────┤
│              Domain                          │  ← 엔티티 + 인터페이스(ABC)
│  PixelArt │ Palette │ AssetModule │ Keyword  │
├─────────────────────────────────────────────┤
│           Infrastructure                     │  ← 구현체
│  Pillow │ CSV │ FileSystem │ DI Container    │
└─────────────────────────────────────────────┘
```

**의존성 방향:** Interface → UseCase → Domain ← Infrastructure

### SOLID 원칙

- **S**ingle Responsibility: 각 클래스가 하나의 책임만 담당
- **O**pen/Closed: 새 팔레트/카테고리 추가 시 기존 코드 수정 불필요
- **L**iskov Substitution: 모든 구현체가 ABC 인터페이스 완전 대체 가능
- **I**nterface Segregation: ImageProcessor ≠ KeywordGenerator ≠ MetadataWriter
- **D**ependency Inversion: UseCase는 Domain ABC만 참조

### 디렉토리 구조

```
pixel-art-factory/
├── src/pixel_factory/
│   ├── domain/                 # 도메인 레이어
│   │   ├── entities/           # 엔티티 (PixelArt, Palette, AssetModule, KeywordSet)
│   │   ├── interfaces/         # ABC 인터페이스
│   │   └── exceptions/         # 커스텀 예외
│   ├── usecase/                # 유스케이스 레이어
│   │   ├── generate_pixel_art.py
│   │   ├── edit_pixel_art.py
│   │   ├── generate_keywords.py
│   │   ├── classify_assets.py
│   │   └── run_pipeline.py
│   ├── infrastructure/         # 인프라 레이어
│   │   ├── image_processor.py  # Pillow 구현체
│   │   ├── keyword_generator.py
│   │   ├── metadata_writer.py
│   │   ├── asset_loader.py
│   │   ├── asset_classifier.py
│   │   └── container.py        # DI 컨테이너
│   └── interface/cli/          # CLI 레이어
│       └── main.py             # Click 엔트리포인트
├── assets/
│   ├── modules/                # 에셋 모듈 (heads, bodies, accessories, backgrounds)
│   └── palettes/               # 팔레트 JSON
├── config/
│   ├── keyword_rules.json      # 키워드 규칙
│   └── daily_config.yaml       # 일일 자동 생산 설정
├── scripts/                    # 유틸리티 스크립트
├── tests/                      # pytest 테스트
├── output/                     # 생성 결과 (gitignored)
├── pyproject.toml
├── CLAUDE.md
└── README.md
```

---

## 🚀 빠른 시작

### 사전 요구사항

- Python 3.10 이상
- pip

### 설치 방법

```bash
# 1. 저장소 클론
git clone https://github.com/mingu/pixel-art-factory.git
cd pixel-art-factory

# 2. 자동 설정 (권장)
./scripts/setup.sh

# 또는 수동 설치
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 첫 실행

```bash
# 가상환경 활성화
source .venv/bin/activate

# 도움말 확인
pixel-factory --help

# 전체 파이프라인 실행
pixel-factory pipeline --category "동물" --palettes pastel,retro --count 10
```

**실행 결과 예시:**

```
╭─────────────────────────────────────╮
│  🎮 Pixel Art Factory               │
│  도트 이미지 자동 생산 파이프라인      │
╰─────────────────────────────────────╯
🎮 파이프라인 실행 중... ━━━━━━━━━━ 100% 5/5

┏━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 항목       ┃ 결과                          ┃
┡━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 생성된 이미지 │ 10개                         │
│ 키워드 세트  │ 10개                         │
│ 분류 폴더    │ 2개                          │
│ 메타데이터   │ output/metadata/metadata.csv │
│ 키워드 CSV  │ output/metadata/keywords.csv  │
└───────────┴──────────────────────────────┘
```

---

## 📖 사용법

### CLI 명령어 레퍼런스

```bash
# 전체 파이프라인 (generate → edit → keyword → classify)
pixel-factory pipeline --category "동물" --palettes pastel,retro --count 20

# 이미지 생성만
pixel-factory generate --category "음식" --count 10 --sizes 32,64,128

# 이미지 편집 (팔레트 스왑, 반전, 밝기)
pixel-factory edit --input ./output/images/ --palette neon --flip --brightness 1.2

# 키워드 생성
pixel-factory keyword --input ./output/images/ --output ./output/metadata/keywords.csv

# 이미지 분류
pixel-factory classify --input ./output/images/ --output ./output/classified/

# ZIP 내보내기
pixel-factory export --input ./output/ --format zip --platform miricanvas

# 일일 자동 생산
pixel-factory daily --config ./config/daily_config.yaml
```

### 공통 옵션

| 옵션 | 설명 |
|------|------|
| `--verbose, -v` | 상세 로그 출력 |
| `--quiet, -q` | 최소 출력 |
| `--dry-run` | 실제 실행 없이 미리보기 |
| `--project-root` | 프로젝트 루트 경로 지정 |

### 일일 자동 생산 가이드

```bash
# 1. 설정 파일 커스터마이징
vim config/daily_config.yaml

# 2. 스크립트로 실행
./scripts/daily_run.sh "동물" "pastel,retro" 20

# 3. 또는 CLI로 직접 실행
pixel-factory daily --config ./config/daily_config.yaml
```

### 설정 파일 커스터마이징

**config/daily_config.yaml:**

```yaml
category: "동물"
count: 20
palettes:
  - pastel
  - retro
sizes:
  - 32
  - 64
  - 128
edit:
  brightness: 1.0
  contrast: 1.0
  flip: false
```

---

## 🎨 에셋 가이드

### 모듈 에셋 추가

1. 에셋 PNG 파일을 적절한 디렉토리에 추가:

```
assets/modules/
├── heads/          # 8x8 PNG, 투명 배경
├── bodies/         # 8x8 PNG, 투명 배경
├── accessories/    # 4x4 PNG, 투명 배경
└── backgrounds/    # 32x32 PNG
```

2. 파일명 규칙: `{설명}.png` (예: `head_bunny.png`)
3. 모든 에셋은 RGBA 모드, 투명 배경 PNG

### 팔레트 추가

`assets/palettes/palettes.json`에 새 팔레트 추가:

```json
{
  "name": "my_palette",
  "colors": [
    {"r": 255, "g": 100, "b": 100},
    {"r": 100, "g": 255, "b": 100},
    {"r": 100, "g": 100, "b": 255}
  ]
}
```

### 키워드 규칙 커스터마이징

`config/keyword_rules.json`에서 카테고리, 감성, 용도 키워드를 수정:

```json
{
  "categories": {
    "새카테고리": {
      "ko": ["키워드1", "키워드2", ...],
      "en": ["keyword1", "keyword2", ...]
    }
  }
}
```

---

## 🔧 개발자 가이드

### 새 유스케이스 추가

1. `src/pixel_factory/usecase/` 에 새 파일 생성
2. 도메인 인터페이스만 참조 (인프라 직접 참조 금지)
3. `usecase/__init__.py` 에 export 추가
4. CLI 명령어 추가 (`interface/cli/main.py`)

### 새 인프라 구현체 추가

1. 도메인 인터페이스(ABC) 상속
2. `infrastructure/` 에 구현체 파일 생성
3. `container.py` 에 바인딩 추가

### 테스트 실행

```bash
# 전체 테스트
pytest

# 단위 테스트만
pytest tests/unit/ -v

# 통합 테스트만
pytest tests/integration/ -v

# 커버리지 포함
pytest --cov=pixel_factory --cov-report=term-missing
```

---

## 🤖 Claude Code 연동

### oh-my-claudecode Pipeline 모드

```bash
# Claude Code에서 직접 실행
claude "pixel-factory pipeline --category 동물 --palettes pastel,retro --count 20"
```

### 일일 자동화 프롬프트 예시

```
오늘의 픽셀 아트를 생성해줘:
- 카테고리: 음식
- 팔레트: pastel, neon
- 개수: 30
- 사이즈: 32, 64, 128
전체 파이프라인으로 실행하고, 결과를 요약해줘.
```

---

## 📊 출력 구조

```
output/
├── images/                    # 생성된 이미지
│   ├── 동물_pastel_32x32_a1b2c3d4.png
│   └── ...
├── metadata/
│   ├── metadata_2025-01-15.csv   # 메타데이터
│   └── keywords.csv              # 키워드
└── classified/                   # 분류 결과
    ├── 동물/
    │   ├── pastel/
    │   └── retro/
    └── summary.json
```

### metadata.csv 스키마

| 컬럼 | 설명 |
|------|------|
| filename | 이미지 파일명 |
| category | 카테고리 |
| palette | 팔레트 이름 |
| size | 이미지 크기 |
| keywords_ko | 한글 키워드 (쉼표 구분) |
| keywords_en | 영문 키워드 (쉼표 구분) |
| created_at | 생성 시각 |

---

## ❓ FAQ

**Q: 지원하는 이미지 크기는?**
A: 4x4 ~ 1024x1024 픽셀. 도트 아트 특성상 32, 64, 128 픽셀을 권장합니다.

**Q: 팔레트는 몇 개까지 추가할 수 있나요?**
A: 제한 없습니다. `assets/palettes/palettes.json`에 자유롭게 추가하세요.

**Q: 키워드가 30개보다 적게 생성되나요?**
A: 중복 제거 후 30개를 채우지 못하면 가능한 만큼만 생성됩니다.

**Q: 상업적 용도로 사용 가능한가요?**
A: 네, MIT 라이선스입니다. 생성된 에셋의 저작권은 사용자에게 있습니다.

---

## 📄 라이선스

MIT License - 자유롭게 사용, 수정, 배포할 수 있습니다.

---

Made with 🎮 by mingu | Powered by [Claude Code](https://claude.com/claude-code)
