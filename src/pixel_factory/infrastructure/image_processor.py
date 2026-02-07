"""
Pillow 기반 이미지 처리 구현체 모듈.

Pillow와 NumPy를 사용하여 픽셀 아트 이미지의 합성, 변환, 저장 기능을 구현한다.
도트 이미지의 선명도를 유지하기 위해 nearest-neighbor 보간법을 사용한다.

@since 1.0.0
@see ImageProcessor
"""
from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance

from pixel_factory.domain.entities.asset_module import AssetModule
from pixel_factory.domain.interfaces import ImageProcessor

logger = logging.getLogger(__name__)

# 알파 채널 최대값
ALPHA_MAX = 255.0
# RGB 채널 수
RGB_CHANNELS = 3
# RGBA 채널 수
RGBA_CHANNELS = 4
# 색상 값 범위
COLOR_MIN = 0
COLOR_MAX = 255


class PillowImageProcessor(ImageProcessor):
    """
    Pillow + NumPy 기반 이미지 처리 구현체.

    모든 이미지 처리를 Pillow와 NumPy를 조합하여 수행한다.
    픽셀 아트의 선명도를 유지하기 위해 nearest-neighbor 보간법을 기본으로 사용한다.

    @since 1.0.0
    """

    def compose_layers(self, modules: list[AssetModule], canvas_size: tuple[int, int]) -> np.ndarray:
        """여러 에셋 모듈을 z_index 순서로 레이어 합성한다."""
        width, height = canvas_size
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))

        sorted_modules = sorted(modules, key=lambda m: m.z_index)

        for module in sorted_modules:
            layer_img = Image.fromarray(module.image_data.astype(np.uint8), mode="RGBA")

            # 캔버스 크기에 맞게 리사이즈 (배경은 전체, 나머지는 중앙 정렬)
            if module.module_type.value == "background":
                layer_img = layer_img.resize((width, height), Image.Resampling.NEAREST)
                canvas.paste(layer_img, (0, 0), layer_img)
            else:
                # 모듈을 캔버스 크기에 맞게 리사이즈
                layer_img = layer_img.resize((width, height), Image.Resampling.NEAREST)
                # anchor_point 기준으로 배치
                x_offset = module.anchor_point.x
                y_offset = module.anchor_point.y
                canvas.paste(layer_img, (x_offset, y_offset), layer_img)

        logger.info(f"레이어 합성 완료: {len(modules)}개 모듈 → {width}x{height}")
        return np.array(canvas)

    def apply_palette_swap(
        self,
        pixels: np.ndarray,
        color_map: dict[tuple[int, int, int, int], tuple[int, int, int, int]],
    ) -> np.ndarray:
        """색상 매핑 테이블을 적용하여 팔레트를 스왑한다."""
        result = pixels.copy()

        for src_color, dst_color in color_map.items():
            mask = np.all(result[:, :, :RGBA_CHANNELS] == np.array(src_color[:RGBA_CHANNELS]), axis=2)
            result[mask] = dst_color

        logger.debug(f"팔레트 스왑 적용: {len(color_map)}개 색상 매핑")
        return result

    def resize_nearest(self, pixels: np.ndarray, new_size: tuple[int, int]) -> np.ndarray:
        """nearest neighbor 보간법으로 리사이즈한다."""
        img = Image.fromarray(pixels.astype(np.uint8), mode="RGBA")
        resized = img.resize(new_size, Image.Resampling.NEAREST)
        logger.debug(f"리사이즈: {pixels.shape[1]}x{pixels.shape[0]} → {new_size[0]}x{new_size[1]}")
        return np.array(resized)

    def adjust_brightness(self, pixels: np.ndarray, factor: float) -> np.ndarray:
        """이미지 밝기를 조정한다."""
        img = Image.fromarray(pixels.astype(np.uint8), mode="RGBA")
        enhancer = ImageEnhance.Brightness(img)
        enhanced = enhancer.enhance(factor)
        logger.debug(f"밝기 조정: factor={factor}")
        return np.array(enhanced)

    def adjust_contrast(self, pixels: np.ndarray, factor: float) -> np.ndarray:
        """이미지 대비를 조정한다."""
        img = Image.fromarray(pixels.astype(np.uint8), mode="RGBA")
        enhancer = ImageEnhance.Contrast(img)
        enhanced = enhancer.enhance(factor)
        logger.debug(f"대비 조정: factor={factor}")
        return np.array(enhanced)

    def save_png(self, pixels: np.ndarray, path: Path) -> None:
        """numpy 배열을 PNG 파일로 저장한다."""
        path.parent.mkdir(parents=True, exist_ok=True)
        img = Image.fromarray(pixels.astype(np.uint8), mode="RGBA")
        img.save(path, format="PNG")
        logger.info(f"PNG 저장: {path}")

    def load_png(self, path: Path) -> np.ndarray:
        """PNG 파일을 numpy 배열로 로드한다."""
        img = Image.open(path).convert("RGBA")
        logger.debug(f"PNG 로드: {path} ({img.width}x{img.height})")
        return np.array(img)
