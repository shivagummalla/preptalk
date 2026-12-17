from flask import Blueprint, jsonify, request
from db import get_db, serialize_mongo_json

bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@bp.get("/<user_id>")
def summary(user_id):
    db = get_db()
    session_user = request.cookies.get("prep_talk_user_id")
    effective_user = session_user or user_id
    rows = list(db["analytics"].find({"user_id": effective_user}).sort("created_at", 1))

    if not rows:
        return jsonify({
            "attempt_count": 0,
            "avg_composite": 0,
            "avg_wpm": 0,
            "avg_filler_rate": 0,
            "avg_star_score": 0,
            "trend": [],
        })

    n = len(rows)
    avg_composite = round(sum(r["composite"] for r in rows) / n, 1)
    avg_wpm = round(sum(r["wpm"] for r in rows) / n, 1)
    avg_filler_rate = round(sum(r["filler_rate"] for r in rows) / n, 2)
    avg_star = round(sum(r["star_score"] for r in rows) / n, 2)

    trend = [
        {
            "index": i + 1,
            "created_at": r["created_at"],
            "composite": r["composite"],
            "wpm": r["wpm"],
            "filler_rate": r["filler_rate"],
            "star_score": r["star_score"],
        }
        for i, r in enumerate(rows)
    ]

    first_half = rows[: n // 2] or rows
    second_half = rows[n // 2:] or rows
    improving = (
        sum(r["composite"] for r in second_half) / len(second_half)
        >= sum(r["composite"] for r in first_half) / len(first_half)
    )

    return jsonify(serialize_mongo_json({
        "attempt_count": n,
        "avg_composite": avg_composite,
        "avg_wpm": avg_wpm,
        "avg_filler_rate": avg_filler_rate,
        "avg_star_score": avg_star,
        "improving": improving,
        "trend": trend,
    }))
