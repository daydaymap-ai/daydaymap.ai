"""Create a local environment and generate agent config with no real secrets."""

import json
from pathlib import Path
import subprocess
import sys
import venv


def main():
    if sys.version_info < (3, 11):
        raise SystemExit("Python 3.11 or newer is required.")
    root = Path(__file__).resolve().parent
    executable = root / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    if not executable.is_file():
        venv.EnvBuilder(with_pip=True).create(root / ".venv")
    subprocess.run([str(executable), "-m", "pip", "install", "-r", str(root / "requirements.txt")], check=True)
    destination = root / "mcp-config.json"
    if destination.exists():
        print("Existing mcp-config.json was preserved.")
    else:
        config = {"mcpServers": {"daydaymap": {
            "command": str(executable),
            "args": [str(root / "launch_stdio.py")],
            "env": {"DAYDAYMAP_API_KEY": "YOUR_DAYDAYMAP_API_KEY", "PYTHONIOENCODING": "utf-8"},
        }}}
        destination.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Generated: {destination}")
    print("Import the config into your MCP client and replace YOUR_DAYDAYMAP_API_KEY with your own key.")


if __name__ == "__main__":
    main()
