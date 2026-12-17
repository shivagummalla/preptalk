import { useEffect, useRef, useState } from "react";
import { Routes, Route, Link, useNavigate } from "react-router-dom";
import { api } from "./api.js";
import Recorder from "./components/Recorder.jsx";
import QuestionCard from "./components/QuestionCard.jsx";
import ResultsPanel from "./components/ResultsPanel.jsx";
import Dashboard from "./components/Dashboard.jsx";

function getUserId() {
  return "guest";
}

function Practice({ userId }) {
  const [question, setQuestion] = useState(null);
  const [categories, setCategories] = useState([]);
  const [category, setCategory] = useState("");
  const [attempt, setAttempt] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [loadingQuestion, setLoadingQuestion] = useState(false);
  const [error, setError] = useState(null);
  const questionRequestRef = useRef(null);

  const loadQuestion = (cat) => {
    questionRequestRef.current?.abort();
    const controller = new AbortController();
    questionRequestRef.current = controller;
    setAttempt(null);
    setError(null);
    setLoadingQuestion(true);
    api.randomQuestion(cat, { signal: controller.signal })
      .then((nextQuestion) => setQuestion(nextQuestion))
      .catch((e) => {
        if (e.name !== "AbortError") setError(e.message);
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoadingQuestion(false);
      });
  };

  useEffect(() => {
    api.categories().then(setCategories).catch(() => {});
    loadQuestion("");
    return () => questionRequestRef.current?.abort();
  }, []);

  async function handleFinish({ transcript, duration_seconds, segments }) {
    setSubmitting(true);
    setError(null);
    try {
      const result = await api.submitAttempt({
        user_id: userId,
        question_id: question?._id,
        question_text: question?.text,
        transcript,
        duration_seconds,
        segments,
      });
      setAttempt(result);
    } catch (e) {
      setError(e.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="practice">
      <div className="category-row">
        <label>Category:</label>
        <select value={category} onChange={(e) => { setCategory(e.target.value); loadQuestion(e.target.value); }}>
          <option value="">Any</option>
          {categories.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>

      <QuestionCard question={question} onSkip={() => loadQuestion(category)} disabled={loadingQuestion || submitting} />

      {loadingQuestion && <p className="muted">Loading question...</p>}

      {!attempt && (
        <Recorder onFinish={handleFinish} disabled={submitting} />
      )}

      {submitting && <p className="muted">Analyzing response...</p>}
      {error && <p className="notice">{error}</p>}

      {attempt && (
        <>
          <ResultsPanel attempt={attempt} />
          <button className="btn btn-primary" onClick={() => loadQuestion(category)}>
            Next Question
          </button>
        </>
      )}
    </div>
  );
}

export default function App() {
  const [userId, setUserId] = useState(getUserId);
  const [health, setHealth] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth({ status: "unreachable" }));
    api.session().then((data) => setUserId(data.user_id)).catch(() => setUserId("guest"));
  }, []);

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand" onClick={() => navigate("/")}>PrepTalk</div>
        <nav>
          <Link to="/">Practice</Link>
          <Link to="/dashboard">Progress</Link>
        </nav>
        <div className="user-pill">
          {userId} {health && health.status !== "ok" && <span className="dot-warn" title="backend unreachable" />}
        </div>
      </header>

      <main className="app-main">
        <Routes>
          <Route path="/" element={<Practice userId={userId} />} />
          <Route path="/dashboard" element={<Dashboard userId={userId} />} />
        </Routes>
      </main>
    </div>
  );
}
