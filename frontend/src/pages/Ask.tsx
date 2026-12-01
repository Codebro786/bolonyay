import { Mic, RotateCcw } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { useCallback, useEffect, useRef, useState } from "react";
import { ARRIVE } from "../lib/motion";
import { Link } from "react-router-dom";
import { AnswerMemo } from "../components/Answer";
import { ErrorNotice, ProgressSteps } from "../components/common";
import { Composer } from "../components/Composer";
import { api, ApiError, ask, type HistoryTurn } from "../lib/api";
import { useSettings } from "../lib/i18n";
import type { AskResult, Health, LawSource, Step } from "../lib/types";

interface Turn {
  id: number;
  question: string;
  fromVoice: boolean;
  steps: Step[];
  result?: AskResult;
  error?: unknown;
}

const LAW_LABELS: Record<string, { en: string; hi: string }> = {
  coi: { en: "Constitution of India", hi: "भारत का संविधान" },
  bns: { en: "Bharatiya Nyaya Sanhita, 2023", hi: "भारतीय न्याय संहिता, 2023" },
  bnss: { en: "Bharatiya Nagarik Suraksha Sanhita, 2023", hi: "भारतीय नागरिक सुरक्षा संहिता, 2023" },
  bsa: { en: "Bharatiya Sakshya Adhiniyam, 2023", hi: "भारतीय साक्ष्य अधिनियम, 2023" },
  rti: { en: "Right to Information Act, 2005", hi: "सूचना का अधिकार अधिनियम, 2005" },
  cpa: { en: "Consumer Protection Act, 2019", hi: "उपभोक्ता संरक्षण अधिनियम, 2019" },
};
export const lawName = (id: string, lang: "en" | "hi", fallback = "") => LAW_LABELS[id]?.[lang] || fallback;

const STORE_KEY = "bn-thread";

function loadThread(): Turn[] {
  try {
    const saved = JSON.parse(sessionStorage.getItem(STORE_KEY) || "[]") as Turn[];
    return saved.filter((turn) => turn.result).map((turn) => ({ ...turn, steps: [] }));
  } catch {
    return [];
  }
}

