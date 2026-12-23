import os

import functions

HISTORY_FILE = "history.json"

def read_off_history

def save_to_history(result):
    if os.path.exists(HISTORY_FILE):
        data = functions.json_to_dict(HISTORY_FILE)
    else:
        data = {}
        data.setdefault("history", []).append({"result": result})
        functions.dict_to_json(data, HISTORY_FILE)


def main():
    save_to_history(mockult)
    mockult = 1


if __name__ == "__main__":
    main()
