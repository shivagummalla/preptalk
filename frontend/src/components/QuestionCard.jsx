export default function QuestionCard({ question, onSkip, disabled }) {
  if (!question) return null;
  return (
    <div className="question-card">
      <span className="tag">{question.category}</span>
      <p className="question-text">{question.text}</p>
      <button className="btn btn-ghost btn-small" onClick={onSkip} disabled={disabled}>
        Different Question
      </button>
    </div>
  );
}
