import uuid
import bcrypt  # ✅ pip install bcrypt
from database.user_repo import create_user, authenticate_user, get_all_users


def register_user(username, password):
    users = get_all_users()

    for user in users.values():
        if user.get("username") == username:
            return None

    user_id = str(uuid.uuid4())

    # ✅ Hash password before storing
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    create_user(user_id, {
        "username": username,
        "password": hashed
    })

    return user_id


def login_user(username, password):
    users = get_all_users()

    for uid, user in users.items():
        if user.get("username") == username:
            stored = user.get("password", "")

            # ✅ Handle both bcrypt hashed and old plain-text passwords
            try:
                if bcrypt.checkpw(password.encode("utf-8"), stored.encode("utf-8")):
                    return uid
            except Exception:
                # Fallback for old plain-text passwords
                if stored == password:
                    return uid

    return None
