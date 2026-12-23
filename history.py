import os

import functions

HISTORY_FILE = "history.json"


def save_to_history(equation, result):
    if os.path.exists(HISTORY_FILE):
        data = functions.json_to_dict(HISTORY_FILE)
    else:
        data = {}
        data.setdefault("history", []).append({"equation": equation, "result": result})
        functions.dict_to_json(data, HISTORY_FILE)


def main():
    mockquation = "mul 1, 2"
    mockult = 2
    save_to_history(mockquation, mockult)


if __name__ == "__main__":
    main()
