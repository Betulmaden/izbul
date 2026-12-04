from src.interpreter import interpret
from src.models import Finding, Severity


def _text(report) -> str:
    return " ".join([report.headline, *report.observations, *report.limitations, *report.tips])


def test_no_findings_is_clear():
    assert interpret([]).verdict_level == "clear"


def test_general_limitation_always_present():
    assert any("kanıt değil" in item for item in interpret([]).limitations)


def test_no_exif_explains_platforms():
    report = interpret([Finding("metadata", "NO_EXIF")])
    assert any("WhatsApp" in item for item in report.limitations)


def test_editing_software_raises_level_to_notice():
    findings = [Finding("metadata", "EDITING_SOFTWARE", Severity.NOTICE, {"software": "Photoshop"})]
    assert interpret(findings).verdict_level == "notice"


def test_ai_trace_raises_level_to_warning():
    findings = [Finding("metadata", "AI_GENERATOR_TRACE", Severity.WARNING, {"matches": ["x"]})]
    assert interpret(findings).verdict_level == "warning"


def test_small_resolution_adds_limitation():
    report = interpret([Finding("profile", "SMALL_RESOLUTION", Severity.NOTICE)])
    assert any("düşük çözünürlüklü" in item for item in report.limitations)


def test_never_uses_absolute_verdict_words():
    findings = [
        Finding("metadata", "AI_GENERATOR_TRACE", Severity.WARNING, {"matches": ["x"]}),
        Finding("metadata", "NO_EXIF"),
    ]
    text = _text(interpret(findings)).lower()
    for forbidden in ("%100", "kesinlikle sahte", "kesinlikle gerçek", "bu görsel sahtedir"):
        assert forbidden not in text
