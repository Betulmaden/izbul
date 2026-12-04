import io

from PIL import Image
from PIL.PngImagePlugin import PngInfo

from src.metadata_analyzer import analyze_metadata


def _codes(findings):
    return [f.code for f in findings]


def _reopen(image: Image.Image, fmt: str, **save_kwargs) -> Image.Image:
    buffer = io.BytesIO()
    image.save(buffer, fmt, **save_kwargs)
    buffer.seek(0)
    return Image.open(buffer)


def test_image_without_exif():
    image = _reopen(Image.new("RGB", (10, 10)), "JPEG")
    assert "NO_EXIF" in _codes(analyze_metadata(image))


def test_editing_software_detected():
    exif = Image.Exif()
    exif[0x0131] = "Adobe Photoshop 25.0"  # Software tag
    image = _reopen(Image.new("RGB", (10, 10)), "JPEG", exif=exif)
    assert "EDITING_SOFTWARE" in _codes(analyze_metadata(image))


def test_camera_info_detected():
    exif = Image.Exif()
    exif[0x010F] = "Apple"      # Make
    exif[0x0110] = "iPhone 15"  # Model
    image = _reopen(Image.new("RGB", (10, 10)), "JPEG", exif=exif)
    assert "CAMERA_INFO" in _codes(analyze_metadata(image))


def test_ai_trace_in_png_text():
    info = PngInfo()
    info.add_text("parameters", "a cat, Steps: 20, Sampler: Euler")
    image = _reopen(Image.new("RGB", (10, 10)), "PNG", pnginfo=info)
    assert "AI_GENERATOR_TRACE" in _codes(analyze_metadata(image))
