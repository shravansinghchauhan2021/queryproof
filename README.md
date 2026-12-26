# QueryProof

An AI data analyst that answers business questions with SQL you can check, and says no when the data cannot answer.
Data: 99,441 real marketplace orders (Olist, Brazil, 2016-2018).

**Live demo:** https://queryproof.onrender.com (free hosting: after a quiet period the first visit takes about a minute)

## How it works

1. **Search** the semantic layer (`semantic/layer.yaml`) for business definitions that fit the question.
2. **Write**: the model answers, asks back or refuses, with SQL as structured output.
3. **Check**: parse the SQL, block anything but a read, run it as a read-only role, look for double counting and empty results. Problems go back to the model, at most twice.
4. **Vote** (version D): three candidates run in parallel and the majority result wins.
5. **Explain**: a short answer and chart. Any number that is not in the result is rejected.

## Results

**Olist, 77 locked questions, each asked 3 times (26 Dec 2026, Claude Haiku 5.5)**

| Version | Adds | Correct (95% interval) | Same result in all 3 runs | p50 / p95 latency | Cost per question |
|---|---|---|---|---|---|
| A | schema only | 61.0% (50-71) | 70% | 3.2 s / 5.3 s | $0.00036 |
| B | + semantic search | **94.4%** (87-98) | 84% | 3.4 s / 5.6 s | $0.00045 |
| C | + checks and repair | 92.6% (85-97) | 88% | 3.4 s / 6.0 s | $0.00045 |
| D | + voting | 93.1% (85-97) | 84% | 3.7 s / 5.9 s | $0.00135 |

- Semantic search made the difference: by majority of 3 runs, 28 questions became right and 1 became wrong.
- Repair was never triggered in version C on this set, so B and C behaved as the same system here; the gap between them is run-to-run variation. BIRD is where repair helped.
- All 25 explanations checked used only numbers found in the result. Latency excludes the explanation step.

- These scores were measured before one later fix. On the live site, "What is the repeat customer rate?" (a locked question that had passed) returned 3.06% instead of 3.04%: search found the metric but not the rule defining "valid orders". That rule is now added whenever a found definition uses the term. The locked set was not run again; the development score is unchanged at 93.0%.

**BIRD Mini-Dev, PostgreSQL (500 questions, strict execution accuracy)**

| System | Score |
|---|---|
| Claude Haiku 5.5, one fixed prompt ([published by BIRD](https://huggingface.co/datasets/birdsql/bird_mini_dev)) | 58.6% |
| A: one prompt | 64.6% (95% interval 60-69) |
| C: + checks and repair | **69.8%** (66-74) |
| D: + voting over 3 | 70.0% (66-74) |

Run on 26 Dec 2026 with Claude Haiku 5.5 through OpenRouter. C costs $0.0009 per question, D $0.0027.

- **Repair helps, by about 2 points.** It acted on 25 questions: 13 became right that A had wrong, 2 the reverse. The rest of the 5-point gap between A and C is on questions where both used the same prompt and no repair, so it is run-to-run variation.
- **Voting did not improve accuracy** (25 gained, 24 lost) and costs three times as much, so the app uses C. Agreement does work as a confidence signal: 75% correct when all three candidates agree (392 questions), 52% when they do not (108).
- The published score used BIRD's own prompt; its other settings are not stated, so the comparison is approximate.
- 24 of 1,500 answers first failed from dropped connections and were run again. Before that the scores were 63.4, 69.2 and 68.8. The unedited file is kept in `eval/results/`.
- 50 of the 500 questions were also used while developing. Without them, before the re-runs: 64.9, 69.3 and 69.1.

The harness is checked first: all 500 reference queries pass the safety layer and return unchanged results.

**Search quality (recall@5, 28 development questions):** vector 96.4%, hybrid 87.5%, full text 76.8%. Hybrid was the original plan; vector search is the default because it measured better. The sample is small.

## Run it

1. Copy `.env.example` to `.env` and add an OpenRouter key.
2. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and unzip it into `data/olist_raw/`.
3. Then:

```
docker compose up -d --wait db
docker compose run --rm app python scripts/load_olist.py
docker compose run --rm app python -m queryproof.semantic
docker compose up app
```

Open http://localhost:8000.

- Tests: `docker compose run --rm app python -m pytest -q`
- Evaluation: `docker compose run --rm app python eval/run_eval.py --split dev`
- BIRD: put `mini_dev_postgresql.jsonl` and `baseline_inference/schemas/postgresql.json` from the [dataset](https://huggingface.co/datasets/birdsql/bird_mini_dev) in `data/bird/`, then `docker compose --profile bird up -d --wait bird`, `docker compose run --rm app python scripts/bird_setup.py` and `docker compose run --rm app python eval/run_bird.py --check-gold` (add `--dev` and drop `--check-gold` to score the agent)
- MCP server: `docker compose run --rm -T app python -m queryproof.mcp_server`

## Test set

120 questions: 100 with reference SQL, 10 that should be asked back, 10 that should be refused. 43 are for development and 77 are locked for the final run.
Two results match when the values and their pairing match; row order, extra columns and rounding to 2 decimals are ignored.

## Known limits

- The test questions and the semantic layer were written together, so versions with search have an advantage over the schema-only baseline. BIRD is the outside check.
- The double-counting check reads direct joins; it does not follow every nested query.

## Credits

Brazilian E-Commerce Public Dataset by Olist, CC BY-NC-SA 4.0. Not included in this repository.

BIRD Mini-Dev, CC BY-SA 4.0. Not included in this repository.
