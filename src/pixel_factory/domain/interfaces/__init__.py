"""
픽셀 아트 팩토리 도메인 인터페이스 패키지.

인프라스트럭처 계층의 구현체가 따라야 하는 추상 인터페이스를 정의한다.
유스케이스는 이 인터페이스만 참조하며, 구체적인 구현에 의존하지 않는다.

@since 1.0.0
"""
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np

from pixel_factory.domain.entities.keyword_set import KeywordSet
from pixel_factory.domain.entities.palette import Palette
from pixel_factory.domain.entities.pixel_art import PixelArt
from pixel_factory.domain.entities.asset_module import AssetModule


class ImageProcessor(ABC):
    """
    이미지 처리를 위한 추상 인터페이스.

    픽셀 아트 이미지의 합성, 팔레트 스왑, 리사이즈, 변환 등의
    이미지 처리 기능을 정의한다.

    @since 1.0.0
    @see PillowImageProcessor
    """

    @abstractmethod
    def compose_layers(self, modules: list[AssetModule], canvas_size: tuple[int, int]) -> np.ndarray:
        """
        여러 에셋 모듈을 z_index 순서로 레이어 합성한다.

        @param modules 합성할 에셋 모듈 목록
        @param canvas_size 캔버스 크기 (width, height)
        @return 합성된 RGBA numpy 배열
        """
        ...

    @abstractmethod
    def apply_palette_swap(self, pixels: np.ndarray, color_map: dict[tuple[int, int, int, int], tuple[int, int, int, int]]) -> np.ndarray:
        """
        색상 매핑 테이블을 적용하여 팔레트를 스왑한다.

        @param pixels 원본 RGBA numpy 배열
        @param color_map 원본 → 대상 색상 매핑 딕셔너리
        @return 팔레트가 변환된 numpy 배열
        """
        ...

    @abstractmethod
    def resize_nearest(self, pixels: np.ndarray, new_size: tuple[int, int]) -> np.ndarray:
        """
        nearest neighbor 보간법으로 리사이즈한다.

        @param pixels 원본 RGBA numpy 배열
        @param new_size 새 크기 (width, height)
        @return 리사이즈된 numpy 배열
        """
        ...

    @abstractmethod
    def adjust_brightness(self, pixels: np.ndarray, factor: float) -> np.ndarray:
        """
        이미지 밝기를 조정한다.

        @param pixels 원본 RGBA numpy 배열
        @param factor 밝기 배수 (1.0 = 원본, >1.0 밝게, <1.0 어둡게)
        @return 밝기 조정된 numpy 배열
        """
        ...

    @abstractmethod
    def adjust_contrast(self, pixels: np.ndarray, factor: float) -> np.ndarray:
        """
        이미지 대비를 조정한다.

        @param pixels 원본 RGBA numpy 배열
        @param factor 대비 배수 (1.0 = 원본)
        @return 대비 조정된 numpy 배열
        """
        ...

    @abstractmethod
    def save_png(self, pixels: np.ndarray, path: Path) -> None:
        """
        numpy 배열을 PNG 파일로 저장한다.

        @param pixels RGBA numpy 배열
        @param path 저장할 파일 경로
        """
        ...

    @abstractmethod
    def load_png(self, path: Path) -> np.ndarray:
        """
        PNG 파일을 numpy 배열로 로드한다.

        @param path PNG 파일 경로
        @return RGBA numpy 배열
        """
        ...


class KeywordGenerator(ABC):
    """
    키워드 생성을 위한 추상 인터페이스.

    픽셀 아트 이미지의 카테고리, 팔레트, 스타일 정보를 기반으로
    검색용 키워드를 자동 생성하는 기능을 정의한다.

    @since 1.0.0
    @see RuleKeywordGenerator
    """

    @abstractmethod
    def generate(self, pixel_art_id: str, category: str, palette_name: str, size: int) -> KeywordSet:
        """
        픽셀 아트에 대한 키워드 세트를 생성한다.

        @param pixel_art_id 픽셀 아트 식별자
        @param category 이미지 카테고리
        @param palette_name 적용된 팔레트 이름
        @param size 이미지 크기 (가로 기준)
        @return 생성된 키워드 세트
        """
        ...


class MetadataWriter(ABC):
    """
    메타데이터 저장을 위한 추상 인터페이스.

    생성된 이미지의 메타데이터와 키워드를 CSV 등의 형식으로
    저장하는 기능을 정의한다.

    @since 1.0.0
    @see CsvMetadataWriter
    """

    @abstractmethod
    def write_metadata(
        self,
        output_dir: Path,
        entries: list[dict[str, str]],
    ) -> Path:
        """
        메타데이터 항목들을 파일로 저장한다.

        @param output_dir 출력 디렉토리
        @param entries 메타데이터 항목 리스트
        @return 생성된 메타데이터 파일 경로
        """
        ...

    @abstractmethod
    def write_keywords_csv(
        self,
        output_path: Path,
        keyword_entries: list[dict[str, str]],
    ) -> Path:
        """
        키워드 항목들을 CSV 파일로 저장한다.

        @param output_path 출력 파일 경로
        @param keyword_entries 키워드 항목 리스트
        @return 생성된 CSV 파일 경로
        """
        ...


class AssetLoader(ABC):
    """
    에셋 로딩을 위한 추상 인터페이스.

    파일 시스템에서 에셋 모듈 PNG 파일들을 로드하는 기능을 정의한다.

    @since 1.0.0
    @see AssetModule
    """

    @abstractmethod
    def load_modules(self, asset_dir: Path, module_type_filter: str | None = None) -> list[AssetModule]:
        """
        지정된 디렉토리에서 에셋 모듈들을 로드한다.

        @param asset_dir 에셋 디렉토리 경로
        @param module_type_filter 특정 모듈 유형만 필터링 (선택)
        @return 로드된 에셋 모듈 목록
        """
        ...


class AssetClassifier(ABC):
    """
    에셋 분류를 위한 추상 인터페이스.

    생성된 이미지를 카테고리/팔레트/사이즈별로 분류하여
    폴더 구조를 생성하는 기능을 정의한다.

    @since 1.0.0
    """

    @abstractmethod
    def classify(
        self,
        images: list[PixelArt],
        filenames: list[str],
        output_dir: Path,
    ) -> dict[str, list[str]]:
        """
        이미지들을 분류하여 폴더 구조로 정리한다.

        @param images 분류할 PixelArt 목록
        @param filenames 이미지 파일명 목록
        @param output_dir 분류 출력 디렉토리
        @return 분류 결과 딕셔너리 (폴더 경로 → 파일명 목록)
        """
        ...
