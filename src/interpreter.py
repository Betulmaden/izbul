"""Turns technical findings into plain, careful Turkish text.

Rule: never give a final verdict such as "fake" or "real".
Only describe clues and always state the limits of the method.
"""

from src.models import Finding, Report, Severity

# Strong raw-difference share above which ELA clues are worth mentioning.
ELA_STRONG_RATIO_NOTICE = 0.02

HEADLINES = {
    "clear": "Bu analizde belirgin bir düzenleme izi bulunamadı. Bu, görselin değiştirilmediği anlamına gelmez.",
    "notice": "Dikkat edilmesi gereken bazı ipuçları var.",
    "warning": "Görselin kökeniyle ilgili güçlü ipuçları bulundu.",
}

GENERAL_LIMITATION = (
    "Bu araç kanıt değil, ipucu sunar. Bir görselin düzenlenmediğini veya "
    "düzenlendiğini kesin olarak söyleyemez."
)

NO_EXIF_LIMITATION = (
    "Görselde üst veri (EXIF) bulunmuyor. Bu tek başına sahtelik anlamına gelmez: "
    "WhatsApp, Instagram ve benzeri platformlar görsel yüklenirken bu bilgiyi "
    "otomatik olarak siler."
)

SMALL_LIMITATION = (
    "Görsel düşük çözünürlüklü. Genellikle sosyal medyada küçültülmüş ve yeniden "
    "sıkıştırılmış kopyalarda görülür. Bu durum sıkıştırma analizini (ELA) "
    "daha az güvenilir yapar."
)

NON_JPEG_LIMITATION = (
    "Bu görsel JPEG biçiminde değil ({format}). Sıkıştırma analizi (ELA) "
    "JPEG için tasarlandığından sonuçları daha az anlamlıdır."
)

ELA_EXPLANATION = (
    "Sıkıştırma haritasında parlak görünen bölgeler, yeniden sıkıştırmada daha "
    "çok değişen yerlerdir. Keskin kenarlar, yazılar ve dokulu yüzeyler "
    "düzenlenmemiş görsellerde de doğal olarak parlak çıkar."
)


def _describe(finding: Finding) -> str | None:
    """Return a Turkish sentence for a finding, or None if it needs no sentence."""
    d = finding.data

    if finding.code == "BASIC_INFO":
        size_mb = d["file_size_bytes"] / (1024 * 1024)
        return (
            f"Görsel {d['width']}x{d['height']} piksel ({d['megapixels']} megapiksel), "
            f"{d['format']} biçiminde, {d['mode']} renk modunda ve {size_mb:.2f} MB boyutunda."
        )
    if finding.code == "CAMERA_INFO":
        name = " ".join(p for p in (d.get("make"), d.get("model")) if p)
        return f"Görselde kamera bilgisi var: {name}."
    if finding.code == "CAPTURE_DATE":
        return f"Çekim tarihi olarak şu kayıt görünüyor: {d['date']}."
    if finding.code == "SOFTWARE_TAG":
        return f"Yazılım alanında şu kayıt var: {d['software']}. Bu çoğunlukla cihazın sistem sürümüdür."
    if finding.code == "EDITING_SOFTWARE":
        return (
            f"Üst veride bir düzenleme programının adı geçiyor: {d['software']}. "
            "Görselin bu programdan geçmiş olması mümkündür. Her düzenleme "
            "yanıltıcı olmak zorunda değildir (kırpma, renk ayarı gibi)."
        )
    if finding.code == "GPS_PRESENT":
        return "Görselde konum (GPS) bilgisi var. Paylaşmadan önce bu bilgiyi silmek isteyebilirsiniz."
    if finding.code == "AI_GENERATOR_TRACE":
        return (
            "Üst veride yapay zekâ ile üretim araçlarına işaret eden izler bulundu. "
            "Bu izler görselin yapay zekâ ile üretilmiş olabileceğini düşündürür."
        )
    if finding.code == "ELA_RESULT":
        return (
            f"Sıkıştırma analizinde ortalama fark {d['mean_diff']}, en büyük fark "
            f"{d['max_diff']} (0-255 ölçeğinde) bulundu."
        )
    if finding.code == "ELA_NO_DIFFERENCE":
        return "Sıkıştırma analizinde hiç fark ölçülemedi. Bu çok düz veya daha önce çok sıkıştırılmış bir görsel olabilir."
    return None


def interpret(findings: list[Finding]) -> Report:
    """Build a plain-language report from all findings."""
    by_code = {f.code: f for f in findings}
    observations: list[str] = []
    limitations: list[str] = [GENERAL_LIMITATION]
    tips: list[str] = []

    # Observations: one sentence per finding that has a description
    for finding in findings:
        sentence = _describe(finding)
        if sentence:
            observations.append(sentence)

    # Limitations that depend on the situation
    if "NO_EXIF" in by_code:
        limitations.append(NO_EXIF_LIMITATION)
    if "SMALL_RESOLUTION" in by_code:
        limitations.append(SMALL_LIMITATION)
    if "ELA_NON_JPEG" in by_code:
        fmt = by_code["ELA_NON_JPEG"].data.get("format", "bilinmiyor")
        limitations.append(NON_JPEG_LIMITATION.format(format=fmt))
    if "ELA_RESULT" in by_code:
        limitations.append(ELA_EXPLANATION)

    # Overall level: based on clues, never on a "fake / real" decision
    level = "clear"
    if any(f.severity == Severity.NOTICE for f in findings):
        level = "notice"
    ela = by_code.get("ELA_RESULT")
    if ela and ela.data.get("strong_diff_ratio", 0) >= ELA_STRONG_RATIO_NOTICE:
        level = "notice"
        observations.append(
            "Sıkıştırma haritasında belirgin şekilde değişen geniş alanlar var. "
            "Haritayı inceleyip bu alanların doğal kenar/doku mu yoksa tutarsız "
            "bir yama mı olduğuna bakın."
        )
    if "AI_GENERATOR_TRACE" in by_code:
        level = "warning"

    # Practical tips
    tips.append("Görselin ilk paylaşıldığı kaynağı ve tarihini araştırın.")
    tips.append("Mümkünse görselin daha yüksek çözünürlüklü, orijinal halini isteyin.")
    tips.append("Bir sonuca yalnızca bu araca bakarak varmayın; farklı kaynaklarla doğrulayın.")

    return Report(
        verdict_level=level,
        headline=HEADLINES[level],
        observations=observations,
        limitations=limitations,
        tips=tips,
    )
