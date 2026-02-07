"""
키워드 세트 엔티티 모듈.

픽셀 아트 이미지에 연결된 검색 키워드를 관리한다.
각 이미지당 30개의 키워드를 카테고리별로 구조화하여 생성한다.

@since 1.0.0
@see PixelArt
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# 키워드 관련 상수
MAX_KEYWORDS = 30
KEYWORDS_PER_GROUP = 5
KEYWORD_GROUPS = ("category", "style", "color", "emotion", "usage", "season")


@dataclass(frozen=True)
class KeywordSet:
    """
    단일 픽셀 아트 이미지의 키워드 세트를 나타내는 엔티티.

    이미지당 30개의 키워드를 6개 그룹(카테고리, 스타일, 색상, 감성, 용도, 시즌)으로
    구조화하여 관리한다. 한글과 영문 키워드를 모두 포함한다.

    @param pixel_art_id 연결된 픽셀 아트 식별자
    @param keywords_ko 한글 키워드 목록
    @param keywords_en 영문 키워드 목록
    @param language 주 언어 (ko/en)
    @since 1.0.0
    """
    pixel_art_id: str
    keywords_ko: tuple[str, ...] = field(default_factory=tuple)
    keywords_en: tuple[str, ...] = field(default_factory=tuple)
    language: str = "ko"

    @property
    def all_keywords_ko(self) -> str:
        """한글 키워드를 쉼표로 구분된 문자열로 반환한다."""
        return ", ".join(self.keywords_ko)

    @property
    def all_keywords_en(self) -> str:
        """영문 키워드를 쉼표로 구분된 문자열로 반환한다."""
        return ", ".join(self.keywords_en)

    @property
    def keyword_count(self) -> int:
        """한글 키워드 수를 반환한다."""
        return len(self.keywords_ko)
