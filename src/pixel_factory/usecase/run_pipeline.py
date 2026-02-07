"""
전체 파이프라인 실행 유스케이스 모듈.

Generate → Edit → Keywords → Classify 전체 워크플로우를
순차적으로 실행하는 비즈니스 로직을 구현한다.

@since 1.0.0
"""
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from pixel_factory.domain.entities import KeywordSet, Palette, PixelArt
from pixel_factory.domain.interfaces import (
    AssetClassifier,
    AssetLoader,
    ImageProcessor,
    KeywordGenerator,
    MetadataWriter,
)
from pixel_factory.usecase.classify_assets import ClassifyAssets
from pixel_factory.usecase.edit_pixel_art import EditOptions, EditPixelArt
from pixel_factory.usecase.generate_keywords import GenerateKeywords
from pixel_factory.usecase.generate_pixel_art import GeneratePixelArt

logger = logging.getLogger(__name__)


@dataclass
class PipelineConfig:
    """
    파이프라인 실행 설정.

    @param category 이미지 카테고리
    @param count 생성할 이미지 수
    @param palettes 적용할 팔레트 목록
    @param sizes 생성할 사이즈 목록
    @param asset_dir 에셋 디렉토리 경로
    @param output_dir 출력 디렉토리 경로
    @param edit_options 편집 옵션 (None이면 편집 스킵)
    @since 1.0.0
    """
    category: str
    count: int
    palettes: list[Palette]
    sizes: list[int]
    asset_dir: Path
    output_dir: Path
    edit_options: EditOptions | None = None


@dataclass
class PipelineResult:
    """
    파이프라인 실행 결과.

    @param images 생성된 이미지 목록
    @param filenames 이미지 파일명 목록
    @param keywords 생성된 키워드 목록
    @param classification 분류 결과
    @param metadata_path 메타데이터 파일 경로
    @param keywords_path 키워드 CSV 파일 경로
    @param errors 발생한 오류 목록
    @since 1.0.0
    """
    images: list[PixelArt] = field(default_factory=list)
    filenames: list[str] = field(default_factory=list)
    keywords: list[KeywordSet] = field(default_factory=list)
    classification: dict[str, list[str]] = field(default_factory=dict)
    metadata_path: Path | None = None
    keywords_path: Path | None = None
    errors: list[str] = field(default_factory=list)

    @property
    def success_count(self) -> int:
        """성공적으로 생성된 이미지 수를 반환한다."""
        return len(self.images)


class RunFullPipeline:
    """
    전체 파이프라인 실행 유스케이스.

    Generate → Edit → Keywords → Classify → Metadata 순서로 실행하며,
    각 단계의 결과를 다음 단계에 전달한다.
    개별 이미지 오류 시 해당 이미지만 스킵하고 계속 진행한다.

    @param image_processor 이미지 처리 인터페이스
    @param asset_loader 에셋 로더 인터페이스
    @param keyword_generator 키워드 생성 인터페이스
    @param asset_classifier 에셋 분류 인터페이스
    @param metadata_writer 메타데이터 작성 인터페이스
    @since 1.0.0
    """

    def __init__(
        self,
        image_processor: ImageProcessor,
        asset_loader: AssetLoader,
        keyword_generator: KeywordGenerator,
        asset_classifier: AssetClassifier,
        metadata_writer: MetadataWriter,
    ) -> None:
        self._generate_uc = GeneratePixelArt(image_processor, asset_loader)
        self._edit_uc = EditPixelArt(image_processor)
        self._keywords_uc = GenerateKeywords(keyword_generator)
        self._classify_uc = ClassifyAssets(asset_classifier)
        self._metadata_writer = metadata_writer
        self._image_processor = image_processor

    def execute(
        self,
        config: PipelineConfig,
        progress_callback: callable | None = None,
    ) -> PipelineResult:
        """
        전체 파이프라인을 실행한다.

        @param config 파이프라인 설정
        @param progress_callback 진행률 콜백 함수 (단계명, 진행률)
        @return 파이프라인 실행 결과
        """
        result = PipelineResult()

        try:
            # Step 1: Generate
            if progress_callback:
                progress_callback("generate", 0.0)
            logger.info("=== Step 1: 이미지 생성 ===")
            images = self._generate_uc.execute(
                category=config.category,
                count=config.count,
                palettes=config.palettes,
                sizes=config.sizes,
                asset_dir=config.asset_dir,
            )

            # 파일명 생성
            filenames: list[str] = []
            for i, img in enumerate(images):
                palette_name = img.palette.name if img.palette else "default"
                filename = f"{config.category}_{palette_name}_{img.width}x{img.height}_{uuid.uuid4().hex[:8]}.png"
                filenames.append(filename)

            # 이미지 저장
            images_dir = config.output_dir / "images"
            images_dir.mkdir(parents=True, exist_ok=True)
            for img, fname in zip(images, filenames):
                self._image_processor.save_png(img.pixels, images_dir / fname)

            result.images = images
            result.filenames = filenames

            if progress_callback:
                progress_callback("generate", 1.0)

            # Step 2: Edit (선택)
            if config.edit_options:
                if progress_callback:
                    progress_callback("edit", 0.0)
                logger.info("=== Step 2: 이미지 편집 ===")
                result.images = self._edit_uc.execute(images, config.edit_options)
                if progress_callback:
                    progress_callback("edit", 1.0)

            # Step 3: Keywords
            if progress_callback:
                progress_callback("keywords", 0.0)
            logger.info("=== Step 3: 키워드 생성 ===")
            result.keywords = self._keywords_uc.execute(result.images, result.filenames)
            if progress_callback:
                progress_callback("keywords", 1.0)

            # Step 4: Classify
            if progress_callback:
                progress_callback("classify", 0.0)
            logger.info("=== Step 4: 에셋 분류 ===")
            classified_dir = config.output_dir / "classified"
            result.classification = self._classify_uc.execute(
                result.images, result.filenames, classified_dir
            )
            if progress_callback:
                progress_callback("classify", 1.0)

            # Step 5: Metadata
            if progress_callback:
                progress_callback("metadata", 0.0)
            logger.info("=== Step 5: 메타데이터 저장 ===")
            metadata_dir = config.output_dir / "metadata"

            # 메타데이터 엔트리 생성
            metadata_entries = []
            keyword_entries = []
            for img, fname, kw in zip(result.images, result.filenames, result.keywords):
                palette_name = img.palette.name if img.palette else "default"
                metadata_entries.append({
                    "filename": fname,
                    "category": img.category,
                    "palette": palette_name,
                    "size": f"{img.width}x{img.height}",
                    "keywords_ko": kw.all_keywords_ko,
                    "keywords_en": kw.all_keywords_en,
                    "created_at": img.created_at.isoformat(),
                })
                keyword_entries.append({
                    "filename": fname,
                    "keywords_ko": kw.all_keywords_ko,
                    "keywords_en": kw.all_keywords_en,
                })

            result.metadata_path = self._metadata_writer.write_metadata(metadata_dir, metadata_entries)
            keywords_csv_path = config.output_dir / "metadata" / "keywords.csv"
            result.keywords_path = self._metadata_writer.write_keywords_csv(keywords_csv_path, keyword_entries)

            if progress_callback:
                progress_callback("metadata", 1.0)

            logger.info(f"=== 파이프라인 완료: {result.success_count}개 이미지 생성 ===")

        except Exception as e:
            error_msg = f"파이프라인 오류: {e}"
            logger.error(error_msg)
            result.errors.append(error_msg)

        return result
