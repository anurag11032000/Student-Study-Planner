from datetime import date, timedelta

import pandas as pd
import streamlit as st

from planner import DEFAULT_WEIGHTS, add_task, analyse_tasks, build_schedule, load_sample_tasks


st.set_page_config(page_title="Student Study Planner", page_icon="📚", layout="wide")
st.title("📚 Student Study Planner")
st.caption("A transparent decision-support prototype for planning study tasks.")

if "tasks" not in st.session_state:
    st.session_state.tasks = load_sample_tasks()

with st.sidebar:
    st.header("Planning settings")
    today = st.date_input("Plan from", value=date.today())
    weekly_hours = st.number_input("Available study hours this week", min_value=1.0, max_value=100.0, value=15.0, step=1.0)
    st.caption("The weekly budget is spread evenly over the next 7 days for this prototype.")

tabs = st.tabs(["Dashboard", "Add a task", "How it works"])
with tabs[1]:
    st.subheader("Add a study task")
    with st.form("new_task", clear_on_submit=True):
        title = st.text_input("Task title")
        deadline = st.date_input("Deadline", value=today + timedelta(days=7), min_value=today)
        a, b, c = st.columns(3)
        weight = a.slider("Grade weight (%)", 0, 100, 20)
        difficulty = b.select_slider("Difficulty", options=[1, 2, 3, 4, 5], value=3, format_func=lambda n: f"{n} — {['Very easy','Easy','Medium','Hard','Very hard'][n-1]}")
        hours = c.number_input("Estimated total study hours", min_value=0.5, max_value=200.0, value=6.0, step=0.5)
        progress = st.slider("Progress (%)", 0, 100, 0)
        submitted = st.form_submit_button("Add task")
        if submitted:
            if not title.strip():
                st.error("Please enter a task title.")
            else:
                st.session_state.tasks = add_task(st.session_state.tasks, {
                    "title": title.strip(), "deadline": deadline.isoformat(), "grade_weight": weight,
                    "difficulty": difficulty, "estimated_hours": hours, "progress": progress,
                })
                st.success(f"Added ‘{title.strip()}’.")

with tabs[0]:
    st.subheader("Your plan")
    data = analyse_tasks(st.session_state.tasks, today)
    if data.empty:
        st.info("Add a task to get started.")
    else:
        urgent = int((data["risk"] >= 0.6).sum())
        m1, m2, m3 = st.columns(3)
        m1.metric("Open tasks", int((data.progress < 100).sum()))
        m2.metric("Remaining effort", f"{data.remaining_hours.sum():.1f} h")
        m3.metric("High-risk tasks", urgent, help="Heuristic risk ≥ 60%; not a validated prediction.")
        st.markdown("#### Priority ranking")
        view = data[["title", "deadline", "days_left", "grade_weight", "difficulty", "remaining_hours", "risk", "priority", "reason"]].copy()
        view.columns = ["Task", "Deadline", "Days left", "Grade weight %", "Difficulty", "Hours left", "Risk (heuristic)", "Priority / 100", "Why this rank"]
        view["Risk (heuristic)"] = view["Risk (heuristic)"].map(lambda x: f"{x:.0%}")
        view["Priority / 100"] = view["Priority / 100"].map(lambda x: f"{x:.1f}")
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.markdown("#### Suggested 7-day schedule")
        schedule = build_schedule(data, weekly_hours, today)
        st.dataframe(schedule, use_container_width=True, hide_index=True)
        if data.remaining_hours.sum() > weekly_hours:
            st.warning(f"Workload exceeds this week's budget by {(data.remaining_hours.sum()-weekly_hours):.1f} hours. The schedule allocates the available hours to the highest-ranked tasks.")
        st.caption("Schedule hours are recommendations, not bookings. Revisit priorities when deadlines or progress change.")
        if st.button("Reset to sample tasks"):
            st.session_state.tasks = load_sample_tasks()
            st.rerun()

with tabs[2]:
    st.subheader("How the prototype makes recommendations")
    st.markdown("""
**Remaining effort:** estimated total hours × (1 − progress). This assumes progress is proportional to effort.

**Completion risk:** a transparent rule based on whether remaining hours exceed an assumed daily capacity of 2 hours multiplied by days left. Risk rises as the task becomes less feasible; it is a heuristic, not trained machine learning and not validated against student outcomes.

**Priority score:** five normalized criteria are combined with provisional weights: deadline urgency 30%, grade importance 25%, difficulty 15%, remaining effort 15%, completion risk 15%. These are discussion weights, not a completed AHP elicitation. Deadline urgency rises as the deadline approaches; other criteria are scaled relative to this task list. Scores are for ranking within the current list.

**Schedule:** the weekly budget is spread evenly across seven days, then assigned to tasks in priority order up to each task's remaining hours. This is a simple greedy baseline, not an optimization solver.

**Limitations:** effort estimates and progress are self-reported; difficulty, risk, weights, and capacity assumptions are subjective; no model has been trained; no results have been validated; the schedule does not account for class times, weekends, breaks, or task dependencies. Use this as a prototype to discuss and improve.
""")
    st.write("Current provisional weights", {k: f"{v:.0%}" for k, v in DEFAULT_WEIGHTS.items()})
