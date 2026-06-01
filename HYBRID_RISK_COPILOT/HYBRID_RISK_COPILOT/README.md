# AI-Powered Credit Risk Intelligence Platform

This project is a lightweight credit risk platform built on the Home Credit Default Risk dataset. It includes exploratory data analysis, a machine learning model, explainable AI, a talk-to-data interface, business rules, and a Streamlit UI.

The goal is simple: help a credit team understand applicants better, score risk, explain decisions, and explore data in plain English.

## What This Project Covers

This repository is organized to match the assignment requirements:

1. Data understanding and EDA
2. Talk-to-data using SQL
3. Machine learning for default prediction
4. Explainable AI for per-customer reasoning
5. Multi-section Streamlit UI
6. Dockerized deployment files

## Dataset

- Dataset: Home Credit Default Risk
- Kaggle link: https://www.kaggle.com/competitions/home-credit-default-risk/data
- Main EDA file used here: `home_credit_future_dpd_labels.csv`

## Business Goal

Banks need faster credit decisions, but they also need explanations. This platform helps with:

- identifying high-risk applicants early
- giving a risk score and a risk band
- explaining why a prediction was made
- letting analysts ask questions in plain English
- turning model results into readable business rules

## Project Structure

The repository is kept in a simple submission-friendly structure:

```text
HYBRID_RISK_COPILOT/
   data/
      raw/
      processed/
   docs/
      architecture/
      governance/
      results/
   pipelines/
      ingestion/
      notebooks/
   services/
      api/
      ui/
   scripts/
   tests/
   docker-compose.yml
   .env.example
   README.md
```

### How this maps to the assignment image

- `data/` -> dataset files and processed outputs
- `docs/` -> documentation, architecture notes, governance notes, and presentation-ready results
- `pipelines/notebooks/` -> EDA and feature work
- `services/api/` -> machine learning, talk-to-data, explainability, and rule APIs
- `services/ui/` -> Streamlit UI
- `scripts/` -> helper scripts such as EDA and startup scripts
- `docker-compose.yml` -> multi-container setup
- `.env.example` -> required environment variables
- `README.md` -> setup and submission instructions

## Main Components

### 1. Data Understanding and EDA

The project includes a dedicated EDA script for `home_credit_future_dpd_labels.csv`.

What the EDA produces:

- dataset summary
- numeric summary statistics
- missing value analysis
- correlation heatmap
- target distribution chart
- business insights

EDA outputs are saved in:

- `docs/results/home_credit_eda.md`
- `docs/results/target_distribution.png`
- `docs/results/missingness_top.png`
- `docs/results/corr_heatmap.png`
- `data/processed/home_credit_numeric_stats.csv`

### 2. Talk-to-Data System

The API supports natural language questions that are converted into SQL and returned as readable answers.

This part is used for:

- business queries
- SQL generation
- safe query execution
- readable results for analysts

### 3. Machine Learning Layer

The platform includes model training and inference code for default prediction.

The expected output from the model is:

- default probability
- risk score
- risk band such as Low, Medium, or High

The codebase also keeps model artifacts so the application can reuse saved outputs.

### 4. Explainable AI

The platform includes explainability support so the user can understand why a prediction was made.

This helps show:

- which features affected the result
- how the prediction should be interpreted
- why a customer is assigned a higher or lower risk band

### 5. User Interface

The Streamlit UI is organized into multiple sections so the evaluator can see the full platform end to end.

The UI includes sections for:

- EDA
- Ask Data
- Rule Lab
- Hypothesis Lab
- Explainability
- graph / retrieval workflows
- investigation and copilot flows

### 6. Dockerized Deployment

The repo includes Docker files and a compose file so the application can be launched with a container-based setup.

Files provided:

- `services/api/Dockerfile`
- `services/ui/Dockerfile`
- `docker-compose.yml`
- `.env.example`

## Architecture Overview

