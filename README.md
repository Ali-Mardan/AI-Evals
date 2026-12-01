# AI Evals

Code and notes on checking LLM output automatically. It has two working pieces: an LLM-as-a-judge pipeline that scores model answers against a rubric, and a classifier that flags AI-written answers as factual, contradicted by their source, or irrelevant.

![Mean judge scores per rubric dimension for two models](docs/judge_scores.png)

## The problem

Reading model outputs by hand does not scale. Once you compare models, prompts or versions, you need a score you can compute and repeat. Two common ways are to ask a strong model to grade answers against a rubric, and to check an answer against the source text it should be based on. Both have known failure modes, such as a judge favoring its own answers, so the method matters as much as the number.

## What is here

### 1. LLM-as-a-judge pipeline (`judge_pipeline/`)

- `run_eval.py` sends 5 reasoning questions (math, logic, causal and commonsense) to `gpt-3.5-turbo` and `gpt-4o-mini`.
- `judge.py` asks `gpt-4o-mini` at temperature 0 to grade each answer. The judge reasons first, then returns JSON scores. If the JSON does not parse, it retries and then falls back to a regex.
- `rubric.py` defines four dimensions (accuracy, reasoning quality, completeness, conciseness), each on a 1 to 5 scale with every score level described. The overall score is the mean of the four.
- Results go to `results.csv`, one row per question and model, with the judge's one-line reason for each score.

### 2. Factuality classifier (`hackathon/`)

Built for a Data4Good competition: given a question, a context passage and an answer, label the answer factual, contradiction or irrelevant. `hackathon_classifier.py` runs locally with no API key:

1. **Irrelevant or not.** Cosine similarity between question and answer, using `all-MiniLM-L6-v2` embeddings. Low similarity means off topic.
2. **Contradiction or factual.** An NLI model (`nli-deberta-v3-small`) scores whether the context contradicts the answer.

Both thresholds are picked by grid search on the 21,021 training rows to maximize macro F1, since each class counts equally. `predictions.json` holds the labels for the 2,000 test rows.

### 3. Study notes

`evals/`, `ai_safety/`, `papers/`, `resources.md` and `knowledge_map.md` are my notes on eval methods, LLM-judge design, hallucination detection and AI safety.

## Result

On the 5 questions in `results.csv`, the judge gave `gpt-4o-mini` a mean overall score of 4.88 and `gpt-3.5-turbo` 4.72. `gpt-4o-mini` scored 5.00 on accuracy, reasoning quality and completeness; `gpt-3.5-turbo` scored 4.80 on each. Both scored 4.40 on conciseness.

What this run does and does not show:

- Five questions are too few to rank models, and most scores sit at the top of the scale, so this set is too easy to separate them.
- The judge is also one of the two models being judged, so it may favor its own answers. A fair comparison needs a judge outside the compared set, swapped answer order and a check against human labels (for example with Cohen's kappa).

The classifier's competition score is not recorded in this repo.

## Run it

Judge pipeline:

```bash
pip install openai
export OPENAI_API_KEY=...        # read from the environment, never stored in the code
python judge_pipeline/run_eval.py --verbose --output results.csv   # run from the repo root
```

Classifier (downloads two small Hugging Face models on first run):

```bash
pip install sentence-transformers scikit-learn numpy
python hackathon/hackathon_classifier.py
```

The chart above is rebuilt from `results.csv` by `python docs/plot_judge_scores.py results.csv docs/judge_scores.png`.

## Stack

Python, OpenAI API, sentence-transformers, Hugging Face cross-encoders, scikit-learn, matplotlib.

## License

MIT, see [LICENSE](LICENSE).
