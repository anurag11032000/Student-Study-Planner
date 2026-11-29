"""Transparent rule-based planning calculations for the Student Study Planner."""
from datetime import date, timedelta
import math
from pathlib import Path

import pandas as pd

DEFAULT_WEIGHTS = {
    "urgency": 0.30,
    "grade_importance": 0.25,
    "difficulty": 0.15,
    "remaining_effort": 0.15,
    "completion_risk": 0.15,
}


def load_sample_tasks() -> pd.DataFrame:
    path = Path(__file__).parent / "data" / "sample_tasks.csv"
    frame = pd.read_csv(path)
    frame["deadline"] = pd.to_datetime(frame["deadline"]).dt.date.astype(str)
    return frame


def add_task(tasks: pd.DataFrame, task: dict) -> pd.DataFrame:
    return pd.concat([tasks, pd.DataFrame([task])], ignore_index=True)


def analyse_tasks(tasks: pd.DataFrame, today: date) -> pd.DataFrame:
    result = tasks.copy()
    result["days_left"] = result.deadline.map(lambda d: max((date.fromisoformat(str(d)) - today).days, 0))
    result["remaining_hours"] = (result.estimated_hours * (1 - result.progress / 100)).round(2)
    # Capacity assumption: a task can receive up to 2 focused hours per calendar day.
    feasible_hours = (result.days_left + 1) * 2
    result["risk"] = (1 - feasible_hours / result.remaining_hours.clip(lower=0.01)).clip(0, 1)
    result.loc[result.progress >= 100, "risk"] = 0
    result["urgency"] = (1 / (result.days_left + 1)).clip(0, 1)
    result["grade_importance"] = (result.grade_weight / 100).clip(0, 1)
    result["difficulty_score"] = ((result.difficulty - 1) / 4).clip(0, 1)
    result["effort_score"] = (result.remaining_hours / result.remaining_hours.max()).fillna(0).clip(0, 1)
    result["priority"] = 100 * (
        DEFAULT_WEIGHTS["urgency"] * result.urgency
        + DEFAULT_WEIGHTS["grade_importance"] * result.grade_importance
        + DEFAULT_WEIGHTS["difficulty"] * result.difficulty_score
        + DEFAULT_WEIGHTS["remaining_effort"] * result.effort_score
        + DEFAULT_WEIGHTS["completion_risk"] * result.risk
    )
    result.loc[result.progress >= 100, "priority"] = 0
    result["reason"] = result.apply(_reason, axis=1)
    return result.sort_values(["priority", "deadline"], ascending=[False, True]).reset_index(drop=True)


def _reason(row: pd.Series) -> str:
    labels = {
        "urgency": "deadline is near", "grade_importance": "high grade weight",
        "difficulty_score": "difficult", "effort_score": "substantial work remains",
        "risk": "high completion risk",
    }
    values = {key: row[key] * DEFAULT_WEIGHTS[weight_key] for key, weight_key in [
        ("urgency", "urgency"), ("grade_importance", "grade_importance"),
        ("difficulty_score", "difficulty"), ("effort_score", "remaining_effort"),
        ("risk", "completion_risk"),
    ]}
    top = sorted(values, key=values.get, reverse=True)[:2]
    return "; ".join(labels[k] for k in top if values[k] > 0) or "already complete"


def build_schedule(analysis: pd.DataFrame, weekly_hours: float, today: date) -> pd.DataFrame:
    # Round the daily cap down so seven displayed allocations cannot exceed
    # the user's weekly budget due to rounding.
    daily_budget = math.floor((weekly_hours / 7) * 100) / 100
    remaining = dict(zip(analysis.title, analysis.remaining_hours))
    rows = []
    for offset in range(7):
        day = today + timedelta(days=offset)
        budget = daily_budget
        for _, task in analysis.iterrows():
            if budget <= 0.001:
                break
            title = task.title
            amount = min(float(remaining[title]), budget)
            if amount > 0.001:
                rows.append({"Day": day.strftime("%a %d %b"), "Task": title, "Suggested hours": round(amount, 2)})
                remaining[title] -= amount
                budget -= amount
    return pd.DataFrame(rows, columns=["Day", "Task", "Suggested hours"])
