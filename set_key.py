import subprocess

import config

key = subprocess.run(
    ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
    capture_output=True,
    text=True,
).stdout.strip()

print("Copied key length:", len(key))

if key.startswith("sk-ant-api") and len(key) > 60 and len(key.split()) == 1:
    (config.BASE_DIR / ".env").write_text(
        f"ANTHROPIC_API_KEY={key}\nCLAUDE_MODEL={config.CLAUDE_MODEL}\n",
        encoding="utf-8",
    )
    print("Saved to .env")
else:
    print("Not saved: the clipboard does not contain a full API key.")