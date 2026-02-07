"""
CSV 메타데이터 저장 구현체 모듈.

생성된 픽셀 아트 이미지의 메타데이터와 키워드를 CSV 형식으로 저장한다.
날짜별 파일 생성 및 기존 파일에 append 모드를 지원한다.

@since 1.0.0
@see MetadataWriter
"""
from __future__ import annotations

import csv
import logging
from datetime import datetime, timezone
from pathlib import Path

from pixel_factory.domain.interfaces import MetadataWriter

logger = logging.getLogger(__name__)

# 메타데이터 CSV 컬럼
METADATA_COLUMNS = ["filename", "category", "palette", "size", "keywords_ko", "keywords_en", "created_at"]
# 키워드 CSV 컬럼
KEYWORD_COLUMNS = ["filename", "keywords_ko", "keywords_en"]


class CsvMetadataWriter(MetadataWriter):
    """
    CSV 형식 메타데이터 저장 구현체.

    output/metadata/ 디렉토리에 날짜별 CSV 파일을 생성하며,
    기존 파일이 있는 경우 append 모드로 데이터를 추가한다.

    @since 1.0.0
    """

    def write_metadata(
        self,
        output_dir: Path,
        entries: list[dict[str, str]],
    ) -> Path:
        """메타데이터 항목들을 CSV 파일로 저장한다."""
        output_dir.mkdir(parents=True, exist_ok=True)
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        csv_path = output_dir / f"metadata_{today}.csv"

        file_exists = csv_path.exists()

        with open(csv_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=METADATA_COLUMNS)
            if not file_exists:
                writer.writeheader()
            for entry in entries:
                writer.writerow(entry)

        logger.info(f"메타데이터 저장: {csv_path} ({len(entries)}건 추가)")
        return csv_path

    def write_keywords_csv(
        self,
        output_path: Path,
        keyword_entries: list[dict[str, str]],
    ) -> Path:
        """키워드 항목들을 CSV 파일로 저장한다."""
        output_path.parent.mkdir(parents=True, exist_ok=True)

        file_exists = output_path.exists()

        with open(output_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=KEYWORD_COLUMNS)
            if not file_exists:
                writer.writeheader()
            for entry in keyword_entries:
                writer.writerow(entry)

        logger.info(f"키워드 CSV 저장: {output_path} ({len(keyword_entries)}건 추가)")
        return output_path
