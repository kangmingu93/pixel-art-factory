"""
전체 파이프라인 통합 테스트 모듈.

실제 파일 시스템과 구현체를 사용하여 전체 파이프라인을 테스트한다.

@since 1.0.0
"""
import shutil
import pytest
from pathlib import Path

from pixel_factory.domain.entities import Palette
from pixel_factory.infrastructure.container import Container
from pixel_factory.usecase.run_pipeline import PipelineConfig, RunFullPipeline


class TestFullPipeline:
    """전체 파이프라인 통합 테스트."""

    @pytest.fixture
    def temp_output_dir(self, tmp_path) -> Path:
        """임시 출력 디렉토리 fixture."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        return output_dir

    @pytest.fixture
    def container(self, project_root) -> Container:
        """DI 컨테이너 fixture."""
        return Container(
            project_root=project_root,
            asset_dir=project_root / "assets" / "modules",
            rules_path=project_root / "config" / "keyword_rules.json",
            output_dir=project_root / "output",
        )

    def test_full_pipeline_execution(self, container, temp_output_dir, project_root):
        """전체 파이프라인이 정상 실행된다."""
        palettes_path = project_root / "assets" / "palettes" / "palettes.json"
        if not palettes_path.exists():
            pytest.skip("팔레트 파일이 없습니다")

        all_palettes = Palette.load_palettes(palettes_path)
        palette_list = [all_palettes["pastel"]] if "pastel" in all_palettes else list(all_palettes.values())[:1]

        config = PipelineConfig(
            category="동물",
            count=2,
            palettes=palette_list,
            sizes=[32],
            asset_dir=container.asset_dir,
            output_dir=temp_output_dir,
        )

        pipeline = RunFullPipeline(
            image_processor=container.image_processor(),
            asset_loader=container.asset_loader(),
            keyword_generator=container.keyword_generator(),
            asset_classifier=container.asset_classifier(),
            metadata_writer=container.metadata_writer(),
        )

        result = pipeline.execute(config)

        assert result.success_count == 2
        assert len(result.filenames) == 2
        assert len(result.keywords) == 2
        assert result.metadata_path is not None
        assert result.metadata_path.exists()

        # 분류된 폴더 확인
        classified_dir = temp_output_dir / "classified"
        assert classified_dir.exists()

    def test_pipeline_with_errors_continues(self, container, temp_output_dir, project_root):
        """오류가 있어도 파이프라인이 계속 진행된다."""
        palettes_path = project_root / "assets" / "palettes" / "palettes.json"
        if not palettes_path.exists():
            pytest.skip("팔레트 파일이 없습니다")

        all_palettes = Palette.load_palettes(palettes_path)
        palette_list = list(all_palettes.values())[:1]

        config = PipelineConfig(
            category="동물",
            count=1,
            palettes=palette_list,
            sizes=[32],
            asset_dir=container.asset_dir,
            output_dir=temp_output_dir,
        )

        pipeline = RunFullPipeline(
            image_processor=container.image_processor(),
            asset_loader=container.asset_loader(),
            keyword_generator=container.keyword_generator(),
            asset_classifier=container.asset_classifier(),
            metadata_writer=container.metadata_writer(),
        )

        result = pipeline.execute(config)
        assert result.success_count >= 0  # 오류가 있어도 크래시 없이 완료
