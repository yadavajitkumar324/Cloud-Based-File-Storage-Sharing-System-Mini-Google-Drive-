import base64
import json
import os
import uuid

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from werkzeug.utils import secure_filename

from config import Config
from database.models import (
    add_file_metadata,
    delete_file_by_id,
    get_file_by_id,
    init_db,
    list_files_by_owner,
)
from services.auth_service import AuthService
from services.s3_service import S3Service


class User(UserMixin):
    def __init__(self, user_id: str, email: str):
        self.id = user_id
        self.email = email


def _decode_jwt_payload(token: str) -> dict:
    # Cognito ID token is a JWT; decode payload for user identity fields.
    try:
        parts = token.split(".")
        payload = parts[1]
        payload += "=" * (-len(payload) % 4)
        data = base64.urlsafe_b64decode(payload.encode("utf-8"))
        return json.loads(data.decode("utf-8"))
    except Exception:
        return {}


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    Config.validate()

    os.makedirs("database", exist_ok=True)
    init_db(app.config["DATABASE_PATH"])

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.init_app(app)

    auth_service = AuthService(
        region=app.config["COGNITO_REGION"],
        app_client_id=app.config["COGNITO_APP_CLIENT_ID"],
        app_client_secret=app.config["COGNITO_APP_CLIENT_SECRET"],
        aws_access_key_id=app.config["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=app.config["AWS_SECRET_ACCESS_KEY"],
        aws_session_token=app.config["AWS_SESSION_TOKEN"],
    )
    s3_service = S3Service(
        bucket_name=app.config["S3_BUCKET_NAME"],
        region=app.config["S3_REGION"],
        aws_access_key_id=app.config["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=app.config["AWS_SECRET_ACCESS_KEY"],
        aws_session_token=app.config["AWS_SESSION_TOKEN"],
    )

    @login_manager.user_loader
    def load_user(user_id: str):
        email = session.get("user_email")
        if not email:
            return None
        return User(user_id=user_id, email=email)

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            if not email or not password:
                flash("Email and password are required.", "danger")
                return redirect(url_for("register"))

            try:
                auth_service.register_user(email=email, password=password)
                flash(
                    "Registration successful. Enter your email verification code to activate your account.",
                    "success",
                )
                return redirect(url_for("confirm_account", email=email))
            except Exception as exc:
                flash(str(exc), "danger")
                return redirect(url_for("register"))

        return render_template("register.html")

    @app.route("/confirm", methods=["GET", "POST"])
    def confirm_account():
        email = request.values.get("email", "").strip().lower()
        code = request.values.get("code", "").strip()
        action = request.values.get("action", "confirm")

        if request.method == "POST":
            if not email:
                flash("Email is required.", "danger")
                return redirect(url_for("confirm_account"))

            if action == "resend":
                try:
                    auth_service.resend_confirmation_code(email=email)
                    flash("A new verification code has been sent to your email.", "info")
                except Exception as exc:
                    flash(str(exc), "danger")
                return redirect(url_for("confirm_account", email=email))

            if not code:
                flash("Verification code is required.", "danger")
                return redirect(url_for("confirm_account", email=email))

            try:
                auth_service.confirm_user(email=email, code=code)
                flash("Account verified successfully. Please sign in.", "success")
                return redirect(url_for("login"))
            except Exception as exc:
                flash(str(exc), "danger")
                return redirect(url_for("confirm_account", email=email))

        return render_template("confirm.html", email=email)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            if not email or not password:
                flash("Email and password are required.", "danger")
                return redirect(url_for("login"))

            try:
                tokens = auth_service.authenticate_user(email=email, password=password)
                payload = _decode_jwt_payload(tokens.get("IdToken", ""))
                cognito_sub = payload.get("sub", email)

                session["user_email"] = email
                session["id_token"] = tokens.get("IdToken")
                session["access_token"] = tokens.get("AccessToken")

                login_user(User(user_id=cognito_sub, email=email), remember=False)
                flash("Logged in successfully.", "success")
                return redirect(url_for("dashboard"))
            except Exception as exc:
                message = str(exc)
                if "not confirmed" in message.lower() or "user is not confirmed" in message.lower():
                    flash("Your account is not verified yet. Enter the verification code sent to your email.", "warning")
                    return redirect(url_for("confirm_account", email=email))

                flash(message, "danger")
                return redirect(url_for("login"))

        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        session.clear()
        flash("Logged out.", "info")
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        files = list_files_by_owner(app.config["DATABASE_PATH"], current_user.id)
        total_bytes = sum(item["file_size"] for item in files)
        storage_limit_mb = int(os.getenv("USER_STORAGE_LIMIT_MB", "200"))
        storage_limit_bytes = storage_limit_mb * 1024 * 1024
        usage_percent = 0
        if storage_limit_bytes > 0:
            usage_percent = min(round((total_bytes / storage_limit_bytes) * 100, 2), 100)

        return render_template(
            "dashboard.html",
            files=files,
            max_file_mb=app.config["MAX_FILE_SIZE_MB"],
            total_bytes=total_bytes,
            storage_limit_mb=storage_limit_mb,
            usage_percent=usage_percent,
        )

    @app.route("/upload", methods=["POST"])
    @login_required
    def upload_file():
        file = request.files.get("file")
        if not file or file.filename == "":
            return jsonify({"ok": False, "message": "No file selected."}), 400

        safe_name = secure_filename(file.filename)
        if not safe_name:
            return jsonify({"ok": False, "message": "Invalid filename."}), 400

        key = f"{current_user.id}/{uuid.uuid4().hex}_{safe_name}"

        try:
            file_size = s3_service.upload_fileobj(file, key=key, content_type=file.content_type)
            file_id = add_file_metadata(
                app.config["DATABASE_PATH"],
                owner_id=current_user.id,
                filename=safe_name,
                s3_key=key,
                file_size=file_size,
            )
            return jsonify({"ok": True, "message": "File uploaded.", "file_id": file_id})
        except Exception as exc:
            return jsonify({"ok": False, "message": str(exc)}), 500

    @app.route("/download/<int:file_id>")
    @login_required
    def download_file(file_id: int):
        file_record = get_file_by_id(app.config["DATABASE_PATH"], file_id)
        if not file_record or file_record["owner_id"] != current_user.id:
            flash("File not found.", "danger")
            return redirect(url_for("dashboard"))

        try:
            url = s3_service.generate_download_url(file_record["s3_key"], expires_in=300)
            return redirect(url)
        except Exception as exc:
            flash(str(exc), "danger")
            return redirect(url_for("dashboard"))

    @app.route("/delete/<int:file_id>", methods=["POST"])
    @login_required
    def delete_file(file_id: int):
        file_record = get_file_by_id(app.config["DATABASE_PATH"], file_id)
        if not file_record or file_record["owner_id"] != current_user.id:
            flash("File not found.", "danger")
            return redirect(url_for("dashboard"))

        try:
            s3_service.delete_file(file_record["s3_key"])
            delete_file_by_id(app.config["DATABASE_PATH"], file_id)
            flash("File deleted.", "success")
        except Exception as exc:
            flash(str(exc), "danger")

        return redirect(url_for("dashboard"))

    @app.route("/share/<int:file_id>", methods=["POST"])
    @login_required
    def share_file(file_id: int):
        file_record = get_file_by_id(app.config["DATABASE_PATH"], file_id)
        if not file_record or file_record["owner_id"] != current_user.id:
            return jsonify({"ok": False, "message": "File not found."}), 404

        expires_in = int(request.form.get("expires_in", "3600"))
        expires_in = min(max(expires_in, 60), 86400)

        try:
            share_url = s3_service.generate_share_url(file_record["s3_key"], expires_in=expires_in)
            return jsonify({"ok": True, "share_url": share_url, "expires_in": expires_in})
        except Exception as exc:
            return jsonify({"ok": False, "message": str(exc)}), 500

    @app.errorhandler(413)
    def request_entity_too_large(_error):
        return jsonify(
            {
                "ok": False,
                "message": f"File is too large. Max allowed size is {app.config['MAX_FILE_SIZE_MB']} MB.",
            }
        ), 413

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