export function AskPage() {
  const { t, lang } = useSettings();
  const [turns, setTurns] = useState<Turn[]>(loadThread);
  const [busy, setBusy] = useState(false);
  const [health, setHealth] = useState<Health | null>(null);
  const [laws, setLaws] = useState<LawSource[]>([]);
  const [prefill, setPrefill] = useState<{ text: string; nonce: number } | null>(null);
  const abort = useRef<AbortController | null>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const nextId = useRef(turns.length + 1);

  useEffect(() => {
    api.health().then(setHealth).catch(() => {});
    api.sources().then(setLaws).catch(() => {});
  }, []);

  useEffect(() => {
    try {
      sessionStorage.setItem(STORE_KEY, JSON.stringify(turns.filter((turn) => turn.result).slice(-12)));
    } catch {
      /* storage blocked */
    }
  }, [turns]);

  const run = useCallback(async (question: string, fromVoice: boolean, history: HistoryTurn[]) => {
    const id = nextId.current++;
    setTurns((prev) => [...prev, { id, question, fromVoice, steps: [] }]);
    setBusy(true);
    abort.current = new AbortController();
    requestAnimationFrame(() => endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }));
    const update = (patch: Partial<Turn>) => setTurns((prev) => prev.map((turn) => (turn.id === id ? { ...turn, ...patch } : turn)));
    try {
      const result = await ask(question, lang, history, (steps) => update({ steps }), abort.current.signal);
      update({ result, steps: [] });
    } catch (error) {
      if (!(error instanceof ApiError && error.code === "aborted")) update({ error, steps: [] });
    } finally {
      setBusy(false);
    }
  }, [lang]);

  const submit = useCallback((question: string, fromVoice: boolean) => {
    const history: HistoryTurn[] = [];
    for (const turn of turns.slice(-3)) {
      if (!turn.result) continue;
      history.push({ role: "user", content: turn.question });
      history.push({ role: "assistant", content: turn.result.analysis?.summary || turn.result.message || "",
        missing_facts: turn.result.analysis?.missing_facts || [] });
    }
    void run(question, fromVoice, history);
  }, [run, turns]);

  const retry = (turn: Turn) => {
    setTurns((prev) => prev.filter((x) => x.id !== turn.id));
    submit(turn.question, turn.fromVoice);
  };

  const reset = () => {
    abort.current?.abort();
    setTurns([]);
    setBusy(false);
  };

  const voice = health ? health.voice : true;

  if (turns.length === 0) {
    return (
      <>
        <section className="wrap hero">
          <div>
            <span className="eyebrow">{t.heroEyebrow}</span>
            <h1 className="display">{t.heroTitle}</h1>
            <p className="lede" style={{ marginBottom: 28 }}>{t.heroText}</p>
            <Composer onSubmit={submit} busy={busy} voiceEnabled={voice} prefill={prefill} />
            {health?.status === "starting" && <p className="small muted" role="status" style={{ marginTop: 10 }}>{t.errors.starting}</p>}
          </div>
          <aside className="hero-side" aria-labelledby="examples-title">
            <h2 id="examples-title" className="side-title">{t.examplesTitle}</h2>
            <ul className="examples">
              {t.examples.map((example) => (
                <li key={example}><button onClick={() => submit(example, false)}>{example}</button></li>
              ))}
            </ul>
            <p className="small muted row" style={{ marginTop: 14, gap: 6 }}><Mic size={15} aria-hidden="true" />
              {lang === "hi" ? "माइक दबाएँ और हिंदी या अंग्रेज़ी में बोलें।" : "Press Speak and talk in Hindi or English."}
            </p>
          </aside>
        </section>
        <section className="wrap coverage" aria-labelledby="coverage-title">
          <h2 id="coverage-title" className="side-title">{t.coverageTitle}</h2>
          <div className="laws">
            {(laws.length ? laws : Object.keys(LAW_LABELS).map((id) => ({ id, abbreviation: id.toUpperCase(), provisions: 0, edition: "" } as LawSource))).map((law) => (
              <Link key={law.id} to={`/browse/${law.id}`} className="law">
                <div className="law-abbr">{law.abbreviation}</div>
                <div className="law-name">{lawName(law.id, lang, law.short_name)}</div>
                <div className="law-meta">
                  {law.provisions ? `${law.provisions} ${law.unit === "Article" ? (lang === "hi" ? "अनुच्छेद व अनुसूचियाँ" : "Articles & Schedules") : (lang === "hi" ? "धाराएँ" : "Sections")}` : " "}
                </div>
              </Link>
            ))}
          </div>
        </section>
      </>
    );
  }

  const last = turns[turns.length - 1];
  return (
    <div className="wrap">
      <div className="read" style={{ marginInline: "auto" }}>
        <div className="thread-head no-print">
          <span className="eyebrow">{t.nav.ask}</span>
          <button className="btn btn-ghost btn-sm" onClick={reset}><RotateCcw aria-hidden="true" />{t.newChat}</button>
        </div>
        <div className="thread">
          {turns.map((turn) => (
            <div key={turn.id} style={{ display: "grid", gap: 16 }}>
              <motion.div className="turn-user" {...ARRIVE}>
                <div className="who">{turn.fromVoice && <Mic aria-hidden="true" />}{turn.fromVoice ? t.youSaid : t.you}</div>
                <p>{turn.question}</p>
              </motion.div>
              <AnimatePresence mode="wait">
              {turn.result && (
                <motion.div key="answer" {...ARRIVE}><AnswerMemo result={turn.result} autoSpeak={turn.fromVoice && turn === last}
                  onFollowUp={(q) => setPrefill({ text: `${q.replace(/[?？।]\s*$/, "")}: `, nonce: Date.now() })}
                  onRetry={() => retry(turn)} /></motion.div>
              )}
              {turn.error != null && <motion.div key="error" {...ARRIVE}><ErrorNotice error={turn.error} onRetry={() => retry(turn)} /></motion.div>}
              {!turn.result && turn.error == null && <motion.div key="progress" {...ARRIVE}><ProgressSteps steps={turn.steps} /></motion.div>}
              </AnimatePresence>
            </div>
          ))}
          <div ref={endRef} />
        </div>
        <div className="dock no-print">
          <Composer onSubmit={submit} busy={busy} followUp voiceEnabled={voice} prefill={prefill} autoFocus />
        </div>
      </div>
    </div>
  );
}
