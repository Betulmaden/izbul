"""Basic image profile: format, resolution, color mode and file size."""

from PIL import Image

from src.models import Finding, Severity

MODULE_NAME = "profile"

# Below this many pixels on the longer side, the image is probably
# a downscaled copy (e.g. shared through social media).
SMALL_IMAGE_THRESHOLD = 800


def analyze_profile(image: Image.Image, file_size_bytes: int) -> list[Finding]:
    """Return basic facts about the image as findings.

    Args:
        image: The image as opened with Image.open().
        file_size_bytes: Size of the uploaded file in bytes.
    """
    width, height = image.size
    findings: list[Finding] = [
        Finding(
            MODULE_NAME,
            "BASIC_INFO",
            data={
                "format": image.format or "UNKNOWN",
                "width": width,
                "height": height,
                "megapixels": round(width * height / 1_000_000, 2),
                "mode": image.mode,
                "file_size_bytes": file_size_bytes,
            },
        )
    ]

    if max(width, height) < SMALL_IMAGE_THRESHOLD:
        findings.append(
            Finding(
                MODULE_NAME,
                "SMALL_RESOLUTION",
                severity=Severity.NOTICE,
                data={"width": width, "height": height},
            )
        )

    if "A" in image.getbands():
        findings.append(Finding(MODULE_NAME, "HAS_TRANSPARENCY"))

    return findings
