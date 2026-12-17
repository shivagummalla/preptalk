import random
from flask import Blueprint, jsonify, request
from db import get_db, serialize_mongo_json

bp = Blueprint("questions", __name__, url_prefix="/api/questions")


@bp.get("")
def list_or_random():
    db = get_db()
    category = request.args.get("category")
    mode = request.args.get("mode", "random")

    query = {"category": category} if category else {}
    if mode == "random":
        total = db["questions"].count_documents(query)
        if total:
            offset = random.randrange(total)
            doc = next(iter(db["questions"].find(query).skip(offset).limit(1)), None)
            if doc:
                return jsonify(serialize_mongo_json(doc))
        return jsonify([])

    docs = list(db["questions"].find(query))
    return jsonify(serialize_mongo_json(docs))


@bp.get("/categories")
def categories():
    db = get_db()
    docs = list(db["questions"].find({}))
    cats = sorted({d["category"] for d in docs})
    return jsonify(serialize_mongo_json(cats))
