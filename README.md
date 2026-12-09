# CMU Agentic AI: Capstone

## Problem
To be written once the capstone topic is chosen.

## Architecture
To be written.

## Setup
Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env   # then add your OpenRouter key
```

## Usage
```bash
python -m pytest tests -q            # run tests
python scripts/check_openrouter.py   # check the model connection
```
