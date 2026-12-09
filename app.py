
from flask import Flask, render_template, request, redirect
import pandas as pd

app = Flask(__name__)

DATA_FILE = "data/focusflow_study_sessions.csv"

df = pd.read_csv(DATA_FILE)


@app.route("/")
def dashboard():

    total_sessions = len(df)

    total_hours = round(
        df["actual_minutes"].sum() / 60, 2
    )

    average_productivity = round(
        df["productivity_rating"].mean(), 2
    )

    subject_data = (
        df.groupby("subject")["actual_minutes"]
        .sum()
        .div(60)
        .round(2)
        .to_dict()
    )

    return render_template(
        "index.html",
        total_sessions=total_sessions,
        total_hours=total_hours,
        average_productivity=average_productivity,
        subject_data=subject_data
    )


@app.route("/sessions")
def sessions():

    sessions_data = df.to_dict(orient="records")

    return render_template(
        "sessions.html",
        sessions=sessions_data
    )

@app.route("/analytics")
def analytics():

    subject_hours = (
        df.groupby("subject")["actual_minutes"]
        .sum()
        .div(60)
        .round(2)
        .to_dict()
    )

    daily_hours = (
        df.groupby("session_date")["actual_minutes"]
        .sum()
        .div(60)
        .round(2)
        .to_dict()
    )

    return render_template(
        "analytics.html",
        subject_hours=subject_hours,
        daily_hours=daily_hours,
        total_sessions=len(df),
        total_hours=round(df["actual_minutes"].sum() / 60, 2),
        average_productivity=round(df["productivity_rating"].mean(), 2)
    )



@app.route("/add-session", methods=["POST"])
def add_session():

    global df

    new_session = {
        "student_name": request.form["student_name"],
        "subject": request.form["subject"],
        "session_date": request.form["session_date"],
        "planned_minutes": int(request.form["planned_minutes"]),
        "actual_minutes": int(request.form["actual_minutes"]),
        "tasks_completed": int(request.form["tasks_completed"]),
        "productivity_rating": int(request.form["productivity_rating"])
    }

    df = pd.concat(
        [df, pd.DataFrame([new_session])],
        ignore_index=True
    )

    df.to_csv(DATA_FILE, index=False)

    return redirect("/sessions")


@app.route("/delete-session/<int:session_id>", methods=["POST"])
def delete_session(session_id):

    global df

    if 0 <= session_id < len(df):
        df = df.drop(index=session_id).reset_index(drop=True)
        df.to_csv(DATA_FILE, index=False)

    return redirect("/sessions")

@app.route("/edit-session/<int:session_id>", methods=["GET", "POST"])
def edit_session(session_id):

    global df

    if session_id < 0 or session_id >= len(df):
        return redirect("/sessions")

    if request.method == "POST":

        df.loc[session_id, "student_name"] = request.form["student_name"]
        df.loc[session_id, "subject"] = request.form["subject"]
        df.loc[session_id, "session_date"] = request.form["session_date"]
        df.loc[session_id, "planned_minutes"] = int(request.form["planned_minutes"])
        df.loc[session_id, "actual_minutes"] = int(request.form["actual_minutes"])
        df.loc[session_id, "tasks_completed"] = int(request.form["tasks_completed"])
        df.loc[session_id, "productivity_rating"] = int(request.form["productivity_rating"])

        df.to_csv(DATA_FILE, index=False)

        return redirect("/sessions")

    session = df.iloc[session_id].to_dict()

    return render_template(
        "edit_session.html",
        session=session,
        session_id=session_id
    )

@app.route("/settings")
def settings():

    return render_template("settings.html")



if __name__ == "__main__":
    app.run(debug=True)
