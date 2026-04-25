from database.planner_repo import get_plan, save_plan
from modules.agents.trainer_agent import generate_workout_plan


def generate_plan(user_id, goal, days, mood=None, injury=None):
    try:
        ai_plan = generate_workout_plan(user_id, goal, days, mood=mood, injury=injury)

        plan = {
            "goal": goal,
            "days": days,
            "mood": mood,
            "injury": injury,
            "routine": ai_plan
        }

        save_plan(user_id, plan)
        return plan

    except Exception:
        plan = {
            "goal": goal,
            "days": days,
            "mood": mood,
            "injury": injury,
            "routine": [f"Day {i+1}: {goal} workout" for i in range(days)]
        }

        save_plan(user_id, plan)
        return plan


def fetch_plan(user_id):
    return get_plan(user_id)