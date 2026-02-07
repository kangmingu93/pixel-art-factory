"""
Palette 값 객체 단위 테스트 모듈.

@since 1.0.0
"""
import json
import pytest
from pathlib import Path

from pixel_factory.domain.entities import Color, Palette


class TestColor:
    """Color 값 객체 테스트."""

    def test_create_color(self):
        """Color를 정상 생성한다."""
        c = Color(r=255, g=100, b=50)
        assert c.r == 255
        assert c.g == 100
        assert c.b == 50
        assert c.a == 255

    def test_to_tuple(self):
        """RGBA 튜플로 변환한다."""
        c = Color(r=10, g=20, b=30, a=128)
        assert c.to_tuple() == (10, 20, 30, 128)

    def test_distance_to(self):
        """두 색상의 거리를 계산한다."""
        c1 = Color(r=0, g=0, b=0)
        c2 = Color(r=255, g=255, b=255)
        assert c1.distance_to(c2) > 0
        assert c1.distance_to(c1) == 0.0


class TestPalette:
    """Palette 값 객체 테스트."""

    def test_create_palette(self, pastel_palette):
        """Palette를 정상 생성한다."""
        assert pastel_palette.name == "pastel"
        assert len(pastel_palette.colors) == 5

    def test_from_json(self):
        """JSON에서 Palette를 생성한다."""
        data = {
            "name": "test",
            "colors": [
                {"r": 255, "g": 0, "b": 0},
                {"r": 0, "g": 255, "b": 0},
            ],
        }
        p = Palette.from_json(data)
        assert p.name == "test"
        assert len(p.colors) == 2
        assert p.colors[0].r == 255

    def test_swap_colors(self, pastel_palette, retro_palette):
        """팔레트 색상 매핑을 생성한다."""
        mapping = pastel_palette.swap_colors(retro_palette)
        assert len(mapping) == 5
        # 첫 번째 매핑 확인
        src_key = pastel_palette.colors[0].to_tuple()
        dst_val = retro_palette.colors[0].to_tuple()
        assert mapping[src_key] == dst_val

    def test_load_palettes(self, project_root):
        """파일에서 팔레트들을 로드한다."""
        palettes_path = project_root / "assets" / "palettes" / "palettes.json"
        if palettes_path.exists():
            palettes = Palette.load_palettes(palettes_path)
            assert len(palettes) > 0
            assert "pastel" in palettes
