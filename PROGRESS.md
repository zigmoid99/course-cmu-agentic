# Progress log

Course: CMU Agentic AI Program (Building Autonomous Systems for Real-World Applications).
Repo: https://github.com/zigmoid99/course-cmu-agentic (public). Capstone: **RegChange Co-Pilot** (see README), built on the `research-agent-starter` code. TO CONFIRM: the course allows a custom capstone topic.
Course materials folder (not in repo): `~/Documents/Course - CMU - Agentic AI Program- .../`

## Status
Phase 1 (setup): done, except Colab sign-in (Amol to confirm; needed only if labs must be done in Colab).
Phase 2 (capstone build): topic chosen; README problem and draft architecture written; open scoping questions below. No agent code yet.

## Environment
- Python 3.13.5 (Anaconda base), uv 0.13.13, VS Code (`code` CLI linked), gh logged in as zigmoid99.
- `.venv` made with `uv venv`; activate with `source .venv/bin/activate`; install with `uv pip install -r requirements.txt`.
- OpenRouter key in `.env` (gitignored). `python scripts/check_openrouter.py` tests every role.
- Note: the openai SDK here uses `httpx2`, not `httpx`.

## Model roles (all free, OpenRouter)
| Role | Model |
|---|---|
| planner | nvidia/nemotron-3-ultra-550b-a55b:free |
| writer | nvidia/nemotron-3.5-super-vl:free |
| worker | nvidia/nemotron-3.5-lightning:free |
| fallbacks | google/gemma-4-31b-it:free, nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free |

Free models get rate-limited at times (Gemma 429'd once). The router retries, then falls back. Free-tier request caps are from memory; verify on openrouter.ai. Models were tested for tool calling only, not output quality.

## Code map
- `research_agent/agent.py` orchestration; `web_research.py` Bing search + fetch; `summarizer.py` extractive; `llm_writer.py` report writing; `llm_client.py` per-role routing with retry/fallback; `cli.py` entry point.
- Changes vs. the starter: chat completions instead of Responses API; `.env` loader; Bing redirect URLs unwrapped (`resolve_bing_url`); role router.

## Known issues / starter TODOs
- Some sites 403; error text leaks into summaries. Skip failed fetches.
- Results include shopping/store pages; needs ranking and domain filtering.
- Wikipedia citation markers like `[ 4 ]` pollute sentences.
- Planner and worker roles are wired but no agent uses them yet.
- README Problem and Architecture sections are placeholders.

## Decisions
- Topic: RegChange Co-Pilot (monitor regulatory changes -> assess policy impact -> drive updates to closure).
- Policy library must be SYNTHETIC. No real bank/employer policies in this public repo.
- Human approval gates; the system never edits policies itself.

## Open questions
- Does the course accept a custom topic, and what are the grading rubric and required deliverables?
- Regulatory scope for the MVP (which regulator, which domain)?
- Interface: CLI, simple web UI, or notebook?

## Next steps
1. Confirm topic fits the capstone rubric; settle MVP scope.
2. Design the multi-agent structure (planner -> workers -> writer) and implement it.
3. Fix the known issues above.

## Session log
- 2026-12-09: Chose RegChange Co-Pilot; drafted problem statement and architecture.
- 2026-12-08/09: Setup. Installed uv, created repo and venv, merged starter, fixed search, added per-agent model routing. 6 tests passing.
