from .db import load_json, save_json

FILE = "planner.json"


def get_plan(user_id):
    return load_json(FILE).get(user_id)


def save_plan(user_id, plan):
    data = load_json(FILE)
    data[user_id] = plan
    save_json(FILE, data)