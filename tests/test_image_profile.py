from PIL import Image

from src.image_profile import analyze_profile


def _codes(findings):
    return [f.code for f in findings]


def test_basic_info_values():
    image = Image.new("RGB", (1200, 900))
    findings = analyze_profile(image, file_size_bytes=250_000)
    info = findings[0]
    assert info.code == "BASIC_INFO"
    assert info.data["width"] == 1200
    assert info.data["height"] == 900
    assert info.data["mode"] == "RGB"
    assert info.data["megapixels"] == 1.08
    assert info.data["file_size_bytes"] == 250_000


def test_small_image_flagged():
    image = Image.new("RGB", (400, 300))
    assert "SMALL_RESOLUTION" in _codes(analyze_profile(image, 10_000))


def test_large_image_not_flagged():
    image = Image.new("RGB", (2000, 1500))
    assert "SMALL_RESOLUTION" not in _codes(analyze_profile(image, 500_000))


def test_transparency_detected():
    image = Image.new("RGBA", (1000, 1000))
    assert "HAS_TRANSPARENCY" in _codes(analyze_profile(image, 50_000))
