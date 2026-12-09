"""Send one short request to confirm the settings in .env work."""
from pathlib import Path

from openai import OpenAI

env_file = Path(__file__).resolve().parents[1] / ".env"
if not env_file.exists():
    raise SystemExit("No .env file. Run: cp .env.example .env")

env = dict(
    line.split("=", 1)
    for line in env_file.read_text().splitlines()
    if "=" in line and not line.startswith("#")
)
env = {k.strip(): v.strip().strip("\"'") for k, v in env.items()}
if not env.get("OPENAI_API_KEY"):
    raise SystemExit("OPENAI_API_KEY is empty in .env")

client = OpenAI(api_key=env["OPENAI_API_KEY"], base_url=env["OPENAI_BASE_URL"])
reply = client.chat.completions.create(
    model=env["OPENAI_MODEL"],
    messages=[{"role": "user", "content": "Reply with the single word: ready"}],
)
print(f"{env['OPENAI_MODEL']}: {reply.choices[0].message.content}")
