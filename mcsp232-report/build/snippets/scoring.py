"""matching/scoring.py - pure functions of the approved match-score formula.

Match Score = 100 * (w1 * cosine_similarity + w2 * weighted_skill_overlap),  w1 + w2 = 1
Design reference: Sec. 3.5.6 - 3.5.8.  No database or framework access here.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

import numpy as np


@dataclass(frozen=True)
class ScoreResult:
    match_score: float        # 0..100, two decimals
    semantic_score: float     # 0..1, four decimals
    skill_score: float        # 0..1, four decimals
    matched: tuple[int, ...]  # required skill ids present in the resume
    missing: tuple[int, ...]  # required skill ids absent, heaviest weight first


def _round_half_up(value: float, places: int) -> float:
    quantum = Decimal(1).scaleb(-places)
    return float(Decimal(repr(value)).quantize(quantum, rounding=ROUND_HALF_UP))


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Return max(0, cos(a, b)).

    Input : a, b - 1-D float arrays of equal length (unit length in practice).
    Output: float in [0, 1]; 0.0 if either vector has zero length.
    """
    norm_a, norm_b = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    cos = float(np.dot(a, b)) / (norm_a * norm_b)
    return min(1.0, max(0.0, cos))


def weighted_skill_overlap(required: dict[int, float], have: set[int]):
    """Return (WSO, matched, missing).

    required: {skill_id: weight} with 0 < weight <= 1 (JOB_SKILL)
    have    : skill ids found in the resume (RESUME_SKILL)
    WSO = sum(weight of required skills present) / sum(weight of all required skills)
    """
    total = sum(required.values())
    if total <= 0:
        return 0.0, (), tuple(sorted(required))
    matched = tuple(sorted(s for s in required if s in have))
    missing = tuple(sorted((s for s in required if s not in have),
                           key=lambda s: (-required[s], s)))
    hit = sum(required[s] for s in matched)
    return hit / total, matched, missing


def match_score(resume_vec: np.ndarray, job_vec: np.ndarray,
                required: dict[int, float], have: set[int], w1: float) -> ScoreResult:
    """Composite score of one resume-job pair (see module docstring)."""
    if not 0.0 <= w1 <= 1.0:
        raise ValueError("w1 must lie in [0, 1]")
    w2 = 1.0 - w1
    semantic = cosine_similarity(resume_vec, job_vec)
    wso, matched, missing = weighted_skill_overlap(required, have)
    raw = 100.0 * (w1 * semantic + w2 * wso)
    return ScoreResult(
        match_score=_round_half_up(min(100.0, max(0.0, raw)), 2),
        semantic_score=_round_half_up(semantic, 4),
        skill_score=_round_half_up(wso, 4),
        matched=matched,
        missing=missing,
    )
