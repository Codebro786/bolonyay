import { ArrowUp, Mic, Square } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { useCallback, useEffect, useRef, useState } from "react";
import { SPRING } from "../lib/motion";
import { api, ApiError } from "../lib/api";
import { errorText, useSettings } from "../lib/i18n";

const MAX_CHARS = 2000;
const MAX_SECONDS = 110;

type MicState = "idle" | "recording" | "transcribing";

/** MediaRecorder with a live input-level meter. */
function useRecorder(onAudio: (blob: Blob) => void) {
  const [state, setState] = useState<"idle" | "recording">("idle");
  const [levels, setLevels] = useState<number[]>([0, 0, 0, 0, 0]);
  const [seconds, setSeconds] = useState(0);
  const recorder = useRef<MediaRecorder | null>(null);
  const cleanup = useRef<() => void>(() => {});

  const stop = useCallback(() => {
    if (recorder.current && recorder.current.state !== "inactive") recorder.current.stop();
  }, []);

  const start = useCallback(async () => {
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined") throw new Error("unsupported");
    const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
    const mime = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg"].find((m) => MediaRecorder.isTypeSupported?.(m));
    const rec = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
    const chunks: Blob[] = [];
    rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);

    const ctx = new AudioContext();
    const analyser = ctx.createAnalyser();
    analyser.fftSize = 64;
    ctx.createMediaStreamSource(stream).connect(analyser);
    const data = new Uint8Array(analyser.frequencyBinCount);
    let frame = 0;
    const tick = () => {
      analyser.getByteFrequencyData(data);
      const bands = [2, 4, 6, 9, 13].map((i) => Math.min(1, (data[i] || 0) / 200));
      setLevels(bands);
      frame = requestAnimationFrame(tick);
    };
    tick();
    const began = Date.now();
    const timer = window.setInterval(() => {
      const s = Math.round((Date.now() - began) / 1000);
      setSeconds(s);
      if (s >= MAX_SECONDS) stop();
    }, 250);

    cleanup.current = () => {
      cancelAnimationFrame(frame);
      clearInterval(timer);
      stream.getTracks().forEach((track) => track.stop());
      void ctx.close();
    };
    rec.onstop = () => {
      cleanup.current();
      setState("idle");
      setSeconds(0);
      onAudio(new Blob(chunks, { type: rec.mimeType || "audio/webm" }));
    };
    recorder.current = rec;
    rec.start(250);
    setState("recording");
  }, [onAudio, stop]);

  useEffect(() => () => cleanup.current(), []);
  return { state, start, stop, levels, seconds };
}

export function Composer({ onSubmit, busy, followUp, autoFocus, voiceEnabled = true, prefill }: {
  onSubmit: (text: string, fromVoice: boolean) => void;
  busy: boolean;
  followUp?: boolean;
  autoFocus?: boolean;
  voiceEnabled?: boolean;
  prefill?: { text: string; nonce: number } | null;
}) {
  const { t, lang } = useSettings();
  const [text, setText] = useState("");
  const [mic, setMic] = useState<MicState>("idle");
  const [micError, setMicError] = useState("");
  const area = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (prefill) {
      setText(prefill.text);
      area.current?.focus();
    }
  }, [prefill]);

  useEffect(() => {
    const el = area.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 260)}px`;
  }, [text]);

  const handleAudio = useCallback(async (blob: Blob) => {
    setMic("transcribing");
    try {
      const result = await api.transcribe(blob, lang);
      setMic("idle");
      onSubmit(result.text, true);
    } catch (err) {
      setMic("idle");
      setMicError(errorText(t, err instanceof ApiError ? err.code : "voice_error"));
    }
  }, [lang, onSubmit, t]);

  const recorder = useRecorder(handleAudio);

  const toggleMic = async () => {
    setMicError("");
    if (recorder.state === "recording") {
      recorder.stop();
      return;
    }
    try {
      await recorder.start();
      setMic("recording");
    } catch (err) {
      setMic("idle");
      const name = (err as Error)?.name || (err as Error)?.message;
      setMicError(name === "unsupported" ? t.micUnsupported : t.micDenied);
    }
  };

  useEffect(() => {
    if (recorder.state === "idle" && mic === "recording") setMic("transcribing");
  }, [recorder.state, mic]);

  const submit = () => {
    const value = text.trim();
    if (!value || busy) return;
    onSubmit(value, false);
    setText("");
  };

  const recording = recorder.state === "recording";
  return (
    <motion.div layout transition={SPRING} className="composer glass">
      <label htmlFor="question" className="sr-only">{t.placeholder}</label>
      <textarea
        id="question"
        ref={area}
        value={text}
        maxLength={MAX_CHARS}
        autoFocus={autoFocus}
        rows={followUp ? 2 : 3}
        placeholder={followUp ? t.placeholderFollow : t.placeholder}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
            e.preventDefault();
            submit();
          }
        }}
        disabled={recording || mic === "transcribing"}
      />
      <div className="composer-bar">
        <AnimatePresence initial={false} mode="popLayout">
          {voiceEnabled && !recording && (
            <motion.button key="mic" layoutId="voice" transition={SPRING} type="button" className="mic" onClick={toggleMic}
              disabled={busy || mic === "transcribing"} aria-pressed={false}>
              <Mic aria-hidden="true" />{t.record}
            </motion.button>
          )}
          {recording && (
            <motion.div key="bar" layoutId="voice" transition={SPRING} className="voicebar" role="status">
              <span className="meter" aria-hidden="true">
                {recorder.levels.map((v, i) => <i key={i} style={{ height: `${5 + v * 17}px` }} />)}
              </span>
              <span>{t.recording}</span>
              <span className="count" style={{ color: "inherit" }}>{recorder.seconds}s</span>
              <button type="button" className="stop" onClick={toggleMic} aria-label={t.stopRecording}><Square aria-hidden="true" /></button>
            </motion.div>
          )}
        </AnimatePresence>
        {mic === "transcribing" && <span className="mic-status" role="status"><span className="spinner" aria-hidden="true" />{t.transcribing}</span>}
        {!recording && <span className="spacer" />}
        {text.length > MAX_CHARS * 0.8 && <span className="count">{text.length}/{MAX_CHARS}</span>}
        {!recording && (
          <button type="button" className="btn btn-primary send" onClick={submit} disabled={!text.trim() || busy} aria-label={t.send} title={t.send}>
            {busy ? <span className="spinner" aria-hidden="true" /> : <ArrowUp aria-hidden="true" strokeWidth={2.6} />}
          </button>
        )}
      </div>
      {micError && <p className="field-error" role="alert" style={{ margin: "0 10px 4px" }}>{micError}</p>}
    </motion.div>
  );
}
