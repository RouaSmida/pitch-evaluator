# AI Pitch Deck Evaluator

Offline-first pitch evaluation MVP for the AI & Automation homework.

The app analyzes a pitch deck, returns a structured investor-style evaluation, and works without any paid API key by default.

## What This Project Does

- Accepts pitch deck text from the CLI or Streamlit UI
- Produces a structured evaluation with:
  - strengths
  - weaknesses
  - investor risks
  - scores
  - missing narrative sections
  - verdict
- Evaluates the deck across the required dimensions:
  - Investor Communication & Deck Clarity
  - Narrative & Founder Storytelling
  - Problem-Solution Fit
- Runs fully offline by default
- Includes a cleaned presentation deck for submission

## How To Run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the CLI demo

Use the bundled sample pitch deck:

```bash
python main.py
```

Run on your own text file:

```bash
python main.py --file path/to/deck.txt
```

Get raw JSON output:

```bash
python main.py --file deck.txt --json
```

Save the evaluation to a file:

```bash
python main.py --file deck.txt --save
```

### 3. Run the Streamlit app on Windows

Use the project virtual environment directly:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If `streamlit` is not recognized in PowerShell, always use the command above instead of `streamlit run app.py`.

## Streamlit Usage

1. Open the app.
2. Choose one of the input methods:
   - Paste Text
   - Upload File
   - Sample Deck
3. Click `Evaluate Pitch`.

## Project Structure

```
pitch_evaluator/
├── main.py              # CLI entry point & terminal renderer
├── llm_module.py        # Offline heuristic evaluator
├── prompt_module.py     # System prompt, user prompt builder, scoring rubric
├── app.py               # Streamlit web UI
├── requirements.txt
├── make_presentation.js # Legacy slide generator script
├── presentation_clean.pptx # Clean submission presentation
├── presentation.pptx    # Current presentation file in the workspace
└── samples/
    ├── sample_pitch.txt       # Example pitch deck used by default
    └── sample_output.json     # Reference output example
```

## Evaluation Output

The evaluator returns:

- `summary`
- `strengths`
- `weaknesses`
- `investor_risks`
- `scores`
- `missing_sections`
- `verdict`
- `verdict_rationale`

The score range is 0–10 for each of:

- `clarity`
- `narrative`
- `problem_solution_fit`

## Verdict Logic

- `INVEST` — average score at least 7.5 and no score below 6
- `MAYBE` — average score between 5.5 and 7.4
- `NO` — average score below 5.5 or any score at or below 3

## Offline-First Design

The default behavior is a local heuristic evaluator, so the project works with zero external spend and no API setup.

If you do nothing, the app stays in offline mode and still works end to end.

## Presentation File

For submission, use the cleaned presentation deck:

- `presentation_clean.pptx`

That version matches the offline MVP wording and does not rely on the old Claude-branded slides.

## Recommended Submission Contents

- `main.py`
- `app.py`
- `llm_module.py`
- `prompt_module.py`
- `requirements.txt`
- `README.md`
- `presentation_clean.pptx`
- `samples/sample_pitch.txt`
- `samples/sample_output.json`

## Notes

- `make_presentation.js` is kept only as a legacy generator script.
- The submission should not depend on regenerating the presentation.
- The app is intentionally offline-first so it can be reviewed without setup friction.
