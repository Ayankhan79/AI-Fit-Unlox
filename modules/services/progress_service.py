from datetime import datetime, timedelta
from database.progress_repo import get_progress, save_progress


def log_progress(user_id, workout, calories, notes):
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "workout": workout,
        "calories": calories,
        "notes": notes
    }
    save_progress(user_id, entry)


def fetch_progress(user_id):
    return get_progress(user_id)


# ✅ Workout Streak Counter
def get_streak(user_id):
    data = fetch_progress(user_id)

    if not data:
        return 0

    # Get unique workout dates sorted descending
    dates = sorted(
        set(e["date"][:10] for e in data),
        reverse=True
    )

    today = datetime.now().date()
    streak = 0

    for i, d in enumerate(dates):
        day = datetime.strptime(d, "%Y-%m-%d").date()
        expected = today - timedelta(days=i)

        if day == expected:
            streak += 1
        else:
            break

    return streak


# ✅ Rest Day Detector
def needs_rest(user_id):
    data = fetch_progress(user_id)

    if not data:
        return False, "No workout data yet."

    # Get dates of last 3 days
    dates = sorted(
        set(e["date"][:10] for e in data),
        reverse=True
    )

    today = datetime.now().date()
    consecutive = 0

    for d in dates:
        day = datetime.strptime(d, "%Y-%m-%d").date()
        if (today - day).days <= consecutive + 1:
            consecutive += 1
        else:
            break

    if consecutive >= 3:
        return True, f"⚠️ You've worked out {consecutive} days in a row. Consider taking a rest day today!"
    else:
        return False, f"✅ You're good to train today! ({consecutive} consecutive day(s))"


# ✅ Calorie Goal Progress
def get_calorie_progress(user_id, daily_goal=500):
    data = fetch_progress(user_id)

    if not data:
        return 0, daily_goal

    today = datetime.now().strftime("%Y-%m-%d")

    today_calories = sum(
        e.get("calories", 0)
        for e in data
        if e["date"][:10] == today
    )

    return today_calories, daily_goal


# ✅ Weight Progress Log (separate from workouts)
def log_weight(user_id, weight):
    from database.db import load_json, save_json
    data = load_json("weight.json")

    if user_id not in data:
        data[user_id] = []

    data[user_id].append({
        "date": datetime.now().strftime("%Y-%m-%d"),
        "weight": weight
    })

    save_json("weight.json", data)


def fetch_weight(user_id):
    from database.db import load_json
    data = load_json("weight.json")
    return data.get(user_id, [])