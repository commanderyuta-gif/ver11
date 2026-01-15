from flask import Flask, render_template, request, redirect, url_for
from collections import defaultdict
import os

app = Flask(__name__)

AUTO_REFRESH = 4  # 秒
DISPLAY_MODE = "A"  # A: 被っている数字 / B: 被っているIDペア

participants = {i: None for i in range(1, 6)}
submitted = {i: False for i in range(1, 6)}
history = {i: [] for i in range(1, 6)}

trial_count = 1
experiment_started = False
result_text = ""
info_text = ""

# ---------- 共通処理 ----------
def reset_inputs():
    for i in range(1, 6):
        participants[i] = None
        submitted[i] = False

def reset_experiment():
    global trial_count, result_text, info_text
    trial_count = 1
    result_text = ""
    info_text = ""
    reset_inputs()
    for i in range(1, 6):
        history[i] = []

# ---------- ルート ----------
@app.route("/")
def join():
    return render_template("join.html")

@app.route("/select/<int:pid>")
def select(pid):
    if pid == 6:
        return redirect(url_for("admin"))
    return redirect(url_for("participant", pid=pid))

# ---------- 参加者 ----------
@app.route("/participant/<int:pid>")
def participant(pid):
    return render_template(
        "participants.html",
        pid=pid,
        chosen=participants[pid],
        history=history[pid],
        result=result_text,
        info=info_text,
        trial=trial_count,
        started=experiment_started,
        refresh=AUTO_REFRESH
    )

@app.route("/submit/<int:pid>", methods=["POST"])
def submit(pid):
    if not experiment_started or submitted[pid]:
        return redirect(url_for("participant", pid=pid))

    num = int(request.form["number"])
    participants[pid] = num
    submitted[pid] = True
    history[pid].append(num)

    return redirect(url_for("participant", pid=pid))

# ---------- 管理者 ----------
@app.route("/admin")
def admin():
    return render_template(
        "admin.html",
        submitted=submitted,
        trial=trial_count,
        result=result_text,
        info=info_text,
        mode=DISPLAY_MODE,
        refresh=AUTO_REFRESH
    )

@app.route("/start", methods=["POST"])
def start():
    global experiment_started, trial_count
    experiment_started = True
    trial_count = 1
    reset_inputs()
    return redirect(url_for("admin"))

@app.route("/toggle_mode", methods=["POST"])
def toggle_mode():
    global DISPLAY_MODE
    DISPLAY_MODE = "B" if DISPLAY_MODE == "A" else "A"
    return redirect(url_for("admin"))

@app.route("/compare", methods=["POST"])
def compare():
    global result_text, info_text, trial_count

    if not all(submitted.values()):
        result_text = "未入力の参加者がいます"
        info_text = ""
        return redirect(url_for("admin"))

    num_map = defaultdict(list)
    for pid, num in participants.items():
        num_map[num].append(pid)

    duplicates = {n: ids for n, ids in num_map.items() if len(ids) > 1}

    if not duplicates:
        result_text = "成功（被りなし）"
        info_text = ""
    else:
        result_text = "失敗（被りあり）"
        trial_count += 1

        if DISPLAY_MODE == "A":
            info_text = f"被っている数字: {list(duplicates.keys())}"
        else:
            groups = []
            for ids in duplicates.values():
                groups.append("・".join([f"ID{i}" for i in ids]))
            info_text = " / ".join(groups)

    reset_inputs()
    return redirect(url_for("admin"))

@app.route("/next_experiment", methods=["POST"])
def next_experiment():
    global experiment_started
    experiment_started = False
    reset_experiment()
    return redirect(url_for("admin"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
