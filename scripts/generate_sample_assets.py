"""
샘플 에셋 자동 생성 스크립트.

Pillow를 사용하여 테스트 및 데모용 샘플 에셋 PNG 파일을 생성한다.
각 에셋은 투명 배경으로, 실제 조합 시 결과가 보이도록 설계되었다.

@since 1.0.0
"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets" / "modules"


def create_head_round() -> Image.Image:
    """원형 머리를 생성한다. (8x8, 살구색)"""
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # 원형 머리 (살구색)
    draw.ellipse([1, 1, 6, 6], fill=(255, 200, 160, 255))
    # 눈
    img.putpixel((3, 3), (40, 40, 40, 255))
    img.putpixel((5, 3), (40, 40, 40, 255))
    # 입
    img.putpixel((4, 5), (200, 100, 100, 255))
    return img


def create_head_square() -> Image.Image:
    """사각형 머리를 생성한다. (8x8, 노란색)"""
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([1, 1, 6, 6], fill=(255, 230, 100, 255))
    img.putpixel((3, 3), (40, 40, 40, 255))
    img.putpixel((5, 3), (40, 40, 40, 255))
    img.putpixel((4, 5), (200, 100, 100, 255))
    return img


def create_head_cat() -> Image.Image:
    """고양이 머리를 생성한다. (8x8, 분홍색 + 귀)"""
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # 귀
    img.putpixel((1, 0), (255, 180, 200, 255))
    img.putpixel((6, 0), (255, 180, 200, 255))
    # 얼굴
    draw.ellipse([1, 1, 6, 6], fill=(255, 180, 200, 255))
    # 눈
    img.putpixel((3, 3), (40, 40, 40, 255))
    img.putpixel((5, 3), (40, 40, 40, 255))
    # 코
    img.putpixel((4, 4), (200, 100, 120, 255))
    # 수염
    img.putpixel((2, 4), (100, 100, 100, 255))
    img.putpixel((6, 4), (100, 100, 100, 255))
    return img


def create_body_basic() -> Image.Image:
    """기본 몸을 생성한다. (8x8, 파란색)"""
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([2, 0, 5, 5], fill=(100, 150, 255, 255))
    # 팔
    img.putpixel((1, 1), (100, 150, 255, 255))
    img.putpixel((6, 1), (100, 150, 255, 255))
    # 다리
    img.putpixel((3, 6), (80, 80, 150, 255))
    img.putpixel((4, 6), (80, 80, 150, 255))
    img.putpixel((3, 7), (80, 80, 150, 255))
    img.putpixel((4, 7), (80, 80, 150, 255))
    return img


def create_body_round() -> Image.Image:
    """둥근 몸을 생성한다. (8x8, 초록색)"""
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([1, 0, 6, 5], fill=(100, 200, 120, 255))
    img.putpixel((3, 6), (80, 160, 100, 255))
    img.putpixel((4, 6), (80, 160, 100, 255))
    img.putpixel((3, 7), (80, 160, 100, 255))
    img.putpixel((4, 7), (80, 160, 100, 255))
    return img


def create_body_slim() -> Image.Image:
    """슬림 몸을 생성한다. (8x8, 빨간색)"""
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([3, 0, 4, 5], fill=(220, 80, 80, 255))
    img.putpixel((2, 1), (220, 80, 80, 255))
    img.putpixel((5, 1), (220, 80, 80, 255))
    img.putpixel((3, 6), (180, 60, 60, 255))
    img.putpixel((4, 6), (180, 60, 60, 255))
    img.putpixel((3, 7), (180, 60, 60, 255))
    img.putpixel((4, 7), (180, 60, 60, 255))
    return img


def create_acc_hat() -> Image.Image:
    """모자를 생성한다. (4x4, 갈색)"""
    img = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 2, 3, 3], fill=(139, 90, 43, 255))
    img.putpixel((1, 1), (139, 90, 43, 255))
    img.putpixel((2, 1), (139, 90, 43, 255))
    img.putpixel((1, 0), (160, 110, 60, 255))
    img.putpixel((2, 0), (160, 110, 60, 255))
    return img


def create_acc_bow() -> Image.Image:
    """리본을 생성한다. (4x4, 분홍색)"""
    img = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    img.putpixel((0, 1), (255, 100, 150, 255))
    img.putpixel((1, 0), (255, 100, 150, 255))
    img.putpixel((1, 1), (255, 50, 100, 255))
    img.putpixel((2, 0), (255, 100, 150, 255))
    img.putpixel((2, 1), (255, 50, 100, 255))
    img.putpixel((3, 1), (255, 100, 150, 255))
    img.putpixel((1, 2), (255, 50, 100, 255))
    img.putpixel((2, 2), (255, 50, 100, 255))
    return img


def create_acc_star() -> Image.Image:
    """별을 생성한다. (4x4, 노란색)"""
    img = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    img.putpixel((1, 0), (255, 230, 50, 255))
    img.putpixel((2, 0), (255, 230, 50, 255))
    img.putpixel((0, 1), (255, 230, 50, 255))
    img.putpixel((1, 1), (255, 200, 0, 255))
    img.putpixel((2, 1), (255, 200, 0, 255))
    img.putpixel((3, 1), (255, 230, 50, 255))
    img.putpixel((1, 2), (255, 230, 50, 255))
    img.putpixel((2, 2), (255, 230, 50, 255))
    img.putpixel((0, 3), (255, 230, 50, 255))
    img.putpixel((3, 3), (255, 230, 50, 255))
    return img


def create_bg_sky() -> Image.Image:
    """하늘색 배경을 생성한다. (32x32)"""
    img = Image.new("RGBA", (32, 32), (135, 206, 235, 255))
    return img


def create_bg_sunset() -> Image.Image:
    """주황-분홍 그라데이션 배경을 생성한다. (32x32)"""
    img = Image.new("RGBA", (32, 32))
    pixels = np.zeros((32, 32, 4), dtype=np.uint8)
    for y in range(32):
        ratio = y / 31
        r = int(255 * (1 - ratio) + 200 * ratio)
        g = int(140 * (1 - ratio) + 80 * ratio)
        b = int(50 * (1 - ratio) + 180 * ratio)
        pixels[y, :] = [r, g, b, 255]
    return Image.fromarray(pixels)


def create_bg_forest() -> Image.Image:
    """녹색 그라데이션 배경을 생성한다. (32x32)"""
    pixels = np.zeros((32, 32, 4), dtype=np.uint8)
    for y in range(32):
        ratio = y / 31
        r = int(50 * (1 - ratio) + 34 * ratio)
        g = int(180 * (1 - ratio) + 120 * ratio)
        b = int(80 * (1 - ratio) + 50 * ratio)
        pixels[y, :] = [r, g, b, 255]
    return Image.fromarray(pixels)


def main() -> None:
    """모든 샘플 에셋을 생성한다."""
    assets = {
        "heads": [
            ("head_round.png", create_head_round),
            ("head_square.png", create_head_square),
            ("head_cat.png", create_head_cat),
        ],
        "bodies": [
            ("body_basic.png", create_body_basic),
            ("body_round.png", create_body_round),
            ("body_slim.png", create_body_slim),
        ],
        "accessories": [
            ("acc_hat.png", create_acc_hat),
            ("acc_bow.png", create_acc_bow),
            ("acc_star.png", create_acc_star),
        ],
        "backgrounds": [
            ("bg_sky.png", create_bg_sky),
            ("bg_sunset.png", create_bg_sunset),
            ("bg_forest.png", create_bg_forest),
        ],
    }

    for category, items in assets.items():
        output_dir = ASSETS_DIR / category
        output_dir.mkdir(parents=True, exist_ok=True)
        for filename, creator in items:
            img = creator()
            img.save(output_dir / filename, "PNG")
            print(f"  ✅ {category}/{filename} ({img.width}x{img.height})")

    print(f"\n🎨 총 {sum(len(v) for v in assets.values())}개 에셋 생성 완료!")


if __name__ == "__main__":
    main()
