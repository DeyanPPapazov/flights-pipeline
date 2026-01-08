from flask import Flask, request, render_template, jsonify
import pandas as pd
import os 
from datetime import datetime, timedelta

app = Flask(__name__)
UPLOAD_FOLDER = 'data/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

df = None
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    global df

    if 'file' not in request.files:
        return "No file part", 400
    file = request.files['file']
    if file.filename == '':
        return "No selected file", 400

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    with open(filepath, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()

    # 1) find header line
    header_idx = next(i for i, line in enumerate(lines) if line.startswith("ENTRY,STA,ARCID"))

    # 2) parse header columns exactly
    header_cols = lines[header_idx].strip().split(",")

    # 3) parse rows aligned to header length
    parsed_rows = []
    expected = len(header_cols)

    for line in lines[header_idx + 1:]:
        line = line.strip()
        if not line:
            continue

        parts = line.split(",")

        # pad or cut to match header length
        if len(parts) < expected:
            parts = parts + [""] * (expected - len(parts))
        elif len(parts) > expected:
            parts = parts[:expected]

        parsed_rows.append(parts)

    raw_df = pd.DataFrame(parsed_rows, columns=header_cols)

    # 4) select only columns you need (exact names from file)
    needed = ["ENTRY", "STA", "ARCID", "ATYP", "ADEP", "ADES", "MSG", "REGUL+", "E/CTOT", "A/TTOT"]
    df = raw_df[needed].copy()

    # 6) regulated if REGUL+ has something
    df["REGUL+"] = df["REGUL+"].astype(str).str.strip()
    df.loc[df["REGUL+"].isin(["", "nan", "None"]), "REGUL+"] = None

    # 7) compute windows (safe)
    def safe_check(planned, actual):
        try:
            return check_window(planned, actual)
        except:
            return ("Не", None)
    df_filtered = df.copy()[df["ADEP"].str.strip().str.startswith("LB")]
    res = df_filtered.apply(lambda r: safe_check(r["E/CTOT"], r["A/TTOT"]), axis=1, result_type="expand")
    df["Нарушил"] = res[0]
    df["Отклонение_минути"] = res[1]

    # 8) fix JSON (NaN is invalid JSON)
    df = df.astype(object)
    df = df.where(pd.notna(df), None)
    filename = file.filename
    return render_template("results.html", filename=filename)


def parse_planned(planned_str):
    if pd.isna(planned_str):
        return None, None
    time_part = planned_str[:5]        # "09:20"
    kind = planned_str[-1]             # "C" or "E"
    planned_time = datetime.strptime(time_part, "%H:%M")
    return planned_time, kind


def check_window(planned_str, real_str):
    if pd.isna(planned_str) or pd.isna(real_str):
        return "Не", None
    planned_time, kind = parse_planned(planned_str)
    real_time = datetime.strptime(real_str[:5], "%H:%M")

    delta_minutes = int((real_time - planned_time).total_seconds() / 60)


    if delta_minutes < -360:  # more than 6 hours early → next day
        real_time += timedelta(days=1)
        delta_minutes = int((real_time - planned_time).total_seconds() / 60)

    # Define windows
    if kind == "C":
        min_allowed = -5
        max_allowed = 10
    else:  # E
        min_allowed = -15
        max_allowed = 15

    violated = not (min_allowed <= delta_minutes <= max_allowed)

    return ("Да" if violated else "Не"), delta_minutes

@app.route("/api/filter")
def api_filter():
    global df

    if df is None:
        return jsonify({"columns": [], "rows": []})
    origin = request.args.get("origin")
    regulated = request.args.get("regulated")
    destination = request.args.get("destination")
    violated = request.args.get("violated")
    fls = request.args.get("fls")

    filtered = df.copy()

    if origin:
        filtered = filtered[filtered["ADEP"] == origin]

    if destination:
        filtered = filtered[filtered["ADES"] == destination]

    if regulated == "true":
        filtered = filtered[
            filtered["REGUL+"].notna() & (filtered["REGUL+"] != "")
        ]
    filtered = filtered.where(pd.notna(filtered), None)

    if violated == "true":
        filtered = filtered[filtered["Нарушил"] == "Да"]
    
    if fls == "true":
        filtered = filtered[filtered["ADEP"].str.startswith("LB") & (filtered["MSG"] == "FLS")]

    filtered = filtered.where(pd.notna(filtered), None)
    return jsonify({
        "columns": list(filtered.columns),
        "rows": filtered.to_dict(orient="records")
    })


if __name__ == "__main__":
    app.run(debug=True)