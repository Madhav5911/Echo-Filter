import csv
import io
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, send_file, session, url_for
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from config import Config
from database import close_db, get_db, init_db
from ml.classifier import ensure_model, normalize_text, predict_review

PLATFORMS = {"Amazon", "Flipkart", "Myntra", "Other"}


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()

    @app.context_processor
    def globals_for_templates():
        return {"current_user": current_user()}

    @app.route("/")
    def index():
        return redirect(url_for("dashboard" if current_user() else "login"))

    @app.route("/register", methods=("GET", "POST"))
    def register():
        if current_user():
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            username, password = normalize_text(request.form.get("username")), request.form.get("password", "")
            if not 3 <= len(username) <= 50:
                flash("Username must be 3 to 50 characters.", "danger")
            elif len(password) < 8:
                flash("Password must contain at least 8 characters.", "danger")
            else:
                try:
                    get_db().execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, generate_password_hash(password)))
                    get_db().commit()
                    flash("Account created. Please sign in.", "success")
                    return redirect(url_for("login"))
                except Exception:
                    flash("That username is already in use.", "danger")
        return render_template("register.html")

    @app.route("/login", methods=("GET", "POST"))
    def login():
        if current_user():
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            user = get_db().execute("SELECT * FROM users WHERE username = ?", (normalize_text(request.form.get("username")),)).fetchone()
            if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
                session.clear(); session["user_id"] = user["id"]
                return redirect(url_for("dashboard"))
            flash("Invalid username or password.", "danger")
        return render_template("login.html")

    @app.post("/logout")
    @login_required
    def logout():
        session.clear(); flash("You have been signed out.", "success")
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        return render_template("dashboard.html", platforms=sorted(PLATFORMS))

    @app.post("/analyze")
    @login_required
    def analyze_manual():
        if not normalize_text(request.form.get("review_text")):
            flash("Enter review text before analyzing.", "danger")
            return redirect(url_for("dashboard"))
        return redirect(url_for("batch_results", batch_id=save_batch([prediction_from_row(request.form)], "manual", None)))

    @app.post("/upload")
    @login_required
    def upload_csv():
        upload = request.files.get("review_file")
        if not upload or not upload.filename or not upload.filename.lower().endswith(".csv"):
            flash("Choose a CSV file to upload.", "danger")
            return redirect(url_for("dashboard"))
        try:
            reader = csv.DictReader(io.TextIOWrapper(upload.stream, encoding="utf-8-sig"))
            if not reader.fieldnames or "review_text" not in reader.fieldnames:
                raise ValueError("The CSV must contain a review_text column.")
            records = [prediction_from_row(row) for row in reader if normalize_text(row.get("review_text"))]
            if not records:
                raise ValueError("No valid review_text values were found.")
            return redirect(url_for("batch_results", batch_id=save_batch(records, "csv", secure_filename(upload.filename))))
        except (UnicodeDecodeError, csv.Error, ValueError) as error:
            flash(str(error), "danger")
            return redirect(url_for("dashboard"))

    @app.route("/history")
    @login_required
    def history():
        batches = get_db().execute("SELECT * FROM analysis_batches WHERE user_id = ? ORDER BY created_at DESC", (session["user_id"],)).fetchall()
        return render_template("history.html", batches=batches)

    @app.route("/batches/<int:batch_id>")
    @login_required
    def batch_results(batch_id):
        batch, reviews = get_owned_batch(batch_id)
        return render_template("results.html", batch=batch, reviews=reviews)

    @app.route("/batches/<int:batch_id>/export")
    @login_required
    def export_batch(batch_id):
        batch, reviews = get_owned_batch(batch_id)
        book = Workbook(); summary = book.active; summary.title = "Summary"
        for row in (("EchoFilter Analysis Export",), ("Batch ID", batch["id"]), ("Source", batch["source_type"]), ("Imported file", batch["original_filename"] or "Manual entry"), ("Total reviews", batch["total_reviews"]), ("Created at", batch["created_at"]), ("Generated at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))): summary.append(row)
        details = book.create_sheet("Review Results")
        details.append(["Batch ID", "Platform", "Product Name", "Product URL", "Rating", "Review Date", "Review Text", "Prediction", "Confidence (%)", "Signals", "Model Version", "Analyzed At"])
        for review in reviews: details.append([review["batch_id"], review["platform"], review["product_name"], review["product_url"], review["rating"], review["review_date"], review["review_text"], review["prediction"], review["confidence"], review["signals"], review["model_version"], review["analyzed_at"]])
        for sheet in book.worksheets:
            sheet.freeze_panes = "A2"; sheet["A1"].font = Font(bold=True, color="FFFFFF"); sheet["A1"].fill = PatternFill("solid", fgColor="155E75")
            for column in sheet.columns: sheet.column_dimensions[column[0].column_letter].width = min(max(max(len(str(cell.value or "")) for cell in column) + 2, 12), 55)
        output = io.BytesIO(); book.save(output); output.seek(0)
        return send_file(output, as_attachment=True, download_name=f"echofilter_batch_{batch_id}.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    def prediction_from_row(row):
        platform = normalize_text(row.get("platform")) or "Other"
        result = predict_review(row.get("review_text"), ensure_model(app.config))
        return {"platform": platform if platform in PLATFORMS else "Other", "product_name": normalize_text(row.get("product_name")), "product_url": normalize_text(row.get("product_url")), "rating": normalize_text(row.get("rating")), "review_date": normalize_text(row.get("review_date")), "review_text": normalize_text(row.get("review_text")), "prediction": result["label"], "confidence": result["confidence"], "signals": "; ".join(result["signals"]), "model_version": result["model_version"]}

    def save_batch(records, source_type, filename):
        db = get_db()
        batch_id = db.execute("INSERT INTO analysis_batches (user_id, source_type, original_filename, total_reviews) VALUES (?, ?, ?, ?)", (session["user_id"], source_type, filename, len(records))).lastrowid
        db.executemany("INSERT INTO review_predictions (batch_id, platform, product_name, product_url, rating, review_date, review_text, prediction, confidence, signals, model_version) VALUES (:batch_id, :platform, :product_name, :product_url, :rating, :review_date, :review_text, :prediction, :confidence, :signals, :model_version)", [{**record, "batch_id": batch_id} for record in records])
        db.commit(); return batch_id

    def get_owned_batch(batch_id):
        batch = get_db().execute("SELECT * FROM analysis_batches WHERE id = ? AND user_id = ?", (batch_id, session["user_id"])).fetchone()
        if not batch: abort(404)
        reviews = get_db().execute("SELECT * FROM review_predictions WHERE batch_id = ? ORDER BY id", (batch_id,)).fetchall()
        return batch, reviews

    return app


def current_user():
    return get_db().execute("SELECT id, username FROM users WHERE id = ?", (session["user_id"],)).fetchone() if session.get("user_id") else None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        return view(*args, **kwargs) if current_user() else redirect(url_for("login"))
    return wrapped


app = create_app()
if __name__ == "__main__": app.run(debug=True)