```mermaid
flowchart LR
      A[Home Credit Dataset] --> B[EDA and Feature Engineering]
      B --> C[ML Training Pipeline]
      C --> D[Saved Model Artifacts]
      D --> E[Explainable AI]
      B --> F[Talk-to-Data SQL Layer]
      F --> G[FastAPI Backend]
      G --> H[Streamlit UI]
      E --> H
      B --> H
```

## What Is Included In This Repo

- data processing and feature engineering code
- EDA script and saved EDA outputs
- ML and explainability code
- talk-to-data / SQL handling code
- rule derivation and rule registry support
- Streamlit UI
- Dockerfiles and compose file
- environment template
- tests and helper scripts

## Setup Requirements

Before running the project locally, install:

- Python 3.11 or later
- pip
- Docker Desktop if you want to use containers
- a local database if you want to run the backend against a database

## Environment Setup

1. Copy `.env.example` to `.env`.
2. Fill the values you need for local use.
3. Keep `.env` out of git.

Important environment variables:

- `POSTGRES_HOST`
- `POSTGRES_PORT`
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`
- `RAW_DATA_DIR`
- `NEO4J_URI`
- `NEO4J_USER`
- `NEO4J_PASSWORD`
- `NEO4J_DATABASE`

## Local Run Instructions

### 1. Install dependencies

From the project root:

```bash
pip install -r services/api/requirements.txt
```

### 2. Run the API

```bash
cd services/api
uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Run the UI

In a second terminal:

```bash
cd services/ui
streamlit run streamlit_app.py
```

### 4. Run the EDA script

From the project root:

```bash
python -m scripts.run_eda_home_credit
```

This script:

- reads `home_credit_future_dpd_labels.csv`
- writes EDA results to `docs/results/`
- saves numeric summary output to `data/processed/`
- skips database upload if the database is not configured

## Docker Run Instructions

This repo also includes a Docker setup to show a proper deployment attempt.

### Full stack

```bash
docker compose up --build
```

### Database stack only

```bash
docker compose up -d postgres pgvector graphdb
```

### Docker files included

- `services/api/Dockerfile`
- `services/ui/Dockerfile`
- `docker-compose.yml`
- `.dockerignore`

## EDA Findings

The EDA section includes at least five business insights. The main points are:

- the target class is imbalanced
- severe delinquency flags are rare
- income and credit values are skewed
- external score columns have missing values
- delinquency-related features contain outliers

## Model and Evaluation Notes

The project is designed to support:

- class imbalance handling
- default probability scoring
- risk band assignment
- evaluation metrics such as AUC and PR-AUC

If you retrain the model, include the final metrics in your submission notes or presentation slides.

## Prompt Engineering and Safety

The talk-to-data flow is designed to:

- keep queries structured
- reduce hallucinated answers
- return SQL-backed results
- keep responses readable for business users

## Rule Derivation

The platform also includes rule lifecycle support so model insights can be turned into business-readable rules.

This is useful for:

- audit support
- policy review
- analyst review of model signals

## Known Limitations

- Some data and model paths are dataset-specific.
- Docker may still need local environment values filled in before it runs.
- The project is lightweight by design, so it focuses on submission clarity rather than a large production rollout.

## Final Submission Checklist

Before submitting, make sure the following are included:

1. Source code in the GitHub repository.
2. `README.md` with setup and run instructions.
3. `.env.example` with all required environment variables.
4. Dockerfile(s) and `docker-compose.yml` in the repo.
5. EDA outputs in `docs/results/`.
6. Model artifacts and saved outputs in the correct folders.
7. Presentation PDF inside the `documents` or `docs` folder if required by your instructor.
8. Screenshots or sample outputs in the presentation.

## Simple Submission Note

If Docker is not available on the evaluator machine, the repository still shows the full deployment intent through the Docker files, compose file, and setup instructions.

That is enough to show you attempted a containerized deployment in a clean and organized way.
