# Home Credit NL-SQL QA

Simple pipeline that:

1. Loads CSV files from `raw_kaggle_data` into PostgreSQL.
2. Loads `HomeCredit_columns_description.csv` once into `metadata_column_descriptions`.
3. Uses DB schema + metadata table + known table relationships as context.
4. Converts a user question into SQL using an OpenAI-compatible LLM.
5. Executes SQL in PostgreSQL.
6. Sends SQL + query output to an OpenAI-compatible LLM to generate a natural-language answer.

## Files

- `app.py`: CLI + FastAPI endpoints.
- `requirements.txt`: dependencies.

## Prerequisites

- PostgreSQL server running on `localhost:5432`.
- Python 3.10+.
- An OpenAI-compatible LLM configured via environment variables (see `.env.example`).

## Environment Variables

Set these (in shell or `.env`):

- `POSTGRES_USER` (default: `postgres`)
- `POSTGRES_PASSWORD` (default: `postgres`)
- `POSTGRES_HOST` (default: `localhost`)
- `POSTGRES_PORT` (default: `5432`)
- `POSTGRES_DB` (default: `postgres`)
 (Azure-specific variables have been removed from this guide; use `OPENAI_API_KEY` / `OPENAI_BASE_URL` per `.env.example`).
- `CONVERSATION_MAX_TURNS` (default: `12`): max prior turns kept per `conversation_id` in server memory.
- `RULE_REGISTRY_PATH` (optional): path for approved rule registry JSON.
- `LIME_MODEL_DIR` (optional): folder for persisted SHAP model artifacts (name kept for compatibility).

## Install

```bash
pip install -r requirements.txt
```

## CLI Usage

From `raw_kaggle_data/nl_sql_qa`:

### 1) Ingest all CSV files to PostgreSQL

```bash
python app.py --data-dir .. --ingest
```

### 2) Quick ingest with samples (faster testing)

```bash
python app.py --data-dir .. --ingest --sample-rows 50000
```

### 3) Load metadata table once

```bash
python app.py --data-dir .. --load-metadata
```

### 4) Ask a question

```bash
python app.py --data-dir .. --question "What is the average AMT_CREDIT by NAME_CONTRACT_TYPE in application_train?"
```

Follow-up in the CLI: copy the printed `Conversation id`, then:

```bash
python app.py --data-dir .. --conversation-id "<that-id>" --question "Which quarter had the highest value?"
```

### 5) Ingest + metadata + ask in one run

```bash
python app.py --data-dir .. --ingest --sample-rows 10000 --load-metadata --question "How many unique customers are in bureau?"
```

## API Usage

From `raw_kaggle_data/nl_sql_qa`:

### 1) Start API server

```bash
uvicorn app:app --reload
```

### Streamlit test UI (recommended)

In a second terminal:

```bash
streamlit run streamlit_app.py
```

The UI gives workflow tabs for:
- Talk to data with follow-up context
- Draft/evaluate/register/list/apply rules
- Hypothesis testing vs null
- LIME model training and per-customer explanation

### 2) Health check

```bash
curl http://127.0.0.1:8000/health
```

### 3) Ask a question

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"How many unique customers are in bureau?\",\"limit_rows\":200}"
```

Optional **`profile: true`** in the JSON body returns **`timings_ms`**: per-step wall times in milliseconds (`llm_generate_sql_ms`, `execute_sql_ms`, `llm_natural_answer_ms`, `total_ms`, etc.) so you can see which stage dominates.

### Logging and token usage

- The app writes structured logs to `raw_kaggle_data/nl_sql_qa/logs/app.log` by default.
- Override path with env var: `APP_LOG_FILE`.
- Each `/ask` success log includes:
  - request id, conversation id
  - question and generated SQL (truncated)
  - row count and timings
  - token usage per LLM step:
    - `llm_generate_sql`
    - `llm_repair_sql` (if used)
    - `llm_natural_answer`
    - `aggregate` (prompt/completion/total)
- Failures are logged as `ask_error` with error detail.

### 4) Follow-up questions (same thread)

First call returns `conversation_id`. Send it on the next request so the model sees prior question, SQL, preview, and answer:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d "{\"conversation_id\":\"<paste-from-previous-response>\",\"question\":\"Which quarter had the highest collection?\",\"limit_rows\":200}"
```

To drop server-side memory for a thread:

```bash
curl -X DELETE http://127.0.0.1:8000/conversation/<conversation_id>
```

### 5) Draft a human-readable rule from natural language

```bash
curl -X POST http://127.0.0.1:8000/rule/draft \
  -H "Content-Type: application/json" \
  -d "{
    \"rule_intent\":\"Customers with high POS delinquency and high credit-card utilization are early warning candidates\",
    \"table_name\":\"master_ews_fibo\",
    \"target_column\":\"EWS_LABEL\",
    \"profile\":true
  }"
```

Returns:
- `where_clause` you can review/edit
- `rationale` in business language
- `example_sql` to inspect the segment directly

You can change `target_column` to any label used in your workflow (not just `EWS_LABEL`).

### 6) Evaluate a drafted rule (support, lift, significance vs null)

```bash
curl -X POST http://127.0.0.1:8000/rule/evaluate \
  -H "Content-Type: application/json" \
  -d "{
    \"table_name\":\"master_ews_fibo\",
    \"target_column\":\"EWS_LABEL\",
    \"positive_value\":\"1\",
    \"where_clause\":\"\\\"POS_SK_DPD_MAX\\\" >= 30 AND \\\"CC_UTILISATION_MAX\\\" >= 0.95\",
    \"alpha\":0.05,
    \"alternative\":\"greater\"
  }"
```

Returns:
- segment size (`rule_n`) and positives (`rule_positive_n`)
- `rule_rate`, `base_rate`, `lift`
- `z_score`, `p_value`, and `reject_null`
- banker-friendly `summary`

### 7) Test a hypothesis against a null (end-to-end)

```bash
curl -X POST http://127.0.0.1:8000/hypothesis/test \
  -H "Content-Type: application/json" \
  -d "{
    \"hypothesis\":\"Borrowers with late installments and high bureau delinquency are more likely to be EWS positive\",
    \"null_hypothesis\":\"Matched borrowers have the same EWS positive rate as others\",
    \"table_name\":\"master_ews_fibo\",
    \"target_column\":\"EWS_LABEL\",
    \"positive_value\":\"1\",
    \"alternative\":\"greater\",
    \"alpha\":0.05,
    \"profile\":true
  }"
```

This combines:
- NL hypothesis -> rule draft
- statistical test vs null
- follow-up question suggestions for deeper analysis

### 8) Register approved tested rules

```bash
curl -X POST http://127.0.0.1:8000/rule/register \
  -H "Content-Type: application/json" \
  -d "{
    \"rule_name\":\"High POS + CC Stress\",
    \"table_name\":\"master_ews_fibo\",
    \"target_column\":\"EWS_LABEL\",
    \"positive_value\":\"1\",
    \"where_clause\":\"\\\"POS_SK_DPD_MAX\\\" >= 30 AND \\\"CC_UTILISATION_MAX\\\" >= 0.95\",
    \"alpha\":0.05,
    \"alternative\":\"greater\",
    \"min_lift\":1.10,
    \"min_rule_n\":200,
    \"require_reject_null\":true,
    \"owner\":\"risk_policy\"
  }"
```

This evaluates and stores approved rules in the registry JSON.

### 9) List registered rules

```bash
curl "http://127.0.0.1:8000/rule/list?status=approved"
```

### 10) Apply registered rules to a customer

```bash
curl -X POST http://127.0.0.1:8000/rule/apply-customer \
  -H "Content-Type: application/json" \
  -d "{
    \"customer_id\":100002,
    \"table_name\":\"master_ews_fibo\",
    \"id_column\":\"SK_ID_CURR\"
  }"
```

