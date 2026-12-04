"""Metadata (EXIF and embedded text) analysis."""

from PIL import ExifTags, Image

from src.models import Finding, Severity

MODULE_NAME = "metadata"

EDITING_SOFTWARE_KEYWORDS = (
    "photoshop", "gimp", "lightroom", "affinity", "paint.net",
    "pixelmator", "snapseed", "canva", "picsart", "facetune",
)

AI_KEYWORDS = (
    "stable diffusion", "midjourney", "dall-e", "dall·e", "firefly",
    "comfyui", "automatic1111", "novelai", "dreamstudio", "leonardo.ai",
)

# Text fields that AI tools commonly write into PNG files
AI_PNG_KEYS = ("parameters", "prompt", "workflow", "invokeai_metadata", "sd-metadata")


def _decode(value) -> str:
    """Convert any EXIF value to clean text."""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="ignore").strip("\x00 ").strip()
    return str(value).strip()


def _read_ifd(exif: Image.Exif, ifd_id) -> dict:
    """Read a sub-section of EXIF; return {} if it is missing or broken."""
    try:
        return dict(exif.get_ifd(ifd_id))
    except Exception:  # corrupted metadata should never crash the app
        return {}


def _name_tags(raw: dict, mapping: dict) -> dict:
    """Replace numeric tag ids with readable names (271 -> 'Make')."""
    return {mapping.get(tag_id, str(tag_id)): value for tag_id, value in raw.items()}


def _gps_to_decimal(gps_tags: dict) -> tuple[float, float] | None:
    """Convert EXIF degrees/minutes/seconds to decimal coordinates."""
    try:
        def to_decimal(dms, ref):
            degrees, minutes, seconds = (float(x) for x in dms)
            value = degrees + minutes / 60 + seconds / 3600
            return -value if ref in ("S", "W") else value

        lat = to_decimal(gps_tags["GPSLatitude"], gps_tags["GPSLatitudeRef"])
        lon = to_decimal(gps_tags["GPSLongitude"], gps_tags["GPSLongitudeRef"])
        return round(lat, 5), round(lon, 5)
    except (KeyError, TypeError, ValueError):
        return None


def _find_ai_traces(image: Image.Image, software: str, description: str) -> list[str]:
    """Look for signs of AI generation in text fields."""
    matches = []

    for label, text in (("Software", software), ("ImageDescription", description)):
        for keyword in AI_KEYWORDS:
            if keyword in text.lower():
                matches.append(f"{label}: {keyword}")

    # PNG/WEBP text chunks end up in image.info
    for key, value in image.info.items():
        if isinstance(value, bytes):
            continue
        if str(key).lower() in AI_PNG_KEYS:
            matches.append(f"Metin alanı: {key}")
            continue
        for keyword in AI_KEYWORDS:
            if keyword in str(value).lower()[:5000]:
                matches.append(f"{key}: {keyword}")

    return matches


def analyze_metadata(image: Image.Image) -> list[Finding]:
    """Analyze an opened image and return metadata findings.

    Pass the image exactly as opened with Image.open(); do not
    re-save or transpose it first, or the metadata may be lost.
    """
    exif = image.getexif()
    main_tags = _name_tags(dict(exif), ExifTags.TAGS)
    exif_tags = _name_tags(_read_ifd(exif, ExifTags.IFD.Exif), ExifTags.TAGS)
    gps_tags = _name_tags(_read_ifd(exif, ExifTags.IFD.GPSInfo), ExifTags.GPSTAGS)

    findings: list[Finding] = []

    if not main_tags and not exif_tags:
        findings.append(Finding(MODULE_NAME, "NO_EXIF"))

    make = _decode(main_tags.get("Make", ""))
    model = _decode(main_tags.get("Model", ""))
    if make or model:
        findings.append(Finding(MODULE_NAME, "CAMERA_INFO", data={"make": make, "model": model}))

    date = exif_tags.get("DateTimeOriginal") or main_tags.get("DateTime")
    if date:
        findings.append(Finding(MODULE_NAME, "CAPTURE_DATE", data={"date": _decode(date)}))

    software = _decode(main_tags.get("Software", ""))
    if software:
        is_editor = any(k in software.lower() for k in EDITING_SOFTWARE_KEYWORDS)
        findings.append(Finding(
            MODULE_NAME,
            "EDITING_SOFTWARE" if is_editor else "SOFTWARE_TAG",
            severity=Severity.NOTICE if is_editor else Severity.INFO,
            data={"software": software},
        ))

    if gps_tags:
        findings.append(Finding(
            MODULE_NAME, "GPS_PRESENT",
            data={"coordinates": _gps_to_decimal(gps_tags)},
        ))

    description = _decode(main_tags.get("ImageDescription", ""))
    ai_matches = _find_ai_traces(image, software, description)
    if ai_matches:
        findings.append(Finding(
            MODULE_NAME, "AI_GENERATOR_TRACE",
            severity=Severity.WARNING, data={"matches": ai_matches},
        ))

    return findings
