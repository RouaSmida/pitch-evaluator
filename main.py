"""
AI Pitch Deck Evaluator — Main Entry Point
Usage:
    python main.py                          # evaluate sample pitch
    python main.py --file path/to/pitch.txt
    python main.py --text "Your pitch here..."
    python main.py --file deck.txt --json   # output raw JSON
    python main.py --file deck.txt --save   # save JSON to output file
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from llm_module import evaluate_pitch, compute_average_score


# ── Terminal color codes ──────────────────────────────────────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    RED    = "\033[91m"
    CYAN   = "\033[96m"
    BLUE   = "\033[94m"
    DIM    = "\033[2m"
    WHITE  = "\033[97m"


def _score_color(score: int) -> str:
    if score >= 8:
        return C.GREEN
    if score >= 6:
        return C.YELLOW
    return C.RED


def _verdict_color(verdict: str) -> str:
    return {
        "Invest": C.GREEN,
        "Maybe":  C.YELLOW,
        "No":     C.RED,
    }.get(verdict, C.WHITE)


def _score_bar(score: int, max_score: int = 10, width: int = 20) -> str:
    filled = int((score / max_score) * width)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {score}/{max_score}"


def render_terminal(evaluation: dict, pitch_source: str = "") -> None:
    """Print a clean, readable evaluation report to the terminal."""
    avg = compute_average_score(evaluation["scores"])
    verdict = evaluation["verdict"]

    print()
    print(f"{C.BOLD}{C.CYAN}{'═' * 62}{C.RESET}")
    print(f"{C.BOLD}{C.WHITE}  AI PITCH DECK EVALUATOR  •  VC-Style Analysis{C.RESET}")
    if pitch_source:
        print(f"{C.DIM}  Source: {pitch_source}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{'═' * 62}{C.RESET}")

    # Summary
    print(f"\n{C.BOLD}EXECUTIVE SUMMARY{C.RESET}")
    print(f"{C.DIM}{'─' * 62}{C.RESET}")
    print(f"  {evaluation['summary']}\n")

    # Scores
    print(f"{C.BOLD}SCORES{C.RESET}")
    print(f"{C.DIM}{'─' * 62}{C.RESET}")
    scores = evaluation["scores"]
    labels = {
        "clarity":              "Investor Clarity      ",
        "narrative":            "Narrative & Story     ",
        "problem_solution_fit": "Problem-Solution Fit  ",
    }
    for key, label in labels.items():
        score = scores[key]
        color = _score_color(score)
        bar = _score_bar(score)
        print(f"  {label}  {color}{bar}{C.RESET}")

    avg_color = _score_color(int(avg))
    print(f"\n  {'Average Score         '}"
          f"  {avg_color}{_score_bar(avg, width=20)}{C.RESET}\n")

    # Strengths
    print(f"{C.BOLD}STRENGTHS{C.RESET}")
    print(f"{C.DIM}{'─' * 62}{C.RESET}")
    for s in evaluation["strengths"]:
        print(f"  {C.GREEN}✓{C.RESET}  {s}")

    # Weaknesses
    print(f"\n{C.BOLD}WEAKNESSES{C.RESET}")
    print(f"{C.DIM}{'─' * 62}{C.RESET}")
    for w in evaluation["weaknesses"]:
        print(f"  {C.YELLOW}△{C.RESET}  {w}")

    # Investor Risks
    print(f"\n{C.BOLD}INVESTOR RISKS{C.RESET}")
    print(f"{C.DIM}{'─' * 62}{C.RESET}")
    for r in evaluation["investor_risks"]:
        print(f"  {C.RED}⚠{C.RESET}  {r}")

    # Missing Sections
    if evaluation.get("missing_sections"):
        print(f"\n{C.BOLD}MISSING NARRATIVE SECTIONS{C.RESET}")
        print(f"{C.DIM}{'─' * 62}{C.RESET}")
        sections = ", ".join(evaluation["missing_sections"])
        print(f"  {C.RED}✗{C.RESET}  {sections}")

    # Verdict
    vc = _verdict_color(verdict)
    print(f"\n{C.BOLD}{C.CYAN}{'═' * 62}{C.RESET}")
    print(f"  {C.BOLD}VERDICT:{C.RESET}  {vc}{C.BOLD}{verdict.upper()}{C.RESET}")
    print(f"  {C.DIM}{evaluation['verdict_rationale']}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{'═' * 62}{C.RESET}\n")


def load_pitch(args) -> tuple[str, str]:
    """Load pitch text from CLI args. Returns (pitch_text, source_label)."""
    if args.text:
        return args.text, "inline text"

    if args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"Error: file not found — {args.file}", file=sys.stderr)
            sys.exit(1)
        return path.read_text(encoding="utf-8"), str(path)

    # Default: use bundled sample
    sample_path = Path(__file__).parent / "samples" / "sample_pitch.txt"
    if not sample_path.exists():
        print("Error: no input provided and sample pitch not found.", file=sys.stderr)
        sys.exit(1)
    print(f"{C.DIM}No input specified — using sample pitch deck.{C.RESET}")
    return sample_path.read_text(encoding="utf-8"), str(sample_path)


def save_output(evaluation: dict, source: str) -> str:
    """Save evaluation to a timestamped JSON file. Returns the output path."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path(__file__).parent / "samples"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / f"evaluation_{timestamp}.json"
    payload = {
        "source": source,
        "evaluated_at": datetime.now().isoformat(),
        "average_score": compute_average_score(evaluation["scores"]),
        **evaluation,
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return str(out_path)


def main():
    parser = argparse.ArgumentParser(
        description="AI Pitch Deck Evaluator — offline-first pitch analysis"
    )
    parser.add_argument("--file", help="Path to a .txt pitch deck file")
    parser.add_argument("--text", help="Pitch deck content as a string")
    parser.add_argument("--json", action="store_true", help="Print raw JSON output")
    parser.add_argument("--save", action="store_true", help="Save evaluation to JSON file")
    args = parser.parse_args()

    pitch_text, source = load_pitch(args)

    print(f"{C.DIM}Evaluating pitch deck...{C.RESET}", end="", flush=True)
    try:
        evaluation = evaluate_pitch(pitch_text)
    except ValueError as e:
        print(f"\n{C.RED}Parse error:{C.RESET} {e}", file=sys.stderr)
        sys.exit(1)

    print(f"\r{' ' * 30}\r", end="")  # clear the "Evaluating..." line

    if args.json:
        evaluation["average_score"] = compute_average_score(evaluation["scores"])
        print(json.dumps(evaluation, indent=2))
    else:
        render_terminal(evaluation, pitch_source=source)

    if args.save:
        out_path = save_output(evaluation, source)
        print(f"{C.DIM}Evaluation saved to: {out_path}{C.RESET}\n")


if __name__ == "__main__":
    main()
