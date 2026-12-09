# CMU Agentic AI Capstone: Research Agent

## Problem
To be written: the problem this agent solves and who it is for.

## Architecture
An autonomous research agent: topic -> generated queries -> web search -> source retrieval -> summarization -> structured markdown report (optionally written by an LLM).

```text
research_agent/
  agent.py        # workflow orchestration
  cli.py          # command-line interface (loads .env)
  llm_writer.py   # optional LLM report generation (chat completions)
  models.py       # data models
  summarizer.py   # extractive summarization
  web_research.py # web search and retrieval
tests/
scripts/check_openrouter.py   # one-call check that your .env works
```
Started from the course's `research-agent-starter` template; TODOs remain in agent.py, web_research.py, summarizer.py, llm_writer.py.

## Setup
Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```
Works with no API key (extractive summaries). For LLM reports:
```bash
cp .env.example .env    # add your OpenRouter key; never commit .env
python scripts/check_openrouter.py
```
`OPENAI_BASE_URL` points at OpenRouter and `OPENAI_MODEL` should be a free model (names ending in `:free`).

## Usage
```bash
python -m research_agent.cli "Impact of AI on healthcare" --max-sources 8 --output report.md
python -m pytest tests -q
```
