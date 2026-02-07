"""
픽셀 아트 생성 유스케이스 모듈.

에셋 모듈들을 조합하여 새로운 픽셀 아트 이미지를 생성하는 비즈니스 로직을 구현한다.
z_index 순서로 레이어를 합성하여 완성된 이미지를 만든다.

@since 1.0.0
@see ImageProcessor
@see AssetLoader
"""
from __future__ import annotations

import logging
import random
import uuid
from itertools import product
from pathlib import Path

import numpy as np

from pixel_factory.domain.entities import AssetModule, ModuleType, Palette, PixelArt
from pixel_factory.domain.interfaces import AssetLoader, ImageProcessor

logger = logging.getLogger(__name__)

# 기본 캔버스 크기
DEFAULT_CANVAS_SIZE = 32


class GeneratePixelArt:
    """
    픽셀 아트 생성 유스케이스.

    에셋 모듈들을 로드하고 조합하여 지정된 수만큼의 픽셀 아트를 생성한다.
    카테고리, 팔레트, 사이즈 조합으로 다양한 변형을 만들어낸다.

    @param image_processor 이미지 처리 인터페이스
    @param asset_loader 에셋 로더 인터페이스
    @since 1.0.0
    """

    def __init__(self, image_processor: ImageProcessor, asset_loader: AssetLoader) -> None:
        self._image_processor = image_processor
        self._asset_loader = asset_loader

    def execute(
        self,
        category: str,
        count: int,
        palettes: list[Palette],
        sizes: list[int],
        asset_dir: Path,
    ) -> list[PixelArt]:
        """
        픽셀 아트를 생성한다.

        @param category 이미지 카테고리
        @param count 생성할 이미지 수
        @param palettes 적용할 팔레트 목록
        @param sizes 생성할 사이즈 목록
        @param asset_dir 에셋 디렉토리 경로
        @return 생성된 PixelArt 목록
        """
        logger.info(f"픽셀 아트 생성 시작: category={category}, count={count}")

        # 에셋 모듈 로드
        all_modules = self._asset_loader.load_modules(asset_dir)
        heads = [m for m in all_modules if m.module_type == ModuleType.HEAD]
        bodies = [m for m in all_modules if m.module_type == ModuleType.BODY]
        accessories = [m for m in all_modules if m.module_type == ModuleType.ACCESSORY]
        backgrounds = [m for m in all_modules if m.module_type == ModuleType.BACKGROUND]

        if not heads or not bodies:
            logger.warning("필수 에셋(heads, bodies)이 부족합니다. 사용 가능한 에셋으로 진행합니다.")

        results: list[PixelArt] = []

        for i in range(count):
            # 랜덤 조합 선택
            head = random.choice(heads) if heads else None
            body = random.choice(bodies) if bodies else None
            accessory = random.choice(accessories) if accessories and random.random() > 0.3 else None
            background = random.choice(backgrounds) if backgrounds else None

            # 사이즈와 팔레트 순환 선택
            size = sizes[i % len(sizes)]
            palette = palettes[i % len(palettes)]

            # 레이어 합성
            layers: list[AssetModule] = []
            if background:
                layers.append(background)
            if body:
                layers.append(body)
            if head:
                layers.append(head)
            if accessory:
                layers.append(accessory)

            canvas_size = (size, size)
            pixels = self._image_processor.compose_layers(layers, canvas_size)

            pixel_art = PixelArt(
                width=size,
                height=size,
                pixels=pixels,
                palette=palette,
                category=category,
            )
            results.append(pixel_art)
            logger.debug(f"이미지 생성 [{i + 1}/{count}]: {size}x{size}, palette={palette.name}")

        logger.info(f"픽셀 아트 생성 완료: {len(results)}개")
        return results
