"""
키워드 생성 유스케이스 모듈.

픽셀 아트 이미지에 대한 검색용 키워드를 자동 생성하는 비즈니스 로직을 구현한다.
이미지당 30개의 키워드를 6개 그룹으로 구조화하여 생성한다.

@since 1.0.0
@see KeywordGenerator
"""
from __future__ import annotations

import logging

from pixel_factory.domain.entities import KeywordSet, PixelArt
from pixel_factory.domain.interfaces import KeywordGenerator

logger = logging.getLogger(__name__)


class GenerateKeywords:
    """
    키워드 생성 유스케이스.

    이미지 목록에 대해 키워드를 배치 생성한다.
    실패한 이미지는 스킵하고 빈 KeywordSet으로 대체한다.

    @param keyword_generator 키워드 생성 인터페이스
    @since 1.0.0
    """

    def __init__(self, keyword_generator: KeywordGenerator) -> None:
        self._keyword_generator = keyword_generator

    def execute(
        self,
        images: list[PixelArt],
        filenames: list[str],
    ) -> list[KeywordSet]:
        """
        이미지 목록에 대한 키워드를 배치 생성한다.

        @param images 키워드를 생성할 PixelArt 목록
        @param filenames 이미지 파일명 목록 (pixel_art_id로 사용)
        @return 생성된 KeywordSet 목록
        """
        logger.info(f"키워드 생성 시작: {len(images)}개 이미지")
        results: list[KeywordSet] = []

        for i, (pixel_art, filename) in enumerate(zip(images, filenames)):
            try:
                palette_name = pixel_art.palette.name if pixel_art.palette else "default"
                keyword_set = self._keyword_generator.generate(
                    pixel_art_id=filename,
                    category=pixel_art.category,
                    palette_name=palette_name,
                    size=pixel_art.width,
                )
                results.append(keyword_set)
                logger.debug(f"키워드 생성 [{i + 1}/{len(images)}]: {filename} ({keyword_set.keyword_count}개)")

            except Exception as e:
                logger.error(f"키워드 생성 실패 [{i + 1}/{len(images)}]: {filename} - {e}")
                results.append(KeywordSet(pixel_art_id=filename))

        logger.info(f"키워드 생성 완료: {len(results)}개")
        return results
