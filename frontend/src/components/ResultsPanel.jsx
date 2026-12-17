function ScoreBar({ label, value }) {
  return (
    <div className="score-bar-row">
      <div className="score-bar-label">
        <span>{label}</span>
        <span>{value}</span>
      </div>
      <div className="score-bar-track">
        <div className="score-bar-fill" style={{ width: `${Math.max(0, Math.min(100, value))}%` }} />
      </div>
    </div>
  );
}

function highlightFillers(transcript, fillerWords) {
  if (!transcript) return null;
  const words = fillerWords.map((w) => w.word.toLowerCase());
  const parts = transcript.split(/(\s+)/);
  return parts.map((part, i) => {
    const clean = part.toLowerCase().replace(/[^a-z']/g, "");
    const isFiller = clean && words.includes(clean);
    return isFiller ? (
      <mark key={i} className="filler-mark">{part}</mark>
    ) : (
      <span key={i}>{part}</span>
    );
  });
}

export default function ResultsPanel({ attempt }) {
  if (!attempt) return null;
  const a = attempt.analysis;
  const scores = a.scores;

  return (
    <div className="results-panel">
      <div className="results-header">
        <div>
          <div className="tier-label">{scores.tier}</div>
          <div className="composite-score">{scores.composite}<span className="composite-max">/100</span></div>
        </div>
        <div className="results-meta">
          <div>{a.word_count} words &middot; {a.duration_seconds}s &middot; {a.wpm} wpm ({a.pace_verdict})</div>
        </div>
      </div>

      <div className="score-breakdown">
        <ScoreBar label="Fluency" value={scores.fluency} />
        <ScoreBar label="Pacing" value={scores.pacing} />
        <ScoreBar label="Structure (STAR)" value={scores.structure} />
        <ScoreBar label="Pause Control" value={scores.pause_control} />
      </div>

      <div className="results-grid">
        <div className="results-block">
          <h3>Fillers</h3>
          <p>{a.fillers.strong_count} filler words &middot; {a.fillers.rate_per_100_words} per 100 words</p>
          {a.fillers.crutch_count > 0 && (
            <p className="muted">{a.fillers.crutch_count} crutch words (like, so, actually) also tracked separately</p>
          )}
          {a.fillers.top.length > 0 && (
            <ul className="tag-list">
              {a.fillers.top.map((f) => (
                <li key={f.word}>{f.word} &times;{f.count}</li>
              ))}
            </ul>
          )}
        </div>

        <div className="results-block">
          <h3>Pauses</h3>
          <p>{a.pauses.long_pause_count} pause(s) over {a.pauses.threshold_seconds}s</p>
          {a.pauses.long_pause_count > 0 && (
            <p className="muted">avg length {a.pauses.avg_long_pause_seconds}s</p>
          )}
        </div>

        <div className="results-block">
          <h3>Answer Structure</h3>
          <p>{a.structure.star_score}/4 STAR components detected</p>
          {a.structure.missing.length > 0 && (
            <p className="muted">Missing: {a.structure.missing.join(", ")}</p>
          )}
          {a.run_on_answer && <p className="muted">Answer may be running on — avg {a.avg_sentence_length} words/sentence</p>}
        </div>
      </div>

      <div className="results-block">
        <h3>Transcript</h3>
        <p className="transcript-highlighted">{highlightFillers(attempt.transcript, a.fillers.top)}</p>
      </div>
    </div>
  );
}
