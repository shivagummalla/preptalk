import os
import uuid

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, request

from db import get_db, storage_backend_name

load_dotenv()
from seed_questions import seed
import routes_questions
import routes_attempts
import routes_analytics
import routes_transcribe


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

    frontend_origin = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")
    allowed_origins = {frontend_origin, "http://127.0.0.1:5173"}

    @app.after_request
    def add_cors_headers(response):
        origin = request.headers.get("Origin")
        if origin in allowed_origins:
            response.headers["Access-Control-Allow-Origin"] = origin
        else:
            response.headers["Access-Control-Allow-Origin"] = frontend_origin
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response

    db = get_db()
    seed(db)
    if storage_backend_name() != "in-memory (fallback)":
        db["attempts"].create_index([("user_id", 1), ("created_at", -1)])
        db["analytics"].create_index([("user_id", 1), ("created_at", 1)])
        db["questions"].create_index([("category", 1)])

    app.register_blueprint(routes_questions.bp)
    app.register_blueprint(routes_attempts.bp)
    app.register_blueprint(routes_analytics.bp)
    app.register_blueprint(routes_transcribe.bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "storage_backend": storage_backend_name()})

    @app.get("/api/session")
    def session_user():
        user_id = request.cookies.get("prep_talk_user_id") or str(uuid.uuid4())
        response = jsonify({"user_id": user_id})
        response.set_cookie("prep_talk_user_id", user_id, samesite="Lax", httponly=True)
        return response

    @app.get("/")
    def frontend_redirect():
        return redirect("http://localhost:5173/")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False, host="0.0.0.0", port=5000)
