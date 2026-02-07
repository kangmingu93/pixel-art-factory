"""
의존성 주입 컨테이너 모듈.

설정 기반으로 인프라 구현체를 자동 바인딩하는 간단한 DI 컨테이너를 제공한다.

@since 1.0.0
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pixel_factory.domain.interfaces import (
    AssetClassifier,
    AssetLoader,
    ImageProcessor,
    KeywordGenerator,
    MetadataWriter,
)
from pixel_factory.infrastructure.asset_classifier import FileSystemAssetClassifier
from pixel_factory.infrastructure.asset_loader import FileSystemAssetLoader
from pixel_factory.infrastructure.image_processor import PillowImageProcessor
from pixel_factory.infrastructure.keyword_generator import RuleKeywordGenerator
from pixel_factory.infrastructure.metadata_writer import CsvMetadataWriter

logger = logging.getLogger(__name__)

# 기본 프로젝트 경로 상수
DEFAULT_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DEFAULT_ASSET_DIR = DEFAULT_PROJECT_ROOT / "assets" / "modules"
DEFAULT_PALETTE_PATH = DEFAULT_PROJECT_ROOT / "assets" / "palettes" / "palettes.json"
DEFAULT_RULES_PATH = DEFAULT_PROJECT_ROOT / "config" / "keyword_rules.json"
DEFAULT_OUTPUT_DIR = DEFAULT_PROJECT_ROOT / "output"


@dataclass
class Container:
    """
    의존성 주입 컨테이너.

    인프라 구현체들을 생성하고 관리하는 간단한 서비스 로케이터 패턴 구현체.
    설정값에 따라 적절한 구현체를 바인딩한다.

    @param project_root 프로젝트 루트 경로
    @param asset_dir 에셋 디렉토리 경로
    @param rules_path 키워드 규칙 파일 경로
    @param output_dir 출력 디렉토리 경로
    @since 1.0.0
    """
    project_root: Path = DEFAULT_PROJECT_ROOT
    asset_dir: Path = DEFAULT_ASSET_DIR
    rules_path: Path = DEFAULT_RULES_PATH
    output_dir: Path = DEFAULT_OUTPUT_DIR
    _instances: dict[str, Any] = field(default_factory=dict, repr=False)

    def image_processor(self) -> ImageProcessor:
        """이미지 프로세서 인스턴스를 반환한다."""
        if "image_processor" not in self._instances:
            self._instances["image_processor"] = PillowImageProcessor()
        return self._instances["image_processor"]

    def keyword_generator(self) -> KeywordGenerator:
        """키워드 생성기 인스턴스를 반환한다."""
        if "keyword_generator" not in self._instances:
            self._instances["keyword_generator"] = RuleKeywordGenerator(self.rules_path)
        return self._instances["keyword_generator"]

    def metadata_writer(self) -> MetadataWriter:
        """메타데이터 작성기 인스턴스를 반환한다."""
        if "metadata_writer" not in self._instances:
            self._instances["metadata_writer"] = CsvMetadataWriter()
        return self._instances["metadata_writer"]

    def asset_loader(self) -> AssetLoader:
        """에셋 로더 인스턴스를 반환한다."""
        if "asset_loader" not in self._instances:
            self._instances["asset_loader"] = FileSystemAssetLoader()
        return self._instances["asset_loader"]

    def asset_classifier(self) -> AssetClassifier:
        """에셋 분류기 인스턴스를 반환한다."""
        if "asset_classifier" not in self._instances:
            self._instances["asset_classifier"] = FileSystemAssetClassifier()
        return self._instances["asset_classifier"]
