import { useEffect, useState } from "react";
import { api } from "../api.js";

function Sparkline({ values, max = 100 }) {
  if (!values.length) return null;
  const w = 240, h = 48, pad = 4;
  const step = values.length > 1 ? (w - pad * 2) / (values.length - 1) : 0;
  const points = values
    .map((v, i) => {
      const x = pad + i * step;
      const y = h - pad - (Math.min(v, max) / max) * (h - pad * 2);
      return `${x},${y}`;
    })
    .join(" ");
  return (
    <svg width={w} height={h} className="sparkline">
      <polyline points={points} fill="none" stroke="currentColor" strokeWidth="2" />
    </svg>
  );
}

export default function Dashboard({ userId }) {
  const [summary, setSummary] = useState(null);
  const [attempts, setAttempts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!userId) {
      setLoading(false);
      return;
    }

    const controller = new AbortController();
    setLoading(true);
    setError(null);

    Promise.all([
      api.analytics(userId, { signal: controller.signal }),
      api.listAttempts(userId, { signal: controller.signal }),
    ])
      .then(([s, rows]) => {
        setSummary(s);
        setAttempts(Array.isArray(rows) ? rows : Array.isArray(rows?.items) ? rows.items : []);
      })
      .catch((e) => {
        if (e.name !== "AbortError") setError(e.message);
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });

    return () => controller.abort();
  }, [userId]);

  if (loading) return <p className="muted">Loading history...</p>;
  if (error) return <p className="notice">{error}</p>;
  if (!summary || summary.attempt_count === 0) {
    return <p className="muted">No attempts yet. Practice a question to see your progress here.</p>;
  }

  return (
    <div className="dashboard">
      <div className="dashboard-stats">
        <div className="stat-card">
          <div className="stat-value">{summary.attempt_count}</div>
          <div className="stat-label">Attempts</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{summary.avg_composite}</div>
          <div className="stat-label">Avg. Score</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{summary.avg_wpm}</div>
          <div className="stat-label">Avg. WPM</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{summary.avg_filler_rate}</div>
          <div className="stat-label">Fillers /100w</div>
        </div>
      </div>

      <div className="trend-block">
        <h3>Score Trend {summary.improving ? "(improving)" : ""}</h3>
        <Sparkline values={summary.trend.map((t) => t.composite)} />
      </div>

      <table className="attempts-table">
        <thead>
          <tr>
            <th>Question</th>
            <th>Score</th>
            <th>WPM</th>
            <th>Fillers/100w</th>
            <th>Date</th>
          </tr>
        </thead>
        <tbody>
          {attempts.map((a) => (
            <tr key={a._id}>
              <td>{a.question_text || a.transcript_preview}</td>
              <td>{a.analysis.scores.composite}</td>
              <td>{a.analysis.wpm}</td>
              <td>{a.analysis.fillers.rate_per_100_words}</td>
              <td>{new Date(a.created_at).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
