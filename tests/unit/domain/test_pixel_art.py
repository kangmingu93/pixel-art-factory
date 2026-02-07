"""
PixelArt 엔티티 단위 테스트 모듈.

@since 1.0.0
"""
import numpy as np
import pytest

from pixel_factory.domain.entities import Color, Palette, PixelArt
from pixel_factory.domain.exceptions import InvalidImageSizeError, PaletteSwapError


class TestPixelArt:
    """PixelArt 엔티티 테스트."""

    def test_create_valid_pixel_art(self, sample_pixels_8x8, pastel_palette):
        """유효한 PixelArt을 생성한다."""
        art = PixelArt(width=8, height=8, pixels=sample_pixels_8x8, palette=pastel_palette, category="동물")
        assert art.width == 8
        assert art.height == 8
        assert art.category == "동물"
        assert art.palette.name == "pastel"

    def test_create_too_small_raises_error(self):
        """최소 크기 미만일 때 예외를 발생시킨다."""
        pixels = np.zeros((2, 2, 4), dtype=np.uint8)
        with pytest.raises(InvalidImageSizeError):
            PixelArt(width=2, height=2, pixels=pixels)

    def test_create_too_large_raises_error(self):
        """최대 크기 초과일 때 예외를 발생시킨다."""
        pixels = np.zeros((2000, 2000, 4), dtype=np.uint8)
        with pytest.raises(InvalidImageSizeError):
            PixelArt(width=2000, height=2000, pixels=pixels)

    def test_resize(self, sample_pixel_art):
        """nearest neighbor 리사이즈가 정상 동작한다."""
        resized = sample_pixel_art.resize(16, 16)
        assert resized.width == 16
        assert resized.height == 16
        assert resized.pixels.shape == (16, 16, 4)
        assert resized.category == sample_pixel_art.category

    def test_flip_horizontal(self, sample_pixel_art):
        """좌우 반전이 정상 동작한다."""
        # 비대칭 픽셀 배열 생성
        pixels = np.zeros((8, 8, 4), dtype=np.uint8)
        pixels[0, 0] = [255, 0, 0, 255]  # 왼쪽 상단 빨강
        art = PixelArt(width=8, height=8, pixels=pixels, palette=sample_pixel_art.palette, category="테스트")

        flipped = art.flip_horizontal()
        assert np.array_equal(flipped.pixels[0, 7], [255, 0, 0, 255])  # 오른쪽 상단으로 이동

    def test_swap_palette(self, sample_pixel_art, retro_palette):
        """팔레트 스왑이 정상 동작한다."""
        swapped = sample_pixel_art.swap_palette(retro_palette)
        assert swapped.palette.name == "retro"
        assert swapped.width == sample_pixel_art.width

    def test_swap_palette_without_source_raises_error(self, sample_pixels_8x8, retro_palette):
        """원본 팔레트 없이 스왑하면 예외를 발생시킨다."""
        art = PixelArt(width=8, height=8, pixels=sample_pixels_8x8, palette=None)
        with pytest.raises(PaletteSwapError):
            art.swap_palette(retro_palette)

    def test_to_png_bytes(self, sample_pixel_art):
        """PNG 바이트 변환이 정상 동작한다."""
        png_data = sample_pixel_art.to_png_bytes()
        assert isinstance(png_data, bytes)
        assert len(png_data) > 0
        # PNG 매직 넘버 확인
        assert png_data[:4] == b'\x89PNG'

    def test_to_pil_image(self, sample_pixel_art):
        """PIL Image 변환이 정상 동작한다."""
        from PIL import Image
        img = sample_pixel_art.to_pil_image()
        assert isinstance(img, Image.Image)
        assert img.size == (8, 8)
        assert img.mode == "RGBA"

    def test_frozen_immutability(self, sample_pixel_art):
        """frozen dataclass라 속성 변경이 불가하다."""
        with pytest.raises(AttributeError):
            sample_pixel_art.width = 999
