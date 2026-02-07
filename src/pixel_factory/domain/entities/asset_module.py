"""
에셋 모듈 엔티티 모듈.

픽셀 아트를 구성하는 개별 모듈(머리, 몸, 소품, 배경 등)을 정의한다.
각 모듈은 레이어 순서(z_index)와 기준점(anchor_point)을 가진다.

@since 1.0.0
@see PixelArt
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from enum import Enum

import numpy as np

logger = logging.getLogger(__name__)


class ModuleType(str, Enum):
    """
    에셋 모듈의 유형을 정의하는 열거형.

    @since 1.0.0
    """
    HEAD = "head"
    BODY = "body"
    ACCESSORY = "accessory"
    BACKGROUND = "background"


# 모듈 유형별 기본 z_index 값
DEFAULT_Z_INDEX: dict[ModuleType, int] = {
    ModuleType.BACKGROUND: 0,
    ModuleType.BODY: 10,
    ModuleType.HEAD: 20,
    ModuleType.ACCESSORY: 30,
}


@dataclass(frozen=True)
class AnchorPoint:
    """
    모듈 조합 시 기준점을 나타내는 값 객체.

    @param x 가로 기준점 (픽셀)
    @param y 세로 기준점 (픽셀)
    @since 1.0.0
    """
    x: int = 0
    y: int = 0


@dataclass(frozen=True)
class AssetModule:
    """
    픽셀 아트를 구성하는 개별 모듈 엔티티.

    머리, 몸, 소품, 배경 등의 개별 이미지 조각을 나타낸다.
    z_index 순으로 레이어를 합성하여 최종 이미지를 생성한다.

    @param name 모듈 이름
    @param module_type 모듈 유형 (HEAD, BODY, ACCESSORY, BACKGROUND)
    @param image_data 이미지 데이터 (numpy RGBA 배열)
    @param z_index 레이어 순서 (낮을수록 뒤)
    @param anchor_point 조합 시 기준점
    @since 1.0.0
    """
    name: str
    module_type: ModuleType
    image_data: np.ndarray
    z_index: int = 0
    anchor_point: AnchorPoint = AnchorPoint()

    def __post_init__(self) -> None:
        """엔티티 생성 후 기본 z_index를 설정한다."""
        if self.z_index == 0 and self.module_type in DEFAULT_Z_INDEX:
            object.__setattr__(self, "z_index", DEFAULT_Z_INDEX[self.module_type])

    @property
    def width(self) -> int:
        """모듈 이미지의 가로 크기를 반환한다."""
        return int(self.image_data.shape[1])

    @property
    def height(self) -> int:
        """모듈 이미지의 세로 크기를 반환한다."""
        return int(self.image_data.shape[0])
