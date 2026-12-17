import io
import os
import requests
from flask import Blueprint, jsonify, request

bp = Blueprint("transcribe", __name__, url_prefix="/api/transcribe")

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
WHISPER_URL = "https://api.openai.com/v1/audio/transcriptions"
MAX_AUDIO_BYTES = int(os.environ.get("MAX_AUDIO_BYTES", str(25 * 1024 * 1024)))


@bp.post("")
def transcribe():
    if not OPENAI_API_KEY:
        return jsonify({
            "error": "server_transcription_disabled",
            "message": "Set OPENAI_API_KEY on the backend to enable Whisper re-transcription. "
                       "The in-browser transcript still works without this.",
        }), 501

    if "audio" not in request.files:
        return jsonify({"error": "no audio file provided"}), 400

    audio_file = request.files["audio"]
    if audio_file.content_length and audio_file.content_length > MAX_AUDIO_BYTES:
        return jsonify({"error": "audio_too_large", "maximum_bytes": MAX_AUDIO_BYTES}), 413

    audio_bytes = audio_file.read()
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        return jsonify({"error": "audio_too_large", "maximum_bytes": MAX_AUDIO_BYTES}), 413

    resp = requests.post(
        WHISPER_URL,
        headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
        files={"file": (audio_file.filename or "clip.webm", (io.BytesIO(audio_bytes), audio_file.filename or "clip.webm"), audio_file.mimetype)},
        data={"model": "whisper-1"},
        timeout=60,
    )
    if resp.status_code != 200:
        return jsonify({"error": "whisper_api_error", "detail": resp.text}), 502

    return jsonify(resp.json())
