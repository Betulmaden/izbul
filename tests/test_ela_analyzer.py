import io

import numpy as np
from PIL import Image

from src.ela_analyzer import analyze_ela, run_ela


def _noise_image(fmt: str, size=(200, 200)) -> Image.Image:
    rng = np.random.default_rng(42)
    array = rng.integers(0, 256, (size[1], size[0], 3), dtype=np.uint8)
    buffer = io.BytesIO()
    Image.fromarray(array).save(buffer, fmt)
    buffer.seek(0)
    return Image.open(buffer)


def _codes(findings):
    return [f.code for f in findings]


def test_heatmap_has_same_size_and_mode():
    image = _noise_image("JPEG")
    result = run_ela(image)
    assert result.heatmap.size == image.size
    assert result.heatmap.mode == "RGB"


def test_auto_scale_makes_brightest_pixel_full():
    result = run_ela(_noise_image("JPEG"))
    assert np.asarray(result.heatmap).max() == 255


def test_auto_scale_is_at_least_as_strong_as_max_based_scale():
    result = run_ela(_noise_image("JPEG"))
    assert result.scale >= 255 / result.max_diff


def test_manual_scale_is_respected():
    result = run_ela(_noise_image("JPEG"), scale=1.0)
    assert result.scale == 1.0


def test_quality_changes_the_result():
    image = _noise_image("JPEG")
    low = run_ela(image, quality=50)
    high = run_ela(image, quality=95)
    assert low.mean_diff != high.mean_diff


def test_strong_diff_ratio_is_between_zero_and_one():
    result = run_ela(_noise_image("JPEG"))
    assert 0.0 <= result.strong_diff_ratio <= 1.0


def test_strong_diff_ratio_does_not_depend_on_scale():
    image = _noise_image("JPEG")
    low = run_ela(image, scale=1.0)
    high = run_ela(image, scale=10.0)
    assert low.strong_diff_ratio == high.strong_diff_ratio


def test_non_jpeg_gets_a_notice():
    _, findings = analyze_ela(_noise_image("PNG"))
    assert "ELA_NON_JPEG" in _codes(findings)
    assert "ELA_RESULT" in _codes(findings)


def test_jpeg_has_no_format_notice():
    _, findings = analyze_ela(_noise_image("JPEG"))
    assert "ELA_NON_JPEG" not in _codes(findings)
