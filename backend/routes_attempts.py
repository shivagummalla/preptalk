import uuid

from flask import Blueprint, jsonify, request
from db import get_db, now_iso, serialize_mongo_json
from analysis import analyze_transcript

bp = Blueprint("attempts", __name__, url_prefix="/api/attempts")


@bp.post("")
def submit_attempt():
    body = request.get_json(force=True) or {}
    user_id = request.cookies.get("prep_talk_user_id") or body.get("user_id") or str(uuid.uuid4())
    question_id = body.get("question_id")
    question_text = body.get("question_text", "")
    transcript = body.get("transcript", "")
    duration_seconds = float(body.get("duration_seconds") or 0)
    segments = body.get("segments") or []

    if not transcript.strip():
        return jsonify({"error": "transcript is empty"}), 400

    result = analyze_transcript(transcript, duration_seconds, segments)

    db = get_db()
    doc = {
        "user_id": user_id,
        "question_id": question_id,
        "question_text": question_text,
        "transcript": transcript,
        "duration_seconds": duration_seconds,
        "created_at": now_iso(),
        "analysis": result,
    }
    inserted = db["attempts"].insert_one(doc)
    doc["_id"] = inserted.inserted_id

    db["analytics"].insert_one({
        "user_id": user_id,
        "attempt_id": doc["_id"],
        "created_at": doc["created_at"],
        "composite": result["scores"]["composite"],
        "wpm": result["wpm"],
        "filler_rate": result["fillers"]["rate_per_100_words"],
        "star_score": result["structure"]["star_score"],
        "category": None,
    })

    return jsonify(serialize_mongo_json(doc)), 201


@bp.get("/<user_id>")
def list_attempts(user_id):
    db = get_db()
    session_user = request.cookies.get("prep_talk_user_id")
    effective_user = session_user or user_id
    try:
        page = max(int(request.args.get("page", 1)), 1)
        limit = min(max(int(request.args.get("limit", 10)), 1), 100)
    except (TypeError, ValueError):
        return jsonify({"error": "page and limit must be integers"}), 400
    skip = (page - 1) * limit

    total = db["attempts"].count_documents({"user_id": effective_user})
    docs = list(db["attempts"].find({"user_id": effective_user}).sort("created_at", -1).skip(skip).limit(limit))

    for d in docs:
        d["transcript_preview"] = (d.get("transcript", "")[:140])

    payload = {
        "items": serialize_mongo_json(docs),
        "page": page,
        "limit": limit,
        "total": total,
        "pages": max((total + limit - 1) // limit, 1) if total else 1,
    }
    return jsonify(payload)


@bp.get("/detail/<attempt_id>")
def attempt_detail(attempt_id):
    db = get_db()
    session_user = request.cookies.get("prep_talk_user_id")
    doc = db["attempts"].find_one({"_id": attempt_id})
    if not doc:
        return jsonify({"error": "not found"}), 404
    if not session_user or doc.get("user_id") != session_user:
        return jsonify({"error": "forbidden"}), 403
    return jsonify(serialize_mongo_json(doc))
