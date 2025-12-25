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

# @app.route('/upload', methods=['POST'])
# def upload_file():
#     if 'file' not in request.files:
#         return "No file part", 400
#     file = request.files['file']
#     if file.filename == '':
#         return "No selected file", 400
#     if file:
#         filepath = os.path.join(UPLOAD_FOLDER, file.filename)
#         file.save(filepath)
#         df = pd.read_csv(
#             filepath,
#             sep=";",
#             encoding="utf-8-sig"
#         )
#         result = {
#         "row_count": len(df),
#         "columns": list(df.columns),
#         "preview": df.head(5).to_dict(orient="records")
#         }
#         return render_template("results.html", result=result)
#     return "File upload failed", 500


@app.route("/upload")
def upload_file():
    global df

    filepath = os.path.join(UPLOAD_FOLDER, "sofia 23122025.csv")

    df = pd.read_csv(
        filepath,
        sep=",",
        skiprows=9,
        encoding="utf-8-sig"
    )
    print("Columns loaded:", df.columns.tolist())
    violated_col, delta_col = zip(*df.apply(
    lambda row: check_window(
        row["E/CTOT"],
        row["A/TTOT"]
    ),
    axis=1
    ))

    df["Нарушил"] = violated_col
    df["Отклонение_минути"] = delta_col
    base_columns = [
    "ENTRY",
    "STA",
    "ARCID",
    "ATYP",
    "ADEP",
    "ADES",
    "REGUL+",
    "E/CTOT",
    "A/TTOT"
    ]

    final_columns = base_columns + ["Нарушил", "Отклонение_минути"]

    df = df.reindex(columns=final_columns)
    print(df.columns.tolist())

    return render_template("results.html")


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

    if kind == "C":
        min_time = planned_time - timedelta(minutes=5)
        max_time = planned_time + timedelta(minutes=10)
    else:  # E
        min_time = planned_time - timedelta(minutes=15)
        max_time = planned_time + timedelta(minutes=15)

    delta_minutes = int((real_time - planned_time).total_seconds() / 60)

    violated = real_time < min_time or real_time > max_time

    return ("Да" if violated else "Не"), delta_minutes

@app.route("/api/filter")
def api_filter():
    global df

    if df is None:
        return jsonify({"columns": [], "rows": []})
    origin = request.args.get("origin")
    regulated = request.args.get("regulated")

    filtered = df.copy()

    if origin:
        filtered = filtered[filtered["ADEP"] == origin]

    if regulated == "true":
        filtered = filtered[
            filtered["REGUL+"].notna() & (filtered["REGUL+"] != "")
        ]
    filtered = filtered.where(pd.notna(filtered), None)
    return jsonify({
        "columns": list(filtered.columns),
        "rows": filtered.to_dict(orient="records")
    })


if __name__ == "__main__":
    app.run(debug=True)