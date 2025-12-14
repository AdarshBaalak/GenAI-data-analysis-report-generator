from flask import Flask, render_template, request
import os
import pandas as pd
from dotenv import load_dotenv
from report_generator import generate_report

load_dotenv()

app = Flask(__name__)
app.secret_key = "your_secret_key"


@app.route("/", methods=["GET", "POST"])
def index():
    report = None
    error = None

    if request.method == "POST":
        try:
            if "file" not in request.files:
                return render_template("index.html", error="No file uploaded")

            file = request.files["file"]

            if file.filename == "":
                return render_template("index.html", error="No file selected")

            if not file.filename.endswith(".csv"):
                return render_template("index.html", error="Only CSV files allowed")

            # ✅ SAFE CSV READ (NO errors=)
            try:
                df = pd.read_csv(file, encoding="utf-8")
            except UnicodeDecodeError:
                df = pd.read_csv(file, encoding="latin1")

            df = df.head(50)

            groq_api_key = os.getenv("GROQ_API_KEY")
            if not groq_api_key:
                return render_template("index.html", error="Groq API key missing")

            report = generate_report(df, groq_api_key)

        except Exception as e:
            error = str(e)

    return render_template("index.html", report=report, error=error)


if __name__ == "__main__":
    app.run(debug=True)
