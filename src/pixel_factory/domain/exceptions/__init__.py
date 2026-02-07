"""
픽셀 아트 팩토리 도메인 예외 모듈.

도메인 계층에서 발생하는 모든 비즈니스 예외를 정의한다.
각 예외는 구체적인 오류 상황을 표현하며, 상위 계층에서 적절히 처리할 수 있도록 한다.

@since 1.0.0
"""


class PixelArtFactoryError(Exception):
    """픽셀 아트 팩토리의 기본 예외 클래스."""
    pass


class PaletteSwapError(PixelArtFactoryError):
    """팔레트 스왑 중 오류 발생 시 사용."""
    pass


class InvalidImageSizeError(PixelArtFactoryError):
    """유효하지 않은 이미지 크기 지정 시 사용."""
    pass


class AssetNotFoundError(PixelArtFactoryError):
    """에셋 파일을 찾을 수 없을 때 사용."""
    pass


class KeywordGenerationError(PixelArtFactoryError):
    """키워드 생성 중 오류 발생 시 사용."""
    pass


class ClassificationError(PixelArtFactoryError):
    """에셋 분류 중 오류 발생 시 사용."""
    pass


class PipelineError(PixelArtFactoryError):
    """파이프라인 실행 중 오류 발생 시 사용."""
    pass


class ConfigurationError(PixelArtFactoryError):
    """설정 파일 관련 오류 발생 시 사용."""
    pass
