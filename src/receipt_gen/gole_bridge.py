import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRIDGE = ROOT / "scripts" / "gole_bridge.mjs"


class GoleBridgeError(RuntimeError):
    pass


def to_gole(value):
    request = {
        "op": "convert",
        "value": str(value)
    }

    try:
        p = subprocess.run(
            ["node", str(BRIDGE)],
            input=json.dumps(request) + "\n",
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            check=True,
            cwd=ROOT
        )

    except FileNotFoundError as e:
        raise GoleBridgeError(
            "Node.js was not found. Check Node.js PATH."
        ) from e

    except subprocess.CalledProcessError as e:
        raise GoleBridgeError(
            e.stderr or "Node bridge failed"
        ) from e

    rows = [
        line for line in p.stdout.splitlines()
        if line.strip()
    ]

    if not rows:
        raise GoleBridgeError("No response from Gole bridge")

    try:
        result = json.loads(rows[-1])
    except json.JSONDecodeError as e:
        raise GoleBridgeError(
            "Invalid JSON response from Gole bridge"
        ) from e

    if not result.get("ok"):
        raise GoleBridgeError(
            result.get("error", "Gole conversion failed")
        )

    return result["result"]