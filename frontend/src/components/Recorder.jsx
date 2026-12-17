import { useEffect, useRef, useState } from "react";

const SpeechRecognitionImpl =
  typeof window !== "undefined" && (window.SpeechRecognition || window.webkitSpeechRecognition);

const SEGMENT_GAP_THRESHOLD = 1.2;

export default function Recorder({ onFinish, disabled }) {
  const [status, setStatus] = useState("idle");
  const [liveTranscript, setLiveTranscript] = useState("");
  const [elapsed, setElapsed] = useState(0);
  const [supported, setSupported] = useState(true);
  const [audioBlob, setAudioBlob] = useState(null);

  const recognitionRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const streamRef = useRef(null);
  const startTimeRef = useRef(0);
  const timerRef = useRef(null);
  const activityTimestampsRef = useRef([]);
  const finalTranscriptRef = useRef("");

  useEffect(() => {
    if (!SpeechRecognitionImpl) setSupported(false);
    return () => cleanup();
  }, []);

  function cleanup() {
    if (timerRef.current) clearInterval(timerRef.current);
    if (recognitionRef.current) {
      recognitionRef.current.onresult = null;
      recognitionRef.current.onend = null;
      try { recognitionRef.current.stop(); } catch {}
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
    }
  }

  async function start() {
    setLiveTranscript("");
    finalTranscriptRef.current = "";
    activityTimestampsRef.current = [];
    chunksRef.current = [];
    setAudioBlob(null);

    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    streamRef.current = stream;

    const recorder = new MediaRecorder(stream);
    recorder.ondataavailable = (e) => { if (e.data.size > 0) chunksRef.current.push(e.data); };
    recorder.onstop = () => {
      const blob = new Blob(chunksRef.current, { type: "audio/webm" });
      setAudioBlob(blob);
    };
    mediaRecorderRef.current = recorder;
    recorder.start();

    if (SpeechRecognitionImpl) {
      const recognition = new SpeechRecognitionImpl();
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.lang = "en-US";

      recognition.onresult = (event) => {
        activityTimestampsRef.current.push(performance.now());
        let interim = "";
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const chunk = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            finalTranscriptRef.current += chunk + " ";
          } else {
            interim += chunk;
          }
        }
        setLiveTranscript((finalTranscriptRef.current + interim).trim());
      };

      recognition.onerror = () => {};
      recognition.onend = () => {
        if (mediaRecorderRef.current && mediaRecorderRef.current.state === "recording") {
          try { recognition.start(); } catch {}
        }
      };

      recognitionRef.current = recognition;
      recognition.start();
    }

    startTimeRef.current = performance.now();
    setElapsed(0);
    timerRef.current = setInterval(() => {
      setElapsed((performance.now() - startTimeRef.current) / 1000);
    }, 200);

    setStatus("recording");
  }

  function stop() {
    clearInterval(timerRef.current);
    if (recognitionRef.current) {
      recognitionRef.current.onend = null;
      try { recognitionRef.current.stop(); } catch {}
    }
    if (mediaRecorderRef.current) mediaRecorderRef.current.stop();
    if (streamRef.current) streamRef.current.getTracks().forEach((t) => t.stop());
    setStatus("stopped");
  }

  function buildSegments() {
    const t0 = startTimeRef.current;
    const points = activityTimestampsRef.current.map((t) => (t - t0) / 1000);
    if (points.length === 0) return [];

    const segments = [];
    let segStart = points[0];
    let segEnd = points[0];
    for (let i = 1; i < points.length; i++) {
      if (points[i] - segEnd > SEGMENT_GAP_THRESHOLD) {
        segments.push({ text: "", start: segStart, end: segEnd });
        segStart = points[i];
      }
      segEnd = points[i];
    }
    segments.push({ text: "", start: segStart, end: segEnd });
    return segments;
  }

  function submit() {
    const transcript = (finalTranscriptRef.current || liveTranscript).trim();
    onFinish({
      transcript,
      duration_seconds: elapsed,
      segments: buildSegments(),
      audioBlob,
    });
  }

  function reset() {
    setStatus("idle");
    setLiveTranscript("");
    setElapsed(0);
    setAudioBlob(null);
  }

  return (
    <div className="recorder">
      {!supported && (
        <p className="notice">
          Live speech recognition isn't available in this browser. Try Chrome or Edge,
          or record and submit a blank transcript to type your answer manually below.
        </p>
      )}

      <div className="recorder-row">
        {status === "idle" && (
          <button className="btn btn-primary" onClick={start} disabled={disabled}>
            Start Answer
          </button>
        )}
        {status === "recording" && (
          <button className="btn btn-stop" onClick={stop}>
            Stop ({elapsed.toFixed(1)}s)
          </button>
        )}
        {status === "stopped" && (
          <>
            <button className="btn btn-primary" onClick={submit}>Submit for Analysis</button>
            <button className="btn btn-ghost" onClick={reset}>Discard &amp; Retry</button>
          </>
        )}
      </div>

      {status === "recording" && <div className="rec-dot">recording</div>}

      <textarea
        className="transcript-box"
        value={status === "stopped" ? finalTranscriptRef.current : liveTranscript}
        onChange={(e) => { finalTranscriptRef.current = e.target.value; setLiveTranscript(e.target.value); }}
        placeholder="Transcript will appear here as you speak. You can also type or correct it manually."
        rows={6}
      />

      {status === "stopped" && audioBlob && (
        <audio className="playback" controls src={URL.createObjectURL(audioBlob)} />
      )}
    </div>
  );
}
