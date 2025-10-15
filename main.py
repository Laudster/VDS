from flask import Flask, render_template, session, redirect, request, jsonify, send_file
from werkzeug.security import check_password_hash
from dotenv import load_dotenv
from os import getenv, path, mkdir
from json import loads, dumps
from words import generateNames
from utils import compressVideo, aiSummary
import threading
from openai import OpenAI
from shutil import rmtree

load_dotenv()

app = Flask(__name__)
app.secret_key = getenv("secret_key")
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

client = OpenAI(api_key=getenv("api_key"))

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
        if v["group"].upper() == code.upper():
            
            if v["firstAnswers"] or v["finalAnswers"] != "":
                return redirect("/?error=Already_submitted_answers", 301)
            
            session["group"] = v["group"]
            return redirect("/task", 302)
        
    return redirect("/?error=Can't_find_group", 301)

@app.route("/task", methods=["GET"])
def taskF():
    if not session["group"]:
        return redirect("/?error=Not_authorized_to_enter_task", 301)
    else:
        found = False
        
        for v in answers:
            if v["group"] == session["group"]: found = True
        
        if found == False:
            return redirect("/?error=Not_authorized_to_enter_task", 301)

    return render_template("task.html", task=task, group=session["group"])

@app.route("/critique", methods=["POST"])
def critique():
    data = request.get_json()  # parses JSON automatically
    summary = data.get("summary")
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Here is the answer of a group of students to a the task: '" + summary + "', now critique that given answer, with a maximum of '" + str(task["words"]) + "', based on this earlier ai summary and answering of the questions:" + task["AISummary"] + " also take in mind this prompt: " + task["prompt"]}]
    )
    
    return jsonify({"critique": response.choices[0].message.content})

@app.route("/submit", methods=["POST"])
def submit():
    if not session["group"]:
        return "sneaky"
    else:
        found = False
        
        for v in answers:
            if v["group"] == session["group"]:
                summary = request.form.get("summary")
                final = request.form.get("finals")
                video = request.files.get("video")
                
                filePath = path.join("videos", session["group"] + ".webm")
                video.save(filePath)
                thread = threading.Thread(target=compressVideo, args=(filePath, filePath.split(".webm")[0] + "Final.webm"))
                thread.start()
                
                found = True
                v["firstAnswers"] = summary
                v["finalAnswers"] = final

                with open("answers.json", "w") as f:
                    f.write(dumps(answers, indent=4))
        
        if found == False:
            return "sneaky"
    
    session["group"] = ""
    return jsonify({"redirect": "/submitted"})
        
@app.route("/submitted", methods=["GET"])
def submitted():
    return render_template("submitted.html")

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

@app.route("/video/<video>")
def video(video):
    if session.get("admin" != "True"):
        return "begone evil doer"
    
    return send_file(path.join("videos", video), mimetype="video/webm", as_attachment=False, conditional=True)

@app.route("/save-lesson", methods=["POST"])
def save():
    if session.get("admin") != "True":
        return redirect("/auth", 302)

    global task, answers

    title = request.form.get("title")
    url = request.form.get("url")

    questions = request.form.get("questions")
    prompt = request.form.get("prompt")

    numWords = int(request.form.get("words"))
    numGroups = int(request.form.get("groups"))
    groupNames = generateNames(numGroups)

    task = {"title": title, "url": url, "questions": questions, "prompt": prompt, "words": numWords, "AISummary": "", "numGroups": numGroups}
    answers = []

    for i in range(numGroups):
        answers.append({"group": groupNames[i], "firstAnswers": "", "finalAnswers": ""})
    
    with open("task.json", "w") as f:
        f.write(dumps(task, indent=4))
    
    with open("answers.json", "w") as f:
        f.write(dumps(answers, indent=4))
        
    thread = threading.Thread(target=aiSummary, args=(client, url, questions, task))
    thread.start()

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
    
    rmtree("videos")
    mkdir("videos")
    
    return redirect("/teacher", 302)

@app.route("/logout", methods=["POST"])
def logout():
    session["admin"] = ""
    return redirect("/", 302)

if __name__ == "__main__":
    app.run(debug=False, port=5000)