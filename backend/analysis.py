import re

STRONG_FILLERS = ["um", "umm", "uh", "uhh", "erm", "er", "ah"]
FILLER_PHRASES = ["you know", "i mean", "kind of", "sort of"]
CRUTCH_WORDS = ["like", "actually", "basically", "literally", "so", "right", "well"]

STAR_MARKERS = {
    "situation": ["when i", "at my", "during my", "while working", "in my previous",
                  "there was a time", "back when", "at the time"],
    "task": ["i needed to", "i was responsible", "my goal was", "the challenge was",
             "i had to", "my task was", "we were asked to"],
    "action": ["so i", "i decided", "i took the initiative", "i implemented",
               "i started by", "my approach was", "i chose to", "i organized"],
    "result": ["as a result", "in the end", "ultimately", "this led to",
               "we achieved", "improved by", "i learned", "the outcome was"],
}

IDEAL_WPM_LOW, IDEAL_WPM_HIGH = 120, 160
LONG_PAUSE_SECONDS = 1.5


def _count_occurrences(text_lower, term):
    if " " in term:
        return text_lower.count(term)
    return len(re.findall(r"\b" + re.escape(term) + r"\b", text_lower))


def analyze_transcript(transcript, duration_seconds, segments=None):
    text = (transcript or "").strip()
    text_lower = text.lower()
    words = re.findall(r"[a-zA-Z']+", text_lower)
    word_count = len(words)
    duration_minutes = max(duration_seconds / 60.0, 1 / 60.0)

    strong_hits = {w: _count_occurrences(text_lower, w) for w in STRONG_FILLERS}
    phrase_hits = {p: _count_occurrences(text_lower, p) for p in FILLER_PHRASES}
    crutch_hits = {w: _count_occurrences(text_lower, w) for w in CRUTCH_WORDS}

    strong_total = sum(strong_hits.values()) + sum(phrase_hits.values())
    crutch_total = sum(crutch_hits.values())

    filler_rate_per_100 = (strong_total / word_count * 100) if word_count else 0
    crutch_rate_per_100 = (crutch_total / word_count * 100) if word_count else 0

    top_fillers = sorted(
        {**{k: v for k, v in strong_hits.items() if v},
         **{k: v for k, v in phrase_hits.items() if v}}.items(),
        key=lambda kv: -kv[1],
    )[:5]

    wpm = word_count / duration_minutes if duration_minutes else 0
    if wpm < IDEAL_WPM_LOW:
        pace_verdict = "slow"
    elif wpm > IDEAL_WPM_HIGH:
        pace_verdict = "fast"
    else:
        pace_verdict = "ideal"

    long_pauses = []
    if segments and len(segments) > 1:
        for a, b in zip(segments, segments[1:]):
            gap = b.get("start", 0) - a.get("end", 0)
            if gap >= LONG_PAUSE_SECONDS:
                long_pauses.append(round(gap, 2))
    pause_count = len(long_pauses)
    avg_pause = round(sum(long_pauses) / pause_count, 2) if pause_count else 0.0

    star_hits = {}
    for label, markers in STAR_MARKERS.items():
        star_hits[label] = any(m in text_lower for m in markers)

    ordered_labels = ["situation", "task", "action", "result"]
    ordered_positions = {}
    for label in ordered_labels:
        positions = []
        for marker in STAR_MARKERS[label]:
            pos = text_lower.find(marker)
            if pos != -1:
                positions.append(pos)
        ordered_positions[label] = min(positions) if positions else None

    star_score = 0
    for label in ordered_labels:
        if star_hits.get(label):
            star_score += 1

    valid_sequence = True
    previous_position = -1
    for label in ordered_labels:
        pos = ordered_positions.get(label)
        if pos is None:
            continue
        if pos < previous_position:
            valid_sequence = False
            break
        previous_position = pos

    if not valid_sequence:
        star_score = min(star_score, 2)

    missing_star = [k for k, v in star_hits.items() if not v]

    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    avg_sentence_len = (word_count / len(sentences)) if sentences else word_count
    run_on = avg_sentence_len > 35  # heuristic threshold

    fluency_score = max(0, 100 - (filler_rate_per_100 * 12) - (crutch_rate_per_100 * 4))
    fluency_score = min(fluency_score, 100)

    if pace_verdict == "ideal":
        pacing_score = 100
    else:
        distance = (IDEAL_WPM_LOW - wpm) if wpm < IDEAL_WPM_LOW else (wpm - IDEAL_WPM_HIGH)
        pacing_score = max(0, 100 - distance * 2)

    structure_score = (star_score / 4) * 100

    pause_penalty = min(pause_count * 8, 40)
    pause_score = max(0, 100 - pause_penalty)

    composite = (
        fluency_score * 0.40
        + pacing_score * 0.25
        + structure_score * 0.25
        + pause_score * 0.10
    )
    composite = round(composite, 1)

    if composite >= 85:
        tier = "Excellent"
    elif composite >= 70:
        tier = "Strong"
    elif composite >= 50:
        tier = "Developing"
    else:
        tier = "Needs Work"

    return {
        "word_count": word_count,
        "duration_seconds": round(duration_seconds, 1),
        "wpm": round(wpm, 1),
        "pace_verdict": pace_verdict,
        "fillers": {
            "strong_count": strong_total,
            "crutch_count": crutch_total,
            "rate_per_100_words": round(filler_rate_per_100, 2),
            "crutch_rate_per_100_words": round(crutch_rate_per_100, 2),
            "top": [{"word": w, "count": c} for w, c in top_fillers],
        },
        "pauses": {
            "long_pause_count": pause_count,
            "avg_long_pause_seconds": avg_pause,
            "threshold_seconds": LONG_PAUSE_SECONDS,
        },
        "structure": {
            "star_score": star_score,
            "detected": [k for k, v in star_hits.items() if v],
            "missing": missing_star,
        },
        "run_on_answer": run_on,
        "avg_sentence_length": round(avg_sentence_len, 1),
        "scores": {
            "fluency": round(fluency_score, 1),
            "pacing": round(pacing_score, 1),
            "structure": round(structure_score, 1),
            "pause_control": round(pause_score, 1),
            "composite": composite,
            "tier": tier,
        },
    }
