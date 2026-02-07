"""
파일 시스템 기반 에셋 분류 구현체 모듈.

생성된 이미지를 카테고리/팔레트별로 분류하여
폴더 구조로 정리하는 기능을 구현한다.

@since 1.0.0
@see AssetClassifier
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
from PIL import Image

from pixel_factory.domain.entities.pixel_art import PixelArt
from pixel_factory.domain.exceptions import ClassificationError
from pixel_factory.domain.interfaces import AssetClassifier

logger = logging.getLogger(__name__)


class FileSystemAssetClassifier(AssetClassifier):
    """
    파일 시스템 기반 에셋 분류 구현체.

    output/classified/{카테고리}/{팔레트}/ 구조로 이미지를 분류하여 저장하고,
    분류 결과를 summary.json으로 생성한다.

    @since 1.0.0
    """

    def classify(
        self,
        images: list[PixelArt],
        filenames: list[str],
        output_dir: Path,
    ) -> dict[str, list[str]]:
        """이미지들을 분류하여 폴더 구조로 정리한다."""
        if len(images) != len(filenames):
            raise ClassificationError(
                f"이미지 수({len(images)})와 파일명 수({len(filenames)})가 일치하지 않습니다"
            )

        result: dict[str, list[str]] = {}

        for pixel_art, filename in zip(images, filenames):
            try:
                category = pixel_art.category or "uncategorized"
                palette_name = pixel_art.palette.name if pixel_art.palette else "default"

                # 분류 폴더 생성
                classified_dir = output_dir / category / palette_name
                classified_dir.mkdir(parents=True, exist_ok=True)

                # 이미지 저장
                dest_path = classified_dir / filename
                img = Image.fromarray(pixel_art.pixels.astype(np.uint8), mode="RGBA")
                img.save(dest_path, format="PNG")

                # 결과 기록
                folder_key = f"{category}/{palette_name}"
                if folder_key not in result:
                    result[folder_key] = []
                result[folder_key].append(filename)

                logger.debug(f"분류: {filename} → {folder_key}")

            except Exception as e:
                logger.error(f"분류 실패: {filename} - {e}")

        # summary.json 생성
        summary = {
            "total_images": len(images),
            "categories": {},
        }
        for folder_key, files in result.items():
            summary["categories"][folder_key] = {
                "count": len(files),
                "files": files,
            }

        summary_path = output_dir / "summary.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)

        logger.info(f"분류 완료: {len(images)}개 이미지 → {len(result)}개 폴더")
        return result
