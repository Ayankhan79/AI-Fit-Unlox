from .db import load_json, save_json

FILE = "progress.json"


def get_progress(user_id):
    data = load_json(FILE)
    return data.get(user_id, [])


def save_progress(user_id, entry):
    data = load_json(FILE)

    if user_id not in data:
        data[user_id] = []

    data[user_id].append(entry)

    save_json(FILE, data)