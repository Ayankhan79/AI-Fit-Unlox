from .db import load_json, save_json

FILE = "users.json"


def get_all_users():
    return load_json(FILE)


def create_user(user_id, user_data):
    users = get_all_users()
    users[user_id] = user_data
    save_json(FILE, users)


def get_user(user_id):
    return get_all_users().get(user_id)


def authenticate_user(username, password):
    users = get_all_users()

    for uid, user in users.items():
        if user.get("username") == username and user.get("password") == password:
            return uid

    return None