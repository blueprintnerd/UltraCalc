"""Functions for converting files to dictionaries and back.

Paths are relative to the folder you're working in, so json_to_dict("prices.json") just works.
Every function raises ValueError with a readable message when something is wrong.
"""
import csv
import io
import json


def json_to_dict(file):
    try:
        with open(file, encoding="utf-8-sig") as f:
            data = json.load(f)
    except OSError as exc:
        raise ValueError(f"Can't read {file}: {exc.strerror}") from exc
    except ValueError as exc:
        raise ValueError(f"{file} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{file} must hold a JSON object, like {{\"name\": \"value\"}}")
    return data


def dict_to_json(data, file):
    """Save a dictionary as a JSON file, replacing the file if it exists."""
    try:
        # Convert first, so bad data can't leave a half-written file behind
        text = json.dumps(data, indent=2, ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Can't save as JSON: {exc}") from exc
    try:
        with open(file, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError as exc:
        raise ValueError(f"Can't write {file}: {exc.strerror}") from exc


def csv_to_dicts(file):
    """A list with one dictionary per row. The first line holds the keys, all values are text."""
    try:
        with open(file, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except OSError as exc:
        raise ValueError(f"Can't read {file}: {exc.strerror}") from exc
    except (ValueError, csv.Error) as exc:
        raise ValueError(f"{file} is not a valid CSV file: {exc}") from exc


def dicts_to_csv(rows, file):
    """Save a list of dictionaries as a CSV file, replacing the file if it exists."""
    # Every key used in any row, in the order they first appear
    columns = list(dict.fromkeys(key for row in rows for key in row))
    if None in columns:
        # csv_to_dicts puts values that have no column under None
        raise ValueError("Can't save as CSV: a row has more values than there are columns")

    # Convert first, so bad data can't leave a half-written file behind
    text = io.StringIO()
    writer = csv.DictWriter(text, columns)
    writer.writeheader()
    writer.writerows(rows)
    try:
        # utf-8-sig so Excel shows accented letters correctly
        with open(file, "w", encoding="utf-8-sig", newline="") as f:
            f.write(text.getvalue())
    except OSError as exc:
        raise ValueError(f"Can't write {file}: {exc.strerror}") from exc
