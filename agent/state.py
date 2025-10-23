"""State definitions for the document assistant agent."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Rubric:
    """Structured information extracted from an application question."""

    competencies: List[str]
    tone: str
    must_include: List[str]
    avoid: List[str]
    length_limit: Optional[int] = None
    structure_hint: Optional[List[str]] = None


@dataclass
class StructuredExperience:
    """Experience transformed into a structured format."""

    title: str
    summary: str
    relevance_score: float
    highlights: List[str] = field(default_factory=list)


@dataclass
class ReviewReport:
    """Quality report returned by the reviewer node."""

    ai_like_score: float
    fit_score: float
    duplicate_rate: str
    notes: str


@dataclass
class AgentArtifacts:
    rubric: Optional[Rubric] = None
    structured_experiences: List[StructuredExperience] = field(default_factory=list)
    draft: Optional[str] = None
    final: Optional[str] = None
    review_report: Optional[ReviewReport] = None


StateDict = Dict[str, object]
