"""
픽셀 아트 편집 유스케이스 모듈.

기존 픽셀 아트에 팔레트 스왑, 리사이즈, 좌우 반전, 밝기/대비 조정 등의
편집 작업을 배치로 수행하는 비즈니스 로직을 구현한다.

@since 1.0.0
@see ImageProcessor
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from pixel_factory.domain.entities import Palette, PixelArt
from pixel_factory.domain.interfaces import ImageProcessor

logger = logging.getLogger(__name__)

# 기본 밝기/대비 팩터 (변경 없음)
DEFAULT_FACTOR = 1.0


@dataclass
class EditOptions:
    """
    편집 옵션을 나타내는 데이터 클래스.

    @param target_palette 변환할 대상 팔레트 (None이면 스왑 안 함)
    @param resize_width 리사이즈 가로 크기 (None이면 리사이즈 안 함)
    @param resize_height 리사이즈 세로 크기
    @param flip_horizontal 좌우 반전 여부
    @param brightness 밝기 배수 (1.0 = 원본)
    @param contrast 대비 배수 (1.0 = 원본)
    @since 1.0.0
    """
    target_palette: Palette | None = None
    resize_width: int | None = None
    resize_height: int | None = None
    flip_horizontal: bool = False
    brightness: float = DEFAULT_FACTOR
    contrast: float = DEFAULT_FACTOR


class EditPixelArt:
    """
    픽셀 아트 편집 유스케이스.

    하나 이상의 이미지에 대해 편집 작업을 배치로 수행한다.
    각 편집 작업은 순차적으로 적용되며, 실패한 이미지는 스킵한다.

    @param image_processor 이미지 처리 인터페이스
    @since 1.0.0
    """

    def __init__(self, image_processor: ImageProcessor) -> None:
        self._image_processor = image_processor

    def execute(self, images: list[PixelArt], options: EditOptions) -> list[PixelArt]:
        """
        이미지 목록에 편집 옵션을 배치 적용한다.

        @param images 편집할 PixelArt 목록
        @param options 편집 옵션
        @return 편집된 PixelArt 목록
        """
        logger.info(f"픽셀 아트 편집 시작: {len(images)}개 이미지")
        results: list[PixelArt] = []

        for i, pixel_art in enumerate(images):
            try:
                edited = pixel_art

                # 팔레트 스왑
                if options.target_palette and edited.palette:
                    edited = edited.swap_palette(options.target_palette)

                # 좌우 반전
                if options.flip_horizontal:
                    edited = edited.flip_horizontal()

                # 밝기 조정
                if options.brightness != DEFAULT_FACTOR:
                    new_pixels = self._image_processor.adjust_brightness(
                        edited.pixels, options.brightness
                    )
                    edited = PixelArt(
                        width=edited.width,
                        height=edited.height,
                        pixels=new_pixels,
                        palette=edited.palette,
                        category=edited.category,
                        created_at=edited.created_at,
                    )

                # 대비 조정
                if options.contrast != DEFAULT_FACTOR:
                    new_pixels = self._image_processor.adjust_contrast(
                        edited.pixels, options.contrast
                    )
                    edited = PixelArt(
                        width=edited.width,
                        height=edited.height,
                        pixels=new_pixels,
                        palette=edited.palette,
                        category=edited.category,
                        created_at=edited.created_at,
                    )

                # 리사이즈
                if options.resize_width and options.resize_height:
                    edited = edited.resize(options.resize_width, options.resize_height)

                results.append(edited)
                logger.debug(f"편집 완료 [{i + 1}/{len(images)}]")

            except Exception as e:
                logger.error(f"편집 실패 [{i + 1}/{len(images)}]: {e}")
                results.append(pixel_art)  # 원본 유지

        logger.info(f"픽셀 아트 편집 완료: {len(results)}개")
        return results
