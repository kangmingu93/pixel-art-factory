"""
파일 시스템 기반 에셋 로더 구현체 모듈.

파일 시스템에서 에셋 모듈 PNG 파일들을 탐색하고 로드하는 기능을 구현한다.

@since 1.0.0
@see AssetLoader
"""
from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
from PIL import Image

from pixel_factory.domain.entities.asset_module import AnchorPoint, AssetModule, ModuleType
from pixel_factory.domain.exceptions import AssetNotFoundError
from pixel_factory.domain.interfaces import AssetLoader

logger = logging.getLogger(__name__)

# 모듈 디렉토리 → ModuleType 매핑
DIRECTORY_TYPE_MAP: dict[str, ModuleType] = {
    "heads": ModuleType.HEAD,
    "bodies": ModuleType.BODY,
    "accessories": ModuleType.ACCESSORY,
    "backgrounds": ModuleType.BACKGROUND,
}


class FileSystemAssetLoader(AssetLoader):
    """
    파일 시스템 기반 에셋 로더 구현체.

    assets/modules/ 디렉토리 하위의 heads/, bodies/, accessories/, backgrounds/
    폴더에서 PNG 파일들을 탐색하여 AssetModule로 변환한다.

    @since 1.0.0
    """

    def load_modules(self, asset_dir: Path, module_type_filter: str | None = None) -> list[AssetModule]:
        """지정된 디렉토리에서 에셋 모듈들을 로드한다."""
        modules: list[AssetModule] = []

        if not asset_dir.exists():
            raise AssetNotFoundError(f"에셋 디렉토리를 찾을 수 없습니다: {asset_dir}")

        for dir_name, module_type in DIRECTORY_TYPE_MAP.items():
            if module_type_filter and dir_name != module_type_filter:
                continue

            module_dir = asset_dir / dir_name
            if not module_dir.exists():
                logger.warning(f"모듈 디렉토리 없음: {module_dir}")
                continue

            for png_path in sorted(module_dir.glob("*.png")):
                try:
                    img = Image.open(png_path).convert("RGBA")
                    image_data = np.array(img)

                    module = AssetModule(
                        name=png_path.stem,
                        module_type=module_type,
                        image_data=image_data,
                        anchor_point=AnchorPoint(x=0, y=0),
                    )
                    modules.append(module)
                    logger.debug(f"에셋 로드: {png_path.name} ({module_type.value})")
                except Exception as e:
                    logger.error(f"에셋 로드 실패: {png_path} - {e}")

        logger.info(f"에셋 로드 완료: {len(modules)}개 모듈 ({asset_dir})")
        return modules
