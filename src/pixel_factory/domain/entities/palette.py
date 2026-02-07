"""
색상 팔레트 값 객체 모듈.

도트 이미지에 적용되는 색상 팔레트를 정의한다.
팔레트는 불변 객체로, 색상 스왑 시 새로운 인스턴스를 반환한다.

@since 1.0.0
@see PixelArt
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# 색상 채널 수 (RGBA)
RGBA_CHANNELS = 4
# 색상 값 최대치
MAX_COLOR_VALUE = 255


@dataclass(frozen=True)
class Color:
    """
    단일 RGBA 색상을 나타내는 값 객체.

    @param r 빨강 채널 (0-255)
    @param g 초록 채널 (0-255)
    @param b 파랑 채널 (0-255)
    @param a 알파 채널 (0-255, 기본값 255)
    @since 1.0.0
    """
    r: int
    g: int
    b: int
    a: int = MAX_COLOR_VALUE

    def to_tuple(self) -> tuple[int, int, int, int]:
        """RGBA 튜플로 변환한다."""
        return (self.r, self.g, self.b, self.a)

    def distance_to(self, other: Color) -> float:
        """
        다른 색상과의 유클리드 거리를 계산한다.

        RGB 채널만 사용하여 색상 유사도를 측정한다.

        @param other 비교할 대상 색상
        @return 유클리드 거리 (0에 가까울수록 유사)
        """
        return ((self.r - other.r) ** 2 + (self.g - other.g) ** 2 + (self.b - other.b) ** 2) ** 0.5


@dataclass(frozen=True)
class Palette:
    """
    색상 팔레트를 나타내는 값 객체.

    이름과 색상 목록으로 구성되며, 다른 팔레트와의 색상 매핑을 제공한다.

    @param name 팔레트 이름
    @param colors 색상 목록
    @since 1.0.0
    """
    name: str
    colors: tuple[Color, ...] = field(default_factory=tuple)

    @staticmethod
    def from_json(data: dict[str, Any]) -> Palette:
        """
        JSON 딕셔너리에서 Palette 인스턴스를 생성한다.

        @param data JSON 파싱 결과 딕셔너리 (name, colors 키 포함)
        @return Palette 인스턴스
        @since 1.0.0
        """
        colors = tuple(
            Color(r=c["r"], g=c["g"], b=c["b"], a=c.get("a", MAX_COLOR_VALUE))
            for c in data.get("colors", [])
        )
        return Palette(name=data["name"], colors=colors)

    @staticmethod
    def load_palettes(path: Path) -> dict[str, Palette]:
        """
        JSON 파일에서 여러 팔레트를 로드한다.

        @param path 팔레트 JSON 파일 경로
        @return 팔레트 이름을 키로 하는 딕셔너리
        """
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        palettes: dict[str, Palette] = {}
        for item in data.get("palettes", []):
            palette = Palette.from_json(item)
            palettes[palette.name] = palette
        logger.info(f"{len(palettes)}개 팔레트 로드 완료: {list(palettes.keys())}")
        return palettes

    def swap_colors(self, target: Palette) -> dict[tuple[int, int, int, int], tuple[int, int, int, int]]:
        """
        원본 팔레트에서 대상 팔레트로의 색상 매핑 테이블을 생성한다.

        원본과 대상의 색상을 인덱스 순으로 1:1 매핑한다.
        색상 수가 다른 경우, 더 짧은 쪽에 맞춘다.

        @param target 대상 팔레트
        @return 원본 RGBA → 대상 RGBA 매핑 딕셔너리
        @see PixelArt.swap_palette
        """
        mapping: dict[tuple[int, int, int, int], tuple[int, int, int, int]] = {}
        pairs = min(len(self.colors), len(target.colors))
        for i in range(pairs):
            mapping[self.colors[i].to_tuple()] = target.colors[i].to_tuple()
        logger.debug(f"팔레트 매핑 생성: {self.name} → {target.name} ({pairs}쌍)")
        return mapping
