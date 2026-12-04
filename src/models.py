"""Shared data structures used by all analysis modules."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    """How much attention a finding deserves."""

    INFO = "info"        # Neutral information
    NOTICE = "notice"    # Worth a look, not suspicious on its own
    WARNING = "warning"  # A clear trace the user should know about


@dataclass
class Finding:
    """A single technical observation produced by an analysis module.

    Modules only describe WHAT was found. Turning it into plain
    Turkish text is the job of the interpreter module.
    """

    module: str                      # e.g. "metadata"
    code: str                        # e.g. "NO_EXIF"
    severity: Severity = Severity.INFO
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class Report:
    """Plain-language summary shown to the user."""

    verdict_level: str                                      # "clear" | "notice" | "warning"
    headline: str                                           # one-sentence overall result
    observations: list[str] = field(default_factory=list)   # what was found
    limitations: list[str] = field(default_factory=list)    # what the tool cannot tell
    tips: list[str] = field(default_factory=list)           # what the user should check
