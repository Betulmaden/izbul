"""Error Level Analysis (ELA): re-compression difference map."""

import io
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageChops

from src.models import Finding, Severity

MODULE_NAME = "ela"

DEFAULT_QUALITY = 90

# Automatic scaling: the brightest 0.5% of pixels are allowed to saturate,
# so a few outlier pixels cannot make the whole map look black.
AUTO_SCALE_PERCENTILE = 99.5

# A raw difference (0-255) at or above this level counts as "strong".
# Measured on the raw difference, so it does not depend on the display scale.
STRONG_DIFF_LEVEL = 20


@dataclass
class ELAResult:
    """Output of one ELA run: the heatmap plus summary numbers."""

    heatmap: Image.Image
    quality: int
    scale: float              # amplification factor that was applied
    mean_diff: float          # average raw difference (0-255)
    max_diff: int             # largest raw difference (0-255)
    strong_diff_ratio: float  # share of pixels with a strong raw difference (0-1)


def run_ela(
    image: Image.Image,
    quality: int = DEFAULT_QUALITY,
    scale: float | None = None,
) -> ELAResult:
    """Re-save the image as JPEG and measure how much each pixel changed.

    Args:
        image: The image as opened with Image.open().
        quality: JPEG quality used for the re-save (1-100).
        scale: Amplification of the difference. None = automatic
            (based on the 99.5th percentile of the differences).
    """
    original = image.convert("RGB")

    buffer = io.BytesIO()
    original.save(buffer, "JPEG", quality=quality)
    buffer.seek(0)
    resaved = Image.open(buffer).convert("RGB")

    diff = np.asarray(ImageChops.difference(original, resaved))
    max_diff = int(diff.max())
    raw_brightness = diff.max(axis=2)  # strongest channel difference per pixel

    if scale is None:
        reference = float(np.percentile(raw_brightness, AUTO_SCALE_PERCENTILE))
        if reference <= 0:
            reference = float(max_diff)  # nearly flat map: fall back to the maximum
        scale = 255 / reference if reference > 0 else 1.0

    amplified = np.clip(diff.astype(np.float32) * scale, 0, 255).astype(np.uint8)

    return ELAResult(
        heatmap=Image.fromarray(amplified),
        quality=quality,
        scale=float(scale),
        mean_diff=float(diff.mean()),
        max_diff=max_diff,
        strong_diff_ratio=float((raw_brightness >= STRONG_DIFF_LEVEL).mean()),
    )


def analyze_ela(
    image: Image.Image,
    quality: int = DEFAULT_QUALITY,
    scale: float | None = None,
) -> tuple[ELAResult, list[Finding]]:
    """Run ELA and return the result together with findings."""
    result = run_ela(image, quality, scale)

    findings = [
        Finding(
            MODULE_NAME,
            "ELA_RESULT",
            data={
                "quality": result.quality,
                "scale": round(result.scale, 2),
                "mean_diff": round(result.mean_diff, 2),
                "max_diff": result.max_diff,
                "strong_diff_ratio": round(result.strong_diff_ratio, 4),
            },
        )
    ]

    # ELA is designed for JPEG; other formats give much less meaningful maps.
    if image.format != "JPEG":
        findings.append(
            Finding(
                MODULE_NAME,
                "ELA_NON_JPEG",
                severity=Severity.NOTICE,
                data={"format": image.format or "UNKNOWN"},
            )
        )

    if result.max_diff == 0:
        findings.append(Finding(MODULE_NAME, "ELA_NO_DIFFERENCE", severity=Severity.NOTICE))

    return result, findings
