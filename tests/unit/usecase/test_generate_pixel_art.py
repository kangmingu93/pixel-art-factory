"""
GeneratePixelArt 유스케이스 단위 테스트 모듈.

@since 1.0.0
"""
from unittest.mock import MagicMock
from pathlib import Path

import numpy as np
import pytest

from pixel_factory.domain.entities import AssetModule, ModuleType, Palette, Color, AnchorPoint
from pixel_factory.domain.interfaces import ImageProcessor, AssetLoader
from pixel_factory.usecase.generate_pixel_art import GeneratePixelArt


class TestGeneratePixelArt:
    """GeneratePixelArt 유스케이스 테스트."""

    @pytest.fixture
    def mock_image_processor(self):
        """ImageProcessor mock fixture."""
        processor = MagicMock(spec=ImageProcessor)
        processor.compose_layers.return_value = np.zeros((32, 32, 4), dtype=np.uint8)
        return processor

    @pytest.fixture
    def mock_asset_loader(self):
        """AssetLoader mock fixture."""
        loader = MagicMock(spec=AssetLoader)

        modules = [
            AssetModule(name="head1", module_type=ModuleType.HEAD,
                       image_data=np.zeros((8, 8, 4), dtype=np.uint8)),
            AssetModule(name="body1", module_type=ModuleType.BODY,
                       image_data=np.zeros((8, 8, 4), dtype=np.uint8)),
            AssetModule(name="bg1", module_type=ModuleType.BACKGROUND,
                       image_data=np.zeros((32, 32, 4), dtype=np.uint8)),
        ]
        loader.load_modules.return_value = modules
        return loader

    def test_generate_single_image(self, mock_image_processor, mock_asset_loader, pastel_palette):
        """단일 이미지를 정상 생성한다."""
        uc = GeneratePixelArt(mock_image_processor, mock_asset_loader)
        result = uc.execute(
            category="동물",
            count=1,
            palettes=[pastel_palette],
            sizes=[32],
            asset_dir=Path("/fake"),
        )
        assert len(result) == 1
        assert result[0].category == "동물"
        assert result[0].width == 32
        mock_image_processor.compose_layers.assert_called_once()

    def test_generate_multiple_images(self, mock_image_processor, mock_asset_loader, pastel_palette, retro_palette):
        """여러 이미지를 정상 생성한다."""
        uc = GeneratePixelArt(mock_image_processor, mock_asset_loader)
        result = uc.execute(
            category="음식",
            count=5,
            palettes=[pastel_palette, retro_palette],
            sizes=[32, 64],
            asset_dir=Path("/fake"),
        )
        assert len(result) == 5
        assert mock_image_processor.compose_layers.call_count == 5

    def test_generate_with_no_assets_still_returns(self, mock_image_processor):
        """에셋이 없어도 빈 모듈로 진행한다."""
        loader = MagicMock(spec=AssetLoader)
        loader.load_modules.return_value = []

        uc = GeneratePixelArt(mock_image_processor, loader)
        palette = Palette(name="test", colors=(Color(r=255, g=0, b=0),))
        result = uc.execute("테스트", 1, [palette], [32], Path("/fake"))
        assert len(result) == 1
