<<<<<<< HEAD
# Student Study Planner

A beginner-friendly Streamlit prototype for demonstrating a student decision-support workflow at Colloquium 2 (21 December 2026).

## Run in VS Code

1. Open this folder in VS Code and make sure Python 3.10 or newer is installed.
2. In the VS Code terminal, create and activate an environment:

   ```sh
   python -m venv .venv
   source .venv/bin/activate       # macOS/Linux
   # .venv\Scripts\activate      # Windows PowerShell
   ```

3. Install dependencies and start the app:

   ```sh
   pip install -r requirements.txt
   streamlit run app.py
   ```

The app opens in a browser. Task edits live in the current session and reset when that session ends; persistence is not implemented yet. Use **Reset to sample tasks** to restore the demonstration dataset.

## What to demonstrate

1. Start with the four sample assignments and point out the task inputs.
2. Show the ranked list and explain the five criteria and provisional weights.
3. Add a task, change its progress or deadline, and show how remaining effort and ranking respond.
4. Show the seven-day allocation against the available weekly hours.
5. Explain that these rules form a transparent baseline. No machine-learning model has been trained, and no predictions or outcomes have been validated.

## Method and limitations

Remaining effort = estimated total hours × (1 − progress fraction). Completion risk uses a simple capacity rule: up to two focused hours per task per calendar day are assumed available; risk rises when remaining hours exceed that threshold. The weighted score combines deadline urgency, grade importance, difficulty, remaining effort, and risk with provisional weights of 30%, 25%, 15%, 15%, and 15%. These weights are a starting point for discussion and are not a completed AHP study. The schedule uses a greedy priority-first allocation and evenly distributes the weekly hour budget over seven days. It is not an optimizer and ignores class commitments, weekends, breaks, dependencies, and student-specific capacity.

All scores and risk values are heuristics for a prototype discussion. They are not trained ML, validated predictions, or evidence of improved academic outcomes. The referenced exposé was not present in the workspace, so this implementation follows the scope described in the project conversation and should be checked against the team's actual exposé.
=======
# Student-Study-Planner
>>>>>>> origin/main