### 11) Train a ready-to-use SHAP explainer model

```bash
curl -X POST http://127.0.0.1:8000/ews/shap/train \
  -H "Content-Type: application/json" \
  -d "{
    \"table_name\":\"master_ews_fibo\",
    \"id_column\":\"SK_ID_CURR\",
    \"target_column\":\"EWS_LABEL\",
    \"positive_value\":\"1\",
    \"sample_rows\":120000
  }"
```

This returns a `model_id` and `model_path` (persisted on disk).
Default save location:
- `nl_sql_qa/models/<model_id>.pkl`
- `nl_sql_qa/models/latest_model_id.txt`
Override with: `LIME_MODEL_DIR=/absolute/path`

### 12) Explain why a specific customer was selected (SHAP + AI narrative)

```bash
curl -X POST http://127.0.0.1:8000/ews/shap/explain \
  -H "Content-Type: application/json" \
  -d "{
    \"model_id\":\"<paste-model-id>\",
    \"customer_id\":100002,
    \"top_k\":8,
    \"profile\":true
  }"
```

Returns:
- predicted positive-class probability
- predicted label
- top local feature contributions (SHAP)
- natural-language banker explanation for this customer

### API endpoints

- `GET /health`: service health check.
- `DELETE /conversation/{conversation_id}`: clear in-memory history for that id.
- `POST /ask`: generate SQL, query Postgres, return `conversation_id` + SQL + preview + natural language answer.
- `POST /rule/draft`: convert banker NL intent into a safe SQL `where_clause`.
- `POST /rule/evaluate`: quantify rule support/risk lift and significance.
- `POST /rule/register`: validate thresholds and persist tested approved rules.
- `GET /rule/list`: list registered rules (optionally by status).
- `POST /rule/apply-customer`: show which registered rules a customer matches.
- `POST /hypothesis/test`: draft rule from hypothesis + test null + return suggested follow-ups.
- `POST /ews/shap/train`: train and register a SHAP-ready model.
- `POST /ews/shap/explain`: explain one customer prediction with SHAP + AI summary.
- `POST /ews/rule-model/train`: train an interpretable signal model, return top features and extracted high-risk rules.
- `POST /ews/lime/train`: backward-compatible alias to `/ews/shap/train`.
- `POST /ews/lime/explain`: backward-compatible alias to `/ews/shap/explain`.

## Question benchmark tests

From `raw_kaggle_data/nl_sql_qa` (needs Postgres, metadata table, OpenAI-compatible LLM env):

```bash
pip install -r requirements.txt
python -m pytest tests/test_nl_questions.py -v
```

Run questions **in parallel** (uses `pytest-xdist`; may hit Azure rate limits if workers are high):

```bash
python run_question_suite.py --parallel
# or:
python -m pytest tests/test_nl_questions.py -n auto -v --tb=short
```

Each passing test calls `/ask` with **`profile: true`**, saves step timings under `tests/timing_artifacts/<question_id>.json`, then you can aggregate:

```bash
python tests/summarize_timings.py
```

Shows **mean / max / stdev ms** per step across all questions (slowest average step is printed at the bottom).

Slowest **tests** (end-to-end wall clock per question):

```bash
python -m pytest tests/test_nl_questions.py -n auto --durations=15
```

Summary script (pass / skip / fail counts, sequential):

```bash
python run_question_suite.py
```

Tests **skip** questions when required tables are missing in `public` (for example if only `application_train` and `bureau` are loaded).

## Notes

- SQL generation is restricted to `SELECT` statements.
- Query execution wraps generated SQL with an outer `LIMIT`.
- Relationship graph is defined in code and can be extended in `RELATIONSHIPS`.
- `/ask` uses metadata from Postgres table `metadata_column_descriptions` (no CSV reads per request).
