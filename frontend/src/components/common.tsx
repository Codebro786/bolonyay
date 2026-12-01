import { AlertTriangle, Check, ChevronRight, ExternalLink, Info, Loader2, Square, Volume2 } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { useEffect, useRef, useState } from "react";
import { SPRING } from "../lib/motion";
import { api, ApiError } from "../lib/api";
import { errorText, useSettings } from "../lib/i18n";
import type { Lang, SourceRef, Step } from "../lib/types";

export function Notice({ tone = "info", children, action }: {
  tone?: "info" | "warn" | "bad"; children: React.ReactNode; action?: React.ReactNode;
}) {
  const Icon = tone === "info" ? Info : AlertTriangle;
  return (
    <div className={`notice notice-${tone}`} role={tone === "bad" ? "alert" : "status"}>
      <Icon aria-hidden="true" />
      <div className="grow">{children}</div>
      {action}
    </div>
  );
}

export function ErrorNotice({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const { t } = useSettings();
  const code = error instanceof ApiError ? error.code : "failed";
  return (
    <Notice tone="bad" action={onRetry && <button className="btn btn-ghost btn-sm" onClick={onRetry}>{t.retry}</button>}>
      <p>{errorText(t, code)}</p>
    </Notice>
  );
}

/** One official provision: citation, heading, explanation, and the verbatim text on demand. */
export function ProvisionCard({ citation, label, heading, why, text, meta, badges, defaultOpen = false }: {
  citation: string; label: string; heading: string; why?: string; text: string;
  meta?: React.ReactNode; badges?: React.ReactNode; defaultOpen?: boolean;
}) {
  const { t } = useSettings();
  const [open, setOpen] = useState(defaultOpen);
  const id = useRef(`prov-${Math.random().toString(36).slice(2)}`).current;
  return (
    <article className="prov">
      <div className="prov-head">
        <span className="cite" title={citation}>{label}</span>
        <span className="prov-title" lang="en">{heading}</span>
      </div>
      {why && <p className="prov-why">{why}</p>}
      {(meta || badges) && <div className="prov-meta">{badges}{meta}</div>}
      <button className="official-toggle no-print" aria-expanded={open} aria-controls={id} onClick={() => setOpen(!open)}>
        <ChevronRight aria-hidden="true" />
        {open ? t.hideOfficial : t.showOfficial}
      </button>
      <AnimatePresence initial={false}>
        {open && (
          <motion.div className="official" id={id} key="official"
            initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }} transition={SPRING}>
            <p className="official-label">{t.officialText}: {citation}</p>
            <p className="statute" lang="en">{text}</p>
          </motion.div>
        )}
      </AnimatePresence>
      {/* Printed answers always include the official text. */}
      <div className="official print-only"><p className="statute" lang="en">{text}</p></div>
    </article>
  );
}

export function SourceMeta({ source }: { source: SourceRef }) {
  const { t } = useSettings();
  return (
    <>
      {source.via && <span className="tag">{t.matched[source.via] || source.via}</span>}
      <span>{source.source}, {t.page} {source.page}{source.page_end && source.page_end !== source.page ? `–${source.page_end}` : ""}</span>
      {source.official_url && (
        <a href={source.official_url} target="_blank" rel="noreferrer" className="row" style={{ gap: 4 }}>
          {t.openSource} <ExternalLink size={12} aria-hidden="true" />
        </a>
      )}
    </>
  );
}

export function VerifiedTag() {
  const { t } = useSettings();
  return <span className="tag tag-ok"><Check aria-hidden="true" />{t.verifiedBadge}</span>;
}

export function ProgressSteps({ steps }: { steps: Step[] }) {
  const { t } = useSettings();
  const shown = steps.length ? steps : [{ id: "queued", status: "active" }];
  return (
    <section className="progress" aria-live="polite" aria-busy="true">
      <h3><Loader2 className="spin-icon" size={16} aria-hidden="true" />{t.thinking}</h3>
      <ol>
        {shown.map((step) => (
          <li key={step.id} className={step.status}>
            <span className="mark" aria-hidden="true">{step.status === "completed" && <Check strokeWidth={3} />}</span>
            {t.steps[step.id] || step.id}
            {step.status === "completed" && step.duration != null && <span className="time">{step.duration.toFixed(1)}s</span>}
          </li>
        ))}
      </ol>
    </section>
  );
}

/** Plays a spoken version of an answer (generated on first press, then cached). */
export function ListenButton({ text, language, autoPlay = false }: { text: string; language: Lang; autoPlay?: boolean }) {
  const { t } = useSettings();
  const [state, setState] = useState<"idle" | "loading" | "playing" | "error">("idle");
  const audio = useRef<HTMLAudioElement | null>(null);
  const url = useRef<string | null>(null);

  useEffect(() => () => {
    audio.current?.pause();
    if (url.current) URL.revokeObjectURL(url.current);
  }, []);

  const play = async () => {
    if (state === "playing") {
      audio.current?.pause();
      setState("idle");
      return;
    }
    try {
      if (!url.current) {
        setState("loading");
        url.current = URL.createObjectURL(await api.tts(text, language));
        audio.current = new Audio(url.current);
        audio.current.onended = () => setState("idle");
      }
      setState("playing");
      await audio.current!.play();
    } catch {
      setState("error");
    }
  };

  const started = useRef(false);
  useEffect(() => {
    if (autoPlay && !started.current && text) {
      started.current = true;
      void play();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoPlay, text]);

  return (
    <>
      <button className="btn btn-quiet btn-sm" onClick={play} disabled={state === "loading"} aria-pressed={state === "playing"}>
        {state === "loading" ? <Loader2 className="spin-icon" aria-hidden="true" /> : state === "playing" ? <Square aria-hidden="true" /> : <Volume2 aria-hidden="true" />}
        {state === "loading" ? t.loadingAudio : state === "playing" ? t.stop : t.listen}
      </button>
      {state === "error" && <span className="small muted" role="status">{errorText(t, "tts_error")}</span>}
    </>
  );
}

export function CopyButton({ text, label }: { text: string; label?: string }) {
  const { t } = useSettings();
  const [done, setDone] = useState(false);
  return (
    <button className="btn btn-quiet btn-sm" onClick={async () => {
      try {
        await navigator.clipboard.writeText(text);
        setDone(true);
        setTimeout(() => setDone(false), 1800);
      } catch {
        /* clipboard blocked */
      }
    }}>
      {done ? <Check aria-hidden="true" /> : <CopyIcon />}
      {done ? t.copied : label || t.copy}
    </button>
  );
}

function CopyIcon() {
  return (
    <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="9" y="9" width="13" height="13" rx="2" /><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
    </svg>
  );
}

export function PageHead({ eyebrow, title, text }: { eyebrow: string; title: string; text: string }) {
  return (
    <div className="page-head">
      <span className="eyebrow">{eyebrow}</span>
      <h1 className="page-title">{title}</h1>
      <p className="lede">{text}</p>
    </div>
  );
}
