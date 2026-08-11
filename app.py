# app.py
# AI CareerFit -- Flask backend
# Run with: python app.py

import os
import sqlite3
import json
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

from resume_parser import parse_resume
from analyzer import analyze as rule_based_analyze, improve_bullet as rule_based_improve_bullet
from ai_engine import ai_analyze, ai_improve_bullet, ai_ats_score
from ats_checker import check_ats as rule_based_ats_score
from skill_data import extract_skills

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
FRONTEND_DIR = BASE_DIR
DB_PATH = os.path.join(BASE_DIR, "careerfit.db")
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            resume_filename TEXT,
            match_score INTEGER,
            matched_skills TEXT,
            missing_required TEXT,
            missing_preferred TEXT,
            result_json TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_history(filename, result):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """INSERT INTO analysis_history
           (created_at, resume_filename, match_score, matched_skills, missing_required, missing_preferred, result_json)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            datetime.utcnow().isoformat(),
            filename,
            result["match_score"],
            json.dumps(result["matched_skills"]),
            json.dumps(result["missing_required"]),
            json.dumps(result["missing_preferred"]),
            json.dumps(result),
        ),
    )
    conn.commit()
    conn.close()


@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(FRONTEND_DIR, path)


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    file = request.files["resume"]
    job_description = request.form.get("job_description", "").strip()

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "Unsupported file type. Use PDF, DOCX, or TXT."}), 400
    if not job_description:
        return jsonify({"error": "Job description text is required"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_DIR, filename)
    file.save(filepath)

    try:
        resume_text = parse_resume(filepath)
        if not resume_text.strip():
            return jsonify({"error": "Could not extract text from the resume file"}), 422

        try:
            result = ai_analyze(resume_text, job_description)
            result["engine"] = "ai"
        except Exception as ai_error:
            print("AI ERROR (analyze):", ai_error)
            result = rule_based_analyze(resume_text, job_description)
            result["engine"] = "rule_based"
            result["engine_note"] = f"AI analysis unavailable ({ai_error}); used rule-based fallback."

        save_history(filename, result)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route("/api/ats-score", methods=["POST"])
def api_ats_score():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "Unsupported file type. Use PDF, DOCX, or TXT."}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_DIR, filename)
    file.save(filepath)

    try:
        resume_text = parse_resume(filepath)
        if not resume_text.strip():
            return jsonify({"error": "Could not extract text from the resume file"}), 422

        try:
            result = ai_ats_score(resume_text)
            result["engine"] = "ai"
        except Exception as ai_error:
            print("AI ERROR (ats-score):", ai_error)
            result = rule_based_ats_score(resume_text)
            result["engine"] = "rule_based"
            result["engine_note"] = f"AI ATS scoring unavailable ({ai_error}); used rule-based fallback."

        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"ATS scoring failed: {str(e)}"}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route("/api/improve-bullet", methods=["POST"])
def api_improve_bullet():
    data = request.get_json(silent=True) or {}
    bullet = data.get("bullet", "").strip()
    if not bullet:
        return jsonify({"error": "bullet text is required"}), 400

    detected = extract_skills(bullet)
    try:
        improved = ai_improve_bullet(bullet)
        engine = "ai"
    except Exception:
        improved = rule_based_improve_bullet(bullet, detected)
        engine = "rule_based"

    return jsonify({
        "original": bullet,
        "improved": improved,
        "detected_skills": sorted(detected),
        "engine": engine,
    }), 200


@app.route("/api/history", methods=["GET"])
def api_history():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, created_at, resume_filename, match_score, matched_skills, missing_required, missing_preferred "
        "FROM analysis_history ORDER BY id DESC LIMIT 20"
    ).fetchall()
    conn.close()

    history = []
    for r in rows:
        history.append({
            "id": r["id"],
            "created_at": r["created_at"],
            "resume_filename": r["resume_filename"],
            "match_score": r["match_score"],
            "matched_skills": json.loads(r["matched_skills"]),
            "missing_required": json.loads(r["missing_required"]),
            "missing_preferred": json.loads(r["missing_preferred"]),
        })
    return jsonify(history), 200


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)