"""
에셋 분류 유스케이스 모듈.

생성된 픽셀 아트 이미지를 카테고리/팔레트별로 분류하여
폴더 구조로 정리하는 비즈니스 로직을 구현한다.

@since 1.0.0
@see AssetClassifier
"""
from __future__ import annotations

import logging
from pathlib import Path

from pixel_factory.domain.entities import PixelArt
from pixel_factory.domain.interfaces import AssetClassifier

logger = logging.getLogger(__name__)


class ClassifyAssets:
    """
    에셋 분류 유스케이스.

    생성된 이미지를 카테고리/팔레트별로 분류하여 지정된 출력 디렉토리에 저장한다.

    @param asset_classifier 에셋 분류 인터페이스
    @since 1.0.0
    """

    def __init__(self, asset_classifier: AssetClassifier) -> None:
        self._asset_classifier = asset_classifier

    def execute(
        self,
        images: list[PixelArt],
        filenames: list[str],
        output_dir: Path,
    ) -> dict[str, list[str]]:
        """
        이미지들을 분류한다.

        @param images 분류할 PixelArt 목록
        @param filenames 이미지 파일명 목록
        @param output_dir 분류 출력 디렉토리
        @return 분류 결과 딕셔너리
        """
        logger.info(f"에셋 분류 시작: {len(images)}개 이미지 → {output_dir}")
        result = self._asset_classifier.classify(images, filenames, output_dir)
        logger.info(f"에셋 분류 완료: {len(result)}개 폴더 생성")
        return result
