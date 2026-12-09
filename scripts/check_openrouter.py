"""Send one short request per agent role to confirm the settings in .env work."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from research_agent.llm_client import ROLES, LLMClient, load_env

load_env()
llm = LLMClient()
if not llm.enabled:
    raise SystemExit("No API key. Run: cp .env.example .env, then set OPENAI_API_KEY")
print("fallbacks:", llm.fallbacks or "none")
for role in ROLES:
    reply = llm.chat(role, [{"role": "user", "content": "Reply with the single word: ready"}], max_tokens=300)
    print(f"{role:8} {llm.models[role]}: {reply!r}")
