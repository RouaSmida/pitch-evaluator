"""
Evaluation module for the AI Pitch Deck Evaluator.
Provides an offline heuristic evaluator for the MVP.
"""

import re

from prompt_module import get_narrative_flow_checklist

SECTION_PATTERNS = [
    ("Cover", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?COVER\b", re.I)),
    ("Problem", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?PROBLEM\b", re.I)),
    ("Solution", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?SOLUTION\b", re.I)),
    ("Product", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?PRODUCT\b", re.I)),
    ("Market", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?MARKET\b", re.I)),
    ("Business Model", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?BUSINESS\s+MODEL\b", re.I)),
    ("Traction", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?TRACTION\b", re.I)),
    ("GTM", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?(?:GO\s*-?\s*TO\s*-?\s*MARKET|GTM)\b", re.I)),
    ("Team", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?TEAM\b", re.I)),
    ("Ask", re.compile(r"^\s*(?:SLIDE\s*\d+\s*[—-]\s*)?(?:ASK|THE\s+ASK)\b", re.I)),
]
def evaluate_pitch(pitch_text: str) -> dict:
    """Return a structured pitch evaluation using offline heuristics."""
    return _local_evaluate_pitch(pitch_text)


def _local_evaluate_pitch(pitch_text: str) -> dict:
    """Heuristic offline evaluation used when the API is unavailable."""
    text = pitch_text.strip()
    lines = [line.rstrip() for line in text.splitlines()]
    found_sections = _extract_sections(lines)
    required_sections = ["Problem", "Solution", "Product", "Market", "Business Model", "Traction", "GTM", "Team", "Ask"]
    missing_sections = [section for section in required_sections if section not in found_sections]

    word_count = len(re.findall(r"\b\w+\b", text))
    number_count = len(re.findall(r"\d[\d,\.\-%$]*", text))
    bullet_count = sum(1 for line in lines if line.strip().startswith(("-", "•", "→", "*")))
    average_line_length = sum(len(line) for line in lines) / max(len(lines), 1)

    scores = {
        "clarity": _score_clarity(text, word_count, number_count, bullet_count, average_line_length, found_sections),
        "narrative": _score_narrative(found_sections, missing_sections),
        "problem_solution_fit": _score_problem_solution_fit(text, found_sections, number_count),
    }

    average_score = compute_average_score(scores)
    verdict = _local_verdict(scores, average_score)
    strengths = _local_strengths(text, found_sections, scores, number_count)
    weaknesses = _local_weaknesses(missing_sections, scores, average_line_length, number_count)
    investor_risks = _local_risks(missing_sections, text, scores)

    return {
        "summary": _local_summary(found_sections, missing_sections, scores, verdict),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "investor_risks": investor_risks,
        "scores": scores,
        "missing_sections": missing_sections,
        "verdict": verdict,
        "verdict_rationale": _local_verdict_rationale(verdict, average_score, scores),
    }


def _extract_sections(lines: list[str]) -> list[str]:
    found: list[str] = []
    for line in lines:
        for section_name, pattern in SECTION_PATTERNS:
            if pattern.search(line) and section_name not in found:
                found.append(section_name)
    return found


def _score_clarity(text: str, word_count: int, number_count: int, bullet_count: int, average_line_length: float, found_sections: list[str]) -> int:
    score = 5

    if len(found_sections) >= 7:
        score += 1
    if number_count >= 6:
        score += 1
    if bullet_count >= 4:
        score += 1
    if word_count >= 200:
        score += 1
    if average_line_length <= 100:
        score += 1
    if average_line_length > 140:
        score -= 1
    if len(re.findall(r"\b[A-Z]{6,}\b", text)) >= 6:
        score -= 1

    return max(0, min(10, score))


def _score_narrative(found_sections: list[str], missing_sections: list[str]) -> int:
    score = 4
    expected_order = ["Cover", "Problem", "Solution", "Product", "Market", "Business Model", "Traction", "GTM", "Team", "Ask"]
    positions = [found_sections.index(section) for section in expected_order if section in found_sections]

    if len(found_sections) >= 8:
        score += 2
    if "Cover" in found_sections:
        score += 1
    if "Ask" in found_sections:
        score += 1
    if not missing_sections:
        score += 1
    if positions == sorted(positions) and len(positions) >= 4:
        score += 1
    if len(missing_sections) >= 3:
        score -= 1

    return max(0, min(10, score))


def _score_problem_solution_fit(text: str, found_sections: list[str], number_count: int) -> int:
    score = 4
    lower_text = text.lower()

    if "Problem" in found_sections and "Solution" in found_sections:
        score += 2
    if any(word in lower_text for word in ["pain", "pain point", "unmet", "inefficien", "costly", "slow", "friction", "crisis"]):
        score += 1
    if any(word in lower_text for word in ["alternative data", "directly", "solve", "addresses", "score", "disburse", "workflow", "workflow"]):
        score += 1
    if any(word in lower_text for word in ["repayment", "borrowers", "users", "growth", "traction", "nps", "pilot", "validated"]):
        score += 1
    if number_count >= 8:
        score += 1
    if "Problem" not in found_sections or "Solution" not in found_sections:
        score -= 1

    return max(0, min(10, score))


def _local_strengths(text: str, found_sections: list[str], scores: dict, number_count: int) -> list[str]:
    strengths: list[str] = []

    if len(found_sections) >= 8:
        strengths.append("The deck follows a full investor narrative with most core sections present in order.")
    if number_count >= 8:
        strengths.append("The pitch uses concrete numbers and operational metrics instead of staying purely qualitative.")
    if scores["problem_solution_fit"] >= 7:
        strengths.append("The problem and solution are connected in a way that reads like a plausible venture thesis.")
    if any(word in text.lower() for word in ["traction", "repayment", "growth", "users", "borrowers", "revenue"]):
        strengths.append("There are early validation signals that reduce the amount of pure speculation.")

    while len(strengths) < 3:
        filler = [
            "The deck is structured enough to be evaluated quickly by an investor.",
            "The concept is easy to summarize in a partner meeting.",
            "The pitch shows a clear startup problem/solution framing.",
        ]
        strengths.append(filler[len(strengths) % len(filler)])

    return strengths[:4]


def _local_weaknesses(missing_sections: list[str], scores: dict, average_line_length: float, number_count: int) -> list[str]:
    weaknesses: list[str] = []

    if missing_sections:
        weaknesses.append(f"Missing narrative sections weaken the story flow: {', '.join(missing_sections[:4])}.")
    if average_line_length > 120:
        weaknesses.append("Some slides are dense enough to risk readability and fast investor comprehension.")
    if number_count < 4:
        weaknesses.append("The deck does not use enough quantification to support the claims with evidence.")
    if scores["clarity"] < 6:
        weaknesses.append("The communication quality is uneven and may slow down a partner-level read.")
    if scores["problem_solution_fit"] < 6:
        weaknesses.append("The problem-solution link is not strong enough yet to feel venture-scale.")

    while len(weaknesses) < 3:
        filler = [
            "The deck could be tighter and more investor-ready in its phrasing.",
            "Some claims would benefit from clearer evidence or external validation.",
            "The story could be more concise without losing substance.",
        ]
        weaknesses.append(filler[len(weaknesses) % len(filler)])

    return weaknesses[:4]


def _local_risks(missing_sections: list[str], text: str, scores: dict) -> list[str]:
    risks: list[str] = []
    lower_text = text.lower()

    if "Team" in missing_sections:
        risks.append("Team risk — investors usually discount decks that do not clearly show founder-market fit.")
    if "Ask" in missing_sections:
        risks.append("Fundraising risk — without a clear ask, it is harder to assess how capital translates into milestones.")
    if "Traction" in missing_sections:
        risks.append("Execution risk — missing traction makes the thesis depend too much on future promises.")
    if scores["problem_solution_fit"] < 6:
        risks.append("Thesis risk — the problem-solution fit is not yet convincing enough for a venture-scale bet.")
    if any(word in lower_text for word in ["regulation", "regulatory", "compliance"]):
        risks.append("Regulatory risk — any regulated category needs explicit operational clarity before investment.")

    while len(risks) < 3:
        filler = [
            "Market risk — the deck still needs sharper evidence that demand will scale efficiently.",
            "Moat risk — differentiation should be stated more explicitly against close substitutes.",
            "Validation risk — more third-party proof would strengthen the investor case.",
        ]
        risks.append(filler[len(risks) % len(filler)])

    return risks[:4]


def _local_summary(found_sections: list[str], missing_sections: list[str], scores: dict, verdict: str) -> str:
    if missing_sections:
        missing_phrase = ", ".join(missing_sections[:3])
        tail = f"The main gaps are in {missing_phrase}."
    else:
        tail = "The narrative is complete enough to read like a real fundraising deck."

    return (
        f"Offline heuristic evaluation. The deck scores well on structure and evidence, with the strongest signals coming from the narrative flow and the amount of quantification in the pitch. {tail} The overall verdict is {verdict.upper()} based on the balance of clarity, story, and problem-solution fit."
    )


def _local_verdict_rationale(verdict: str, average_score: float, scores: dict) -> str:
    if verdict == "Invest":
        return f"Strong enough overall for a first partner read: average {average_score:.1f}, with no dimension falling apart."
    if verdict == "Maybe":
        return f"Promising, but the average of {average_score:.1f} leaves at least one material gap that needs work before a serious investor conversation."
    return f"The average of {average_score:.1f} indicates the deck is not yet investable on first screen."


def _local_verdict(scores: dict, average_score: float) -> str:
    if average_score >= 7.5 and min(scores.values()) >= 6:
        return "Invest"
    if average_score < 5.5 or min(scores.values()) <= 3:
        return "No"
    return "Maybe"


def compute_average_score(scores: dict) -> float:
    """Compute the average of the three evaluation scores."""
    values = [scores["clarity"], scores["narrative"], scores["problem_solution_fit"]]
    return round(sum(values) / len(values), 1)
