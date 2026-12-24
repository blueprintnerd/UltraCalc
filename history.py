import json
import os
from pathlib import Path

import functions

# In the home folder, so it's the same file wherever UltraCalc is started from
HISTORY_FILE = Path.home() / "UltraCalc" / "history.json"
MAX_ENTRIES = 1000


def read_off_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    entries = functions.json_to_dict(HISTORY_FILE).get("history", [])
    if not isinstance(entries, list):
        raise ValueError(f"{HISTORY_FILE} is damaged: 'history' must be a list")
    return entries


def save_to_history(result):
    entries = read_off_history()
    entries.append({"result": result})
    try:
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    except OSError as exc:
        raise ValueError(f"Can't create the history folder: {exc.strerror}") from exc
    functions.dict_to_json({"history": entries[-MAX_ENTRIES:]}, HISTORY_FILE)


if __name__ == "__main__":
    print(json.dumps(read_off_history(), indent=2))
