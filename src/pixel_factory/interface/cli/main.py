"""
픽셀 아트 팩토리 CLI 메인 모듈.

Click 프레임워크 기반의 커맨드 라인 인터페이스를 제공한다.
Rich 라이브러리를 사용하여 컬러풀한 터미널 출력, 진행률 바, 결과 테이블을 제공한다.

@since 1.0.0
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import click
import yaml
from rich.console import Console
from rich.logging import RichHandler
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table

from pixel_factory.domain.entities.palette import Palette
from pixel_factory.infrastructure.container import Container, DEFAULT_PROJECT_ROOT
from pixel_factory.usecase.classify_assets import ClassifyAssets
from pixel_factory.usecase.edit_pixel_art import EditOptions, EditPixelArt
from pixel_factory.usecase.generate_keywords import GenerateKeywords
from pixel_factory.usecase.generate_pixel_art import GeneratePixelArt
from pixel_factory.usecase.run_pipeline import PipelineConfig, RunFullPipeline

console = Console()
logger = logging.getLogger("pixel_factory")

# 기본 설정값
DEFAULT_COUNT = 10
DEFAULT_SIZES = [32, 64, 128]
DEFAULT_PALETTES_FILE = "assets/palettes/palettes.json"


def _setup_logging(verbose: bool, quiet: bool) -> None:
    """로깅을 설정한다."""
    level = logging.DEBUG if verbose else logging.WARNING if quiet else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=True)],
    )


def _get_container(project_root: Path | None = None) -> Container:
    """DI 컨테이너를 생성한다."""
    root = project_root or DEFAULT_PROJECT_ROOT
    return Container(
        project_root=root,
        asset_dir=root / "assets" / "modules",
        rules_path=root / "config" / "keyword_rules.json",
        output_dir=root / "output",
    )


def _load_palettes(container: Container, palette_names: list[str]) -> list[Palette]:
    """팔레트를 로드하고 필터링한다."""
    palettes_path = container.project_root / DEFAULT_PALETTES_FILE
    all_palettes = Palette.load_palettes(palettes_path)
    if palette_names:
        return [all_palettes[name] for name in palette_names if name in all_palettes]
    return list(all_palettes.values())


def _print_banner() -> None:
    """배너를 출력한다."""
    banner = "[bold magenta]🎮 Pixel Art Factory[/bold magenta]\n[dim]도트 이미지 자동 생산 파이프라인[/dim]"
    console.print(Panel(banner, border_style="bright_magenta"))


def _print_result_table(result) -> None:
    """결과 요약 테이블을 출력한다."""
    table = Table(title="📊 실행 결과", border_style="bright_cyan")
    table.add_column("항목", style="cyan")
    table.add_column("결과", style="green")
    table.add_row("생성된 이미지", f"{result.success_count}개")
    table.add_row("키워드 세트", f"{len(result.keywords)}개")
    table.add_row("분류 폴더", f"{len(result.classification)}개")
    if result.metadata_path:
        table.add_row("메타데이터", str(result.metadata_path))
    if result.keywords_path:
        table.add_row("키워드 CSV", str(result.keywords_path))
    if result.errors:
        table.add_row("오류", f"[red]{len(result.errors)}건[/red]")
    console.print(table)


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="상세 로그 출력")
@click.option("--quiet", "-q", is_flag=True, help="최소 출력")
@click.option("--project-root", type=click.Path(exists=True, path_type=Path), default=None, help="프로젝트 루트 경로")
@click.pass_context
def cli(ctx: click.Context, verbose: bool, quiet: bool, project_root: Path | None) -> None:
    """🎮 Pixel Art Factory - 도트 이미지 자동 생산 파이프라인"""
    ctx.ensure_object(dict)
    _setup_logging(verbose, quiet)
    ctx.obj["verbose"] = verbose
    ctx.obj["quiet"] = quiet
    ctx.obj["project_root"] = project_root


@cli.command()
@click.option("--category", "-c", required=True, help="이미지 카테고리 (예: 동물, 음식)")
@click.option("--palettes", "-p", default="", help="팔레트 이름들 (쉼표 구분)")
@click.option("--count", "-n", default=DEFAULT_COUNT, help=f"생성할 이미지 수 (기본: {DEFAULT_COUNT})")
@click.option("--sizes", "-s", default="32,64,128", help="이미지 크기들 (쉼표 구분, 기본: 32,64,128)")
@click.option("--dry-run", is_flag=True, help="실제 실행 없이 미리보기")
@click.pass_context
def pipeline(ctx: click.Context, category: str, palettes: str, count: int, sizes: str, dry_run: bool) -> None:
    """전체 파이프라인 실행 (generate → edit → keyword → classify)"""
    _print_banner()

    container = _get_container(ctx.obj.get("project_root"))
    palette_names = [p.strip() for p in palettes.split(",") if p.strip()]
    size_list = [int(s.strip()) for s in sizes.split(",") if s.strip()]

    loaded_palettes = _load_palettes(container, palette_names)
    if not loaded_palettes:
        console.print("[red]오류: 사용 가능한 팔레트가 없습니다.[/red]")
        sys.exit(1)

    if dry_run:
        console.print("[yellow]🔍 Dry Run 모드[/yellow]")
        table = Table(title="파이프라인 설정", border_style="yellow")
        table.add_column("항목", style="cyan")
        table.add_column("값", style="white")
        table.add_row("카테고리", category)
        table.add_row("팔레트", ", ".join(p.name for p in loaded_palettes))
        table.add_row("개수", str(count))
        table.add_row("사이즈", ", ".join(str(s) for s in size_list))
        console.print(table)
        return

    config = PipelineConfig(
        category=category,
        count=count,
        palettes=loaded_palettes,
        sizes=size_list,
        asset_dir=container.asset_dir,
        output_dir=container.output_dir,
    )

    pipeline_uc = RunFullPipeline(
        image_processor=container.image_processor(),
        asset_loader=container.asset_loader(),
        keyword_generator=container.keyword_generator(),
        asset_classifier=container.asset_classifier(),
        metadata_writer=container.metadata_writer(),
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("🎮 파이프라인 실행 중...", total=5)

        def on_progress(step: str, pct: float) -> None:
            progress.update(task, advance=1 if pct >= 1.0 else 0, description=f"🎮 {step}...")

        result = pipeline_uc.execute(config, progress_callback=on_progress)
        progress.update(task, completed=5)

    _print_result_table(result)

    if result.errors:
        for err in result.errors:
            console.print(f"[red]⚠ {err}[/red]")


@cli.command()
@click.option("--category", "-c", required=True, help="이미지 카테고리")
@click.option("--count", "-n", default=DEFAULT_COUNT, help=f"생성할 이미지 수 (기본: {DEFAULT_COUNT})")
@click.option("--sizes", "-s", default="32,64,128", help="이미지 크기들 (쉼표 구분)")
@click.option("--palettes", "-p", default="", help="팔레트 이름들 (쉼표 구분)")
@click.option("--dry-run", is_flag=True, help="미리보기")
@click.pass_context
def generate(ctx: click.Context, category: str, count: int, sizes: str, palettes: str, dry_run: bool) -> None:
    """이미지 생성"""
    _print_banner()
    container = _get_container(ctx.obj.get("project_root"))
    palette_names = [p.strip() for p in palettes.split(",") if p.strip()]
    size_list = [int(s.strip()) for s in sizes.split(",") if s.strip()]
    loaded_palettes = _load_palettes(container, palette_names)

    if dry_run:
        console.print(f"[yellow]🔍 Dry Run: {category} 카테고리, {count}개, 사이즈 {size_list}[/yellow]")
        return

    uc = GeneratePixelArt(container.image_processor(), container.asset_loader())

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
        progress.add_task("🎨 이미지 생성 중...", total=None)
        images = uc.execute(category, count, loaded_palettes, size_list, container.asset_dir)

    # 이미지 저장
    images_dir = container.output_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    for i, img in enumerate(images):
        palette_name = img.palette.name if img.palette else "default"
        fname = f"{category}_{palette_name}_{img.width}x{img.height}_{i:04d}.png"
        container.image_processor().save_png(img.pixels, images_dir / fname)

    console.print(f"[green]✅ {len(images)}개 이미지 생성 완료 → {images_dir}[/green]")


@cli.command()
@click.option("--input", "-i", "input_dir", required=True, type=click.Path(exists=True, path_type=Path), help="입력 이미지 디렉토리")
@click.option("--palette", "-p", default=None, help="적용할 팔레트 이름")
@click.option("--flip", is_flag=True, help="좌우 반전")
@click.option("--brightness", "-b", default=1.0, type=float, help="밝기 (1.0=원본)")
@click.option("--contrast", default=1.0, type=float, help="대비 (1.0=원본)")
@click.pass_context
def edit(ctx: click.Context, input_dir: Path, palette: str | None, flip: bool, brightness: float, contrast: float) -> None:
    """이미지 편집 (팔레트 스왑, 반전, 밝기/대비)"""
    _print_banner()
    container = _get_container(ctx.obj.get("project_root"))

    target_palette = None
    if palette:
        loaded = _load_palettes(container, [palette])
        target_palette = loaded[0] if loaded else None

    options = EditOptions(
        target_palette=target_palette,
        flip_horizontal=flip,
        brightness=brightness,
        contrast=contrast,
    )

    # 입력 이미지 로드
    processor = container.image_processor()
    images = []
    for png_path in sorted(input_dir.glob("*.png")):
        pixels = processor.load_png(png_path)
        from pixel_factory.domain.entities import PixelArt
        images.append(PixelArt(width=pixels.shape[1], height=pixels.shape[0], pixels=pixels))

    if not images:
        console.print("[red]편집할 이미지가 없습니다.[/red]")
        return

    uc = EditPixelArt(processor)
    edited = uc.execute(images, options)

    # 편집된 이미지 저장
    output_dir = input_dir.parent / "edited"
    output_dir.mkdir(parents=True, exist_ok=True)
    for i, img in enumerate(edited):
        processor.save_png(img.pixels, output_dir / f"edited_{i:04d}.png")

    console.print(f"[green]✅ {len(edited)}개 이미지 편집 완료 → {output_dir}[/green]")


@cli.command()
@click.option("--input", "-i", "input_dir", required=True, type=click.Path(exists=True, path_type=Path), help="입력 이미지 디렉토리")
@click.option("--output", "-o", "output_path", default=None, type=click.Path(path_type=Path), help="출력 CSV 경로")
@click.pass_context
def keyword(ctx: click.Context, input_dir: Path, output_path: Path | None) -> None:
    """키워드 자동 생성"""
    _print_banner()
    container = _get_container(ctx.obj.get("project_root"))

    processor = container.image_processor()
    images = []
    filenames = []
    for png_path in sorted(input_dir.glob("*.png")):
        pixels = processor.load_png(png_path)
        from pixel_factory.domain.entities import PixelArt
        images.append(PixelArt(width=pixels.shape[1], height=pixels.shape[0], pixels=pixels))
        filenames.append(png_path.name)

    if not images:
        console.print("[red]키워드를 생성할 이미지가 없습니다.[/red]")
        return

    uc = GenerateKeywords(container.keyword_generator())
    keywords = uc.execute(images, filenames)

    # CSV 저장
    if output_path is None:
        output_path = container.output_dir / "metadata" / "keywords.csv"

    keyword_entries = []
    for fname, kw in zip(filenames, keywords):
        keyword_entries.append({
            "filename": fname,
            "keywords_ko": kw.all_keywords_ko,
            "keywords_en": kw.all_keywords_en,
        })
    container.metadata_writer().write_keywords_csv(output_path, keyword_entries)

    console.print(f"[green]✅ {len(keywords)}개 이미지 키워드 생성 완료 → {output_path}[/green]")


@cli.command()
@click.option("--input", "-i", "input_dir", required=True, type=click.Path(exists=True, path_type=Path), help="입력 이미지 디렉토리")
@click.option("--output", "-o", "output_dir", default=None, type=click.Path(path_type=Path), help="분류 출력 디렉토리")
@click.pass_context
def classify(ctx: click.Context, input_dir: Path, output_dir: Path | None) -> None:
    """이미지 분류 (카테고리/팔레트별)"""
    _print_banner()
    container = _get_container(ctx.obj.get("project_root"))

    processor = container.image_processor()
    images = []
    filenames = []
    for png_path in sorted(input_dir.glob("*.png")):
        pixels = processor.load_png(png_path)
        from pixel_factory.domain.entities import PixelArt
        images.append(PixelArt(width=pixels.shape[1], height=pixels.shape[0], pixels=pixels))
        filenames.append(png_path.name)

    if not images:
        console.print("[red]분류할 이미지가 없습니다.[/red]")
        return

    if output_dir is None:
        output_dir = container.output_dir / "classified"

    uc = ClassifyAssets(container.asset_classifier())
    result = uc.execute(images, filenames, output_dir)

    table = Table(title="분류 결과", border_style="cyan")
    table.add_column("폴더", style="cyan")
    table.add_column("이미지 수", style="green")
    for folder, files in result.items():
        table.add_row(folder, str(len(files)))
    console.print(table)


@cli.command(name="export")
@click.option("--input", "-i", "input_dir", required=True, type=click.Path(exists=True, path_type=Path), help="입력 디렉토리")
@click.option("--format", "-f", "export_format", default="zip", type=click.Choice(["zip"]), help="내보내기 형식")
@click.option("--platform", default="miricanvas", help="대상 플랫폼")
@click.pass_context
def export_cmd(ctx: click.Context, input_dir: Path, export_format: str, platform: str) -> None:
    """내보내기 (ZIP 등)"""
    _print_banner()
    import zipfile
    output_path = input_dir.parent / f"export_{platform}.zip"
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in input_dir.rglob("*"):
            if file_path.is_file():
                zf.write(file_path, file_path.relative_to(input_dir))
    console.print(f"[green]✅ 내보내기 완료: {output_path}[/green]")


@cli.command()
@click.option("--config", "-c", "config_path", required=True, type=click.Path(exists=True, path_type=Path), help="일일 설정 파일 경로")
@click.pass_context
def daily(ctx: click.Context, config_path: Path) -> None:
    """일일 자동 생산"""
    _print_banner()

    with open(config_path, encoding="utf-8") as f:
        config_data = yaml.safe_load(f)

    project_root = ctx.obj.get("project_root") or DEFAULT_PROJECT_ROOT
    container = _get_container(project_root)

    category = config_data.get("category", "동물")
    count = config_data.get("count", DEFAULT_COUNT)
    palette_names = config_data.get("palettes", [])
    sizes = config_data.get("sizes", DEFAULT_SIZES)

    loaded_palettes = _load_palettes(container, palette_names)

    from datetime import datetime, timezone
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    daily_output = container.output_dir / today
    daily_output.mkdir(parents=True, exist_ok=True)

    config = PipelineConfig(
        category=category,
        count=count,
        palettes=loaded_palettes,
        sizes=sizes,
        asset_dir=container.asset_dir,
        output_dir=daily_output,
    )

    pipeline_uc = RunFullPipeline(
        image_processor=container.image_processor(),
        asset_loader=container.asset_loader(),
        keyword_generator=container.keyword_generator(),
        asset_classifier=container.asset_classifier(),
        metadata_writer=container.metadata_writer(),
    )

    console.print(f"[cyan]📅 일일 생산 시작: {today}[/cyan]")
    result = pipeline_uc.execute(config)
    _print_result_table(result)
    console.print(f"[green]✅ 일일 생산 완료 → {daily_output}[/green]")


if __name__ == "__main__":
    cli()
