import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)


def get_path(filename):
    return os.path.join(DATA_DIR, filename)


def load_json(filename):
    path = get_path(filename)

    if not os.path.exists(path):
        return {}

    try:
        with open(path, "r") as f:
            data = json.load(f)

            if isinstance(data, list):
                fixed = {str(i): v for i, v in enumerate(data)}
                save_json(filename, fixed)
                return fixed

            return data

    except Exception:
        return {}


def save_json(filename, data):
    path = get_path(filename)

    with open(path, "w") as f:
        json.dump(data, f, indent=4)