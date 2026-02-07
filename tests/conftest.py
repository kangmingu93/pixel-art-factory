"""
픽셀 아트 팩토리 테스트 공통 fixture 모듈.

@since 1.0.0
"""
import numpy as np
import pytest
from pathlib import Path

from pixel_factory.domain.entities import Color, Palette, PixelArt, AssetModule, ModuleType, AnchorPoint


@pytest.fixture
def sample_pixels_8x8() -> np.ndarray:
    """8x8 테스트용 RGBA 픽셀 배열을 생성한다."""
    pixels = np.zeros((8, 8, 4), dtype=np.uint8)
    pixels[:, :] = [255, 100, 100, 255]  # 빨간색 전체
    return pixels


@pytest.fixture
def sample_pixels_32x32() -> np.ndarray:
    """32x32 테스트용 RGBA 픽셀 배열을 생성한다."""
    pixels = np.zeros((32, 32, 4), dtype=np.uint8)
    pixels[:, :] = [100, 200, 100, 255]  # 녹색 전체
    return pixels


@pytest.fixture
def pastel_palette() -> Palette:
    """파스텔 팔레트 fixture."""
    return Palette(
        name="pastel",
        colors=(
            Color(r=255, g=179, b=186),
            Color(r=255, g=223, b=186),
            Color(r=255, g=255, b=186),
            Color(r=186, g=255, b=201),
            Color(r=186, g=225, b=255),
        ),
    )


@pytest.fixture
def retro_palette() -> Palette:
    """레트로 팔레트 fixture."""
    return Palette(
        name="retro",
        colors=(
            Color(r=155, g=89, b=54),
            Color(r=216, g=164, b=89),
            Color(r=229, g=205, b=146),
            Color(r=106, g=137, b=101),
            Color(r=60, g=94, b=120),
        ),
    )


@pytest.fixture
def sample_pixel_art(sample_pixels_8x8, pastel_palette) -> PixelArt:
    """기본 PixelArt fixture."""
    return PixelArt(
        width=8,
        height=8,
        pixels=sample_pixels_8x8,
        palette=pastel_palette,
        category="동물",
    )


@pytest.fixture
def sample_asset_module() -> AssetModule:
    """기본 AssetModule fixture."""
    pixels = np.zeros((8, 8, 4), dtype=np.uint8)
    pixels[:, :] = [100, 150, 255, 255]
    return AssetModule(
        name="test_head",
        module_type=ModuleType.HEAD,
        image_data=pixels,
        anchor_point=AnchorPoint(x=0, y=0),
    )


@pytest.fixture
def project_root() -> Path:
    """프로젝트 루트 경로 fixture."""
    return Path(__file__).resolve().parent.parent


@pytest.fixture
def asset_dir(project_root) -> Path:
    """에셋 디렉토리 경로 fixture."""
    return project_root / "assets" / "modules"


@pytest.fixture
def config_dir(project_root) -> Path:
    """설정 디렉토리 경로 fixture."""
    return project_root / "config"
