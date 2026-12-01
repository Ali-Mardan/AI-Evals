# LLM-as-a-Judge Evaluation Pipeline

A minimal but production-minded pipeline that evaluates frontier AI models against a **multi-layered rubric**, using GPT-4o-mini as the judge.

---

## What It Does

1. **Sends the same 5 reasoning questions** to two models (`gpt-3.5-turbo` and `gpt-4o-mini`)
2. **Judges each response** using a GPT-4o-mini judge with a structured, multi-dimensional rubric
3. **Outputs scored results** to `results.csv` with per-dimension scores and judge reasoning
4. **Prints a comparison summary** showing which model performs better across dimensions

---

## Architecture

```
run_eval.py          ← orchestrates the pipeline
   ├── calls models to evaluate (gpt-3.5, gpt-4o-mini)
   ├── passes each response to judge.py
   └── aggregates results → results.csv

judge.py             ← the judge
   ├── builds prompt via rubric.py
   ├── calls gpt-4o-mini at temperature=0
   └── extracts JSON scores with retry on parse failure

rubric.py            ← rubric definition
   ├── 4 dimensions: accuracy, reasoning_quality, completeness, conciseness
   └── anchored 1-5 scales + CoT-before-verdict prompt pattern
```

---

## Key Design Decisions

| Decision | Rationale |
|---|---|
| `temperature=0` for judge | Deterministic, reproducible scores |
| Chain-of-thought before scoring | Reduces anchoring bias; forces reasoning |
| JSON structured output | Eliminates ambiguous free-text parsing |
| Retry + fallback regex | LLM outputs are non-deterministic; hard failures happen |
| Judge model kept fixed across runs | Scores stay comparable. Note: in this run the judge (gpt-4o-mini) is also one of the evaluated models, so self-enhancement bias is possible |
| Anchored scales (not just 1-5) | Each score value is defined, reducing inter-judge variance |

---

## Setup

```bash
pip install openai
export OPENAI_API_KEY=your_key_here
```

## Run

```bash
# Standard run
python run_eval.py

# With judge reasoning printed
python run_eval.py --verbose

# Custom output file
python run_eval.py --output my_results.csv
```

---

## Output

`results.csv` columns:
- `question_id`, `domain`, `question`, `model`, `response`
- `accuracy`, `reasoning_quality`, `completeness`, `conciseness`, `overall` (scores 1-5)
- `*_reason` — judge's one-sentence justification per dimension

Console summary for the committed `results.csv` (5 questions per model):
```
Dimension              gpt-3.5-turbo       gpt-4o-mini
accuracy               4.80                5.00
reasoning_quality      4.80                5.00
completeness           4.80                5.00
conciseness            4.40                4.40
overall                4.72                4.88
```

---

## Extending This

- **Add more models**: append to `MODELS_TO_EVALUATE` in `run_eval.py`
- **Add context-grounded eval**: pass `context=` to `judge_response()` in `judge.py`
- **Add pairwise comparison**: modify `judge.py` to compare Response A vs B directly
- **Bias check**: swap model order and re-run; scores should be stable (position bias check)
- **Calibrate against human labels**: compare judge scores to ground-truth labels using Cohen's Kappa
