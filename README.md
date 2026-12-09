# CMU Agentic AI Capstone: Research Agent

## Problem
Banks must track a constant stream of regulatory changes (new rules, amendments, guidance, enforcement actions), work out which internal policies and procedures each change affects, and make sure the required updates actually get done. Today this is manual: compliance staff read notices, search policy libraries, and chase owners by email. Changes are missed or late, and there is no clear audit trail.

**RegChange Co-Pilot** is a multi-agent system that (1) monitors regulatory sources for changes, (2) assesses which bank policies each change impacts and how, and (3) follows through on the required updates until they are closed. A human reviews at defined gates; the system never changes a policy on its own.

## Architecture (draft)
```text
Regulatory sources --> Monitor --> Triage --> Impact Analyst --> Action Planner --> Tracker
 (public APIs/RSS)    (new/changed) (relevant?) (policy mapping)  (tasks, owners)   (follow-up, escalate)
                                                      ^                                   |
                                      Policy library (RAG)                  Human review gates
```
| Agent | Role | Model role |
|---|---|---|
| Monitor | Poll sources, detect new or amended regulations, store a change record | worker |
| Triage | Decide whether a change is relevant to the bank, and its urgency | worker |
| Impact Analyst | Retrieve affected policies and cite the clauses; explain the gap | planner |
| Action Planner | Draft update tasks with suggested owner, deadline, and redline text | planner / writer |
| Tracker | Track status, send reminders, escalate overdue items, keep the audit log | worker |
| Orchestrator | Route work between agents, enforce human approval gates | planner |

Data: public regulatory feeds (e.g. Federal Register API) and a **synthetic** policy library. No real bank policies or confidential data are used in this public repo.

## Layout
```text
research_agent/   # starter code (to be reshaped into the agents above)
  llm_client.py   # per-role model routing with retry/fallback
tests/
scripts/check_openrouter.py
```
Started from the course's `research-agent-starter` template.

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
