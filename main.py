from flask import Flask, render_template, session, redirect, request
from flask_socketio import SocketIO
from werkzeug.security import check_password_hash
from dotenv import load_dotenv
from os import getenv
from json import loads, dumps
from words import generateNames

load_dotenv()

app = Flask(__name__)
app.secret_key = getenv("secret-key")

socket = SocketIO(app)

hashPass = getenv("password")

task = {}
answers = []

with open("task.json", "r") as f:
    task = loads(f.read())

with open("answers.json", "r") as f:
    answers = loads(f.read())

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start():
    code = request.form.get("code")

    for v in answers:
        if v["group"] == code:
            session["group"] = code
            return redirect("/task", 302)

@app.route("/task", methods=["GET"])
def taskF():
    if not session["group"]:
        return "sneaky"
    else:
        found = False
        
        for v in answers:
            if v["group"] == session["group"]: found = True
        
        if found == False:
            return "sneaky"

    return render_template("task.html", task=task, group=session["group"])

@app.route("/submit", methods=["POST"])
def submit():
    summary = request.form.get("summary")
    final = request.form.get("finals")

    if not session["group"]:
        return "sneaky"
    else:
        found = False
        
        for v in answers:
            if v["group"] == session["group"]:
                found = True
                v["firstAnswers"] = summary
                v["finalAnswers"] = final

                with open("answers.json", "w") as f:
                    f.write(dumps(answers, indent=4))
        
        if found == False:
            return "sneaky"
    
    return redirect("/submitted")
        
@app.route("/submitted", methods=["GET"])
def submitted():
    return render_template("submitted.html")

@socket.on("critique")
def critique(summary):
    return "bla bla bla"

@app.route("/auth", methods=["GET"])
def auth():
    return render_template("authorize.html")

@app.route("/auth", methods=["POST"])
def authorize():
    password = request.form.get("password")

    if check_password_hash(hashPass, password):
        print("correct")
        session["admin"] = "True"
        return redirect("/teacher", 302)
    else:
        print("wrong")
        return redirect("/auth", 302)

@app.route("/teacher")
def teacher():
    if session.get("admin") != "True":
        return redirect("/auth", 302)
    
    return render_template("teacher.html", task=task, answers=answers)

@app.route("/submission/<group>")
def submission(group):
    if session.get("admin") != "True":
        return redirect("/auth", 302)
    
    for v in answers:
        if v["group"] == group:
            return render_template("submission.html", group=group, answers=v)

@app.route("/save-lesson", methods=["POST"])
def save():
    if session.get("admin") != "True":
        return redirect("/auth", 302)

    global task, answers

    url = request.form.get("url")

    questions = request.form.get("questions")
    prompt = request.form.get("prompt")

    numGroups = int(request.form.get("groups"))
    groupNames = generateNames(numGroups)

    task = {"url": url, "questions": questions, "prompt": prompt, "numGroups": numGroups}
    answers = []

    for i in range(numGroups):
        answers.append({"group": groupNames[i], "firstAnswers": "", "finalAnswers": ""})
    
    with open("task.json", "w") as f:
        f.write(dumps(task, indent=4))
    
    with open("answers.json", "w") as f:
        f.write(dumps(answers, indent=4))

    return redirect("/teacher", 302)

@app.route("/end-lesson", methods=["POST"])
def end():
    if session.get("admin") != "True":
        return redirect("/auth", 302)
    
    global task, answers

    task = {}
    answers = []

    with open("task.json", "w") as f:
        f.write(dumps(task, indent=4))
    
    with open("answers.json", "w") as f:
        f.write(dumps(answers, indent=4))
    
    return redirect("/teacher", 302)

if __name__ == "__main__":
    socket.run(app, debug=True)