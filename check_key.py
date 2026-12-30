import os

from dotenv import dotenv_values

import config

saved = dotenv_values(config.BASE_DIR / ".env").get("ANTHROPIC_API_KEY") or ""
used = config.ANTHROPIC_API_KEY

print("Length in .env file:", len(saved))
print("Length used by app:", len(used))
print("Both same:", saved == used)
print("Starts correctly:", used.startswith("sk-ant-api"))
print("Extra token set:", bool(os.getenv("ANTHROPIC_AUTH_TOKEN")))
print("Custom API address set:", bool(os.getenv("ANTHROPIC_BASE_URL")))