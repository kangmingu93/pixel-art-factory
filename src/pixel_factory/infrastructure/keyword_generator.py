"""
규칙 기반 키워드 생성 구현체 모듈.

keyword_rules.json 파일의 규칙을 기반으로 이미지당 30개의 키워드를
카테고리별, 팔레트별, 스타일별로 자동 생성한다.

@since 1.0.0
@see KeywordGenerator
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from pixel_factory.domain.entities.keyword_set import KeywordSet, MAX_KEYWORDS, KEYWORDS_PER_GROUP
from pixel_factory.domain.exceptions import KeywordGenerationError, ConfigurationError
from pixel_factory.domain.interfaces import KeywordGenerator

logger = logging.getLogger(__name__)


class RuleKeywordGenerator(KeywordGenerator):
    """
    규칙 파일 기반 키워드 생성 구현체.

    config/keyword_rules.json의 규칙을 로드하여
    카테고리(5) + 스타일(5) + 색상(5) + 감성(5) + 용도(5) + 시즌(5) = 30개 키워드를 생성한다.

    @param rules_path keyword_rules.json 파일 경로
    @since 1.0.0
    """

    def __init__(self, rules_path: Path) -> None:
        self._rules = self._load_rules(rules_path)
        logger.info(f"키워드 규칙 로드 완료: {rules_path}")

    def _load_rules(self, path: Path) -> dict[str, Any]:
        """규칙 파일을 로드한다."""
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError as e:
            raise ConfigurationError(f"키워드 규칙 파일을 찾을 수 없습니다: {path}") from e
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"키워드 규칙 파일 파싱 오류: {path}") from e

    def generate(self, pixel_art_id: str, category: str, palette_name: str, size: int) -> KeywordSet:
        """픽셀 아트에 대한 키워드 세트를 생성한다."""
        try:
            keywords_ko: list[str] = []
            keywords_en: list[str] = []

            # 1. 카테고리 키워드 (5개)
            cat_ko, cat_en = self._get_category_keywords(category)
            keywords_ko.extend(cat_ko[:KEYWORDS_PER_GROUP])
            keywords_en.extend(cat_en[:KEYWORDS_PER_GROUP])

            # 2. 스타일 키워드 (5개) - 범용 도트아트 키워드
            style_ko, style_en = self._get_style_keywords()
            keywords_ko.extend(style_ko[:KEYWORDS_PER_GROUP])
            keywords_en.extend(style_en[:KEYWORDS_PER_GROUP])

            # 3. 색상/팔레트 감성 키워드 (5개)
            color_ko, color_en = self._get_palette_keywords(palette_name)
            keywords_ko.extend(color_ko[:KEYWORDS_PER_GROUP])
            keywords_en.extend(color_en[:KEYWORDS_PER_GROUP])

            # 4. 감성 키워드 (5개)
            emo_ko, emo_en = self._get_emotion_keywords(palette_name)
            keywords_ko.extend(emo_ko[:KEYWORDS_PER_GROUP])
            keywords_en.extend(emo_en[:KEYWORDS_PER_GROUP])

            # 5. 용도 키워드 (5개)
            usage_ko, usage_en = self._get_usage_keywords(size)
            keywords_ko.extend(usage_ko[:KEYWORDS_PER_GROUP])
            keywords_en.extend(usage_en[:KEYWORDS_PER_GROUP])

            # 6. 시즌/트렌드 키워드 (5개)
            season_ko, season_en = self._get_season_keywords()
            keywords_ko.extend(season_ko[:KEYWORDS_PER_GROUP])
            keywords_en.extend(season_en[:KEYWORDS_PER_GROUP])

            # 중복 제거 후 30개 맞춤
            keywords_ko = list(dict.fromkeys(keywords_ko))[:MAX_KEYWORDS]
            keywords_en = list(dict.fromkeys(keywords_en))[:MAX_KEYWORDS]

            logger.info(f"키워드 생성 완료: {pixel_art_id} ({len(keywords_ko)}개 한글, {len(keywords_en)}개 영문)")

            return KeywordSet(
                pixel_art_id=pixel_art_id,
                keywords_ko=tuple(keywords_ko),
                keywords_en=tuple(keywords_en),
                language="ko",
            )
        except Exception as e:
            raise KeywordGenerationError(f"키워드 생성 실패 [{pixel_art_id}]: {e}") from e

    def _get_category_keywords(self, category: str) -> tuple[list[str], list[str]]:
        """카테고리별 키워드를 반환한다."""
        categories = self._rules.get("categories", {})
        cat_data = categories.get(category, categories.get("기본", {}))
        return cat_data.get("ko", []), cat_data.get("en", [])

    def _get_style_keywords(self) -> tuple[list[str], list[str]]:
        """범용 도트아트 스타일 키워드를 반환한다."""
        style = self._rules.get("style_keywords", {})
        return style.get("ko", []), style.get("en", [])

    def _get_palette_keywords(self, palette_name: str) -> tuple[list[str], list[str]]:
        """팔레트별 색상 키워드를 반환한다."""
        palettes = self._rules.get("palette_keywords", {})
        pal_data = palettes.get(palette_name, palettes.get("default", {}))
        return pal_data.get("ko", []), pal_data.get("en", [])

    def _get_emotion_keywords(self, palette_name: str) -> tuple[list[str], list[str]]:
        """팔레트 기반 감성 키워드를 반환한다."""
        emotions = self._rules.get("emotion_keywords", {})
        emo_data = emotions.get(palette_name, emotions.get("default", {}))
        return emo_data.get("ko", []), emo_data.get("en", [])

    def _get_usage_keywords(self, size: int) -> tuple[list[str], list[str]]:
        """용도별 키워드를 반환한다."""
        usage = self._rules.get("usage_keywords", {})
        # 사이즈에 따라 다른 용도 키워드
        size_category = "small" if size <= 32 else "medium" if size <= 64 else "large"
        usage_data = usage.get(size_category, usage.get("default", {}))
        return usage_data.get("ko", []), usage_data.get("en", [])

    def _get_season_keywords(self) -> tuple[list[str], list[str]]:
        """시즌/트렌드 키워드를 반환한다."""
        season = self._rules.get("season_keywords", {})
        return season.get("ko", []), season.get("en", [])
