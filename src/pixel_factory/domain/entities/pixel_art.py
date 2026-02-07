"""
픽셀 아트 이미지를 나타내는 도메인 엔티티 모듈.

도트 이미지의 핵심 비즈니스 규칙과 불변 조건을 정의한다.
모든 이미지 변환 메서드는 불변 객체 원칙에 따라 새로운 인스턴스를 반환한다.

@since 1.0.0
@see AssetModule
@see Palette
"""
from __future__ import annotations

import io
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

import numpy as np
from PIL import Image

from pixel_factory.domain.entities.palette import Palette
from pixel_factory.domain.exceptions import InvalidImageSizeError, PaletteSwapError

logger = logging.getLogger(__name__)

# 최소/최대 이미지 크기 (픽셀)
MIN_IMAGE_SIZE = 4
MAX_IMAGE_SIZE = 1024
# RGBA 채널 수
RGBA_CHANNELS = 4


@dataclass(frozen=True)
class PixelArt:
    """
    단일 픽셀 아트 이미지를 나타내는 엔티티.

    도트 이미지의 픽셀 데이터, 팔레트, 메타데이터를 캡슐화하며,
    이미지 변환 관련 비즈니스 로직을 제공한다.

    @param width 이미지 가로 크기 (픽셀)
    @param height 이미지 세로 크기 (픽셀)
    @param pixels 2D 픽셀 배열 (RGBA)
    @param palette 적용된 색상 팔레트
    @param category 이미지 카테고리
    @param created_at 생성 시각
    @since 1.0.0
    """
    width: int
    height: int
    pixels: np.ndarray = field(repr=False)
    palette: Palette | None = None
    category: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        """엔티티 생성 후 불변 조건을 검증한다."""
        if self.width < MIN_IMAGE_SIZE or self.height < MIN_IMAGE_SIZE:
            raise InvalidImageSizeError(
                f"이미지 크기는 최소 {MIN_IMAGE_SIZE}x{MIN_IMAGE_SIZE} 이상이어야 합니다: "
                f"{self.width}x{self.height}"
            )
        if self.width > MAX_IMAGE_SIZE or self.height > MAX_IMAGE_SIZE:
            raise InvalidImageSizeError(
                f"이미지 크기는 최대 {MAX_IMAGE_SIZE}x{MAX_IMAGE_SIZE} 이하여야 합니다: "
                f"{self.width}x{self.height}"
            )

    def swap_palette(self, target_palette: Palette) -> PixelArt:
        """
        현재 이미지의 팔레트를 대상 팔레트로 변환한다.

        원본 팔레트의 각 색상을 대상 팔레트의 대응 색상으로 치환한다.
        원본 객체는 변경되지 않는다.

        @param target_palette 적용할 대상 팔레트
        @return 팔레트가 변환된 새로운 PixelArt 인스턴스
        @throws PaletteSwapError 팔레트 변환 중 오류 발생 시
        @see Palette.swap_colors
        """
        if self.palette is None:
            raise PaletteSwapError("원본 팔레트가 설정되지 않은 이미지는 팔레트 스왑이 불가합니다")

        try:
            color_map = self.palette.swap_colors(target_palette)
            new_pixels = self.pixels.copy()

            for src_rgba, dst_rgba in color_map.items():
                mask = np.all(new_pixels[:, :, :RGBA_CHANNELS] == src_rgba[:RGBA_CHANNELS], axis=2)
                new_pixels[mask] = dst_rgba

            logger.info(f"팔레트 스왑 완료: {self.palette.name} → {target_palette.name}")
            return PixelArt(
                width=self.width,
                height=self.height,
                pixels=new_pixels,
                palette=target_palette,
                category=self.category,
                created_at=self.created_at,
            )
        except Exception as e:
            raise PaletteSwapError(f"팔레트 스왑 실패: {e}") from e

    def resize(self, new_width: int, new_height: int) -> PixelArt:
        """
        이미지를 지정된 크기로 리사이즈한다.

        nearest neighbor 보간법을 사용하여 도트의 선명도를 유지한다.

        @param new_width 새로운 가로 크기
        @param new_height 새로운 세로 크기
        @return 리사이즈된 새로운 PixelArt 인스턴스
        @throws InvalidImageSizeError 유효하지 않은 크기 지정 시
        """
        img = Image.fromarray(self.pixels.astype(np.uint8), mode="RGBA")
        resized = img.resize((new_width, new_height), Image.Resampling.NEAREST)
        new_pixels = np.array(resized)
        logger.info(f"리사이즈 완료: {self.width}x{self.height} → {new_width}x{new_height}")
        return PixelArt(
            width=new_width,
            height=new_height,
            pixels=new_pixels,
            palette=self.palette,
            category=self.category,
            created_at=self.created_at,
        )

    def flip_horizontal(self) -> PixelArt:
        """
        이미지를 좌우 반전한다.

        @return 좌우 반전된 새로운 PixelArt 인스턴스
        """
        new_pixels = np.fliplr(self.pixels.copy())
        return PixelArt(
            width=self.width,
            height=self.height,
            pixels=new_pixels,
            palette=self.palette,
            category=self.category,
            created_at=self.created_at,
        )

    def to_png_bytes(self) -> bytes:
        """
        이미지를 PNG 바이트로 변환한다.

        @return PNG 포맷의 바이트 데이터
        """
        img = Image.fromarray(self.pixels.astype(np.uint8), mode="RGBA")
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        return buffer.getvalue()

    def to_pil_image(self) -> Image.Image:
        """
        PIL Image 객체로 변환한다.

        @return PIL Image 인스턴스
        """
        return Image.fromarray(self.pixels.astype(np.uint8), mode="RGBA")
