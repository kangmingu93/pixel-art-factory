# Pixel Art Factory - Claude Code 프로젝트 설정

## 프로젝트 개요
도트(픽셀 아트) 이미지 자동 생산/편집/키워드 생성/분류 파이프라인

## 기술 스택
- Python 3.10+
- Pillow + NumPy (이미지 처리)
- Click (CLI)
- Rich (터미널 UI)
- pytest (테스트)

## 아키텍처
클린 아키텍처 + SOLID 원칙
- domain/ : 엔티티, 인터페이스(ABC), 예외
- usecase/ : 비즈니스 유스케이스
- infrastructure/ : Pillow, CSV, 파일시스템 구현체
- interface/cli/ : Click CLI

## 코딩 규칙
- KDoc 스타일 한글 주석
- f-string 사용 (format() 금지)
- dataclass 활용
- 매직 넘버 금지 → 상수 사용
- 커스텀 예외 클래스 사용
- logging 모듈 사용 (print 금지)
- CLI 출력은 Rich 사용

## 빌드 및 실행
```bash
pip install -e ".[dev]"
pixel-factory --help
pytest
```

## 테스트
```bash
pytest tests/ -v
```
