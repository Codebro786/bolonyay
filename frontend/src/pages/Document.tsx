import { CalendarClock, FileText, Printer, ShieldCheck, Upload } from "lucide-react";
import { useRef, useState } from "react";
import { CopyButton, ErrorNotice, Notice, PageHead, ProvisionCard, SourceMeta } from "../components/common";
import { api, ApiError } from "../lib/api";
import { STRINGS, useSettings } from "../lib/i18n";
import type { DocumentResult, Lang } from "../lib/types";

const MAX_BYTES = 8 * 1024 * 1024;

function bytes(n: number) {
  return n > 1024 * 1024 ? `${(n / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1024))} KB`;
}

function Block({ label, items, icon }: { label: string; items: string[]; icon?: React.ReactNode }) {
  if (!items.length) return null;
  return (
    <section className="memo-section">
      <h3 className="memo-label row" style={{ gap: 8 }}>{icon}{label}</h3>
      <ul>{items.map((x, i) => <li key={i}>{x}</li>)}</ul>
    </section>
  );
}

function plain(result: DocumentResult): string {
  const d = STRINGS[result.language].doc;
  const list = (title: string, items: string[]) => (items.length ? `${title}\n${items.map((x) => `- ${x}`).join("\n")}` : "");
  return [
    `${d.type}: ${result.document_type}`, result.summary, list(d.keyPoints, result.key_points),
    list(d.dates, result.dates_and_deadlines), list(d.todo, result.what_to_do), list(d.ask, result.questions_to_ask_lawyer),
  ].filter(Boolean).join("\n\n");
}

export function DocumentPage() {
  const { t, lang } = useSettings();
  const [file, setFile] = useState<File | null>(null);
  const [answerLang, setAnswerLang] = useState<Lang>(lang);
  const [over, setOver] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [result, setResult] = useState<DocumentResult | null>(null);
  const input = useRef<HTMLInputElement>(null);

  const pick = (f: File | undefined | null) => {
    setError(null);
    setResult(null);
    if (!f) return;
    if (f.size > MAX_BYTES) {
      setFile(null);
      setError(new ApiError("too_large"));
      return;
    }
    setFile(f);
  };

  const explain = async () => {
    if (!file) return;
    setBusy(true);
    setError(null);
    try {
      setResult(await api.document(file, answerLang));
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  const d = result ? STRINGS[result.language].doc : t.doc;

  return (
    <div className="wrap">
      <PageHead eyebrow={t.doc.eyebrow} title={t.doc.title} text={t.doc.text} />
      <div className="tool">
        <div className="panel no-print" style={{ display: "grid", gap: 18 }}>
          {!file ? (
            <div
              className={`drop${over ? " over" : ""}`}
              role="button"
              tabIndex={0}
              onClick={() => input.current?.click()}
              onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && input.current?.click()}
              onDragOver={(e) => { e.preventDefault(); setOver(true); }}
              onDragLeave={() => setOver(false)}
              onDrop={(e) => { e.preventDefault(); setOver(false); pick(e.dataTransfer.files?.[0]); }}
            >
              <Upload aria-hidden="true" />
              <strong>{t.doc.drop}</strong>
              <small>{t.doc.hint}</small>
              <span className="btn btn-ghost btn-sm" style={{ marginTop: 6 }}>{t.doc.choose}</span>
            </div>
          ) : (
            <div className="file-row">
              <FileText aria-hidden="true" />
              <div style={{ flex: 1, minWidth: 0 }}>
                <div className="name">{file.name}</div>
                <div className="size">{bytes(file.size)}</div>
              </div>
              <button className="btn btn-quiet btn-sm" onClick={() => { setFile(null); setResult(null); input.current?.click(); }}>{t.doc.replace}</button>
            </div>
          )}
          <input ref={input} type="file" accept=".pdf,.txt,application/pdf,text/plain" hidden onChange={(e) => { pick(e.target.files?.[0]); e.target.value = ""; }} />

          <div className="row">
            <span className="small">{t.doc.language}</span>
            <div className="seg" role="group" aria-label={t.doc.language}>
              <button aria-pressed={answerLang === "en"} onClick={() => setAnswerLang("en")}>English</button>
              <button aria-pressed={answerLang === "hi"} onClick={() => setAnswerLang("hi")} lang="hi">हिन्दी</button>
            </div>
            <span className="spacer" />
            <button className="btn btn-primary" onClick={explain} disabled={!file || busy}>
              {busy ? <><span className="spinner" aria-hidden="true" />{t.doc.working}</> : t.doc.explain}
            </button>
          </div>
          <p className="small muted row" style={{ gap: 6, margin: 0 }}><ShieldCheck size={15} aria-hidden="true" />{t.doc.private}</p>
          {error != null && <ErrorNotice error={error} onRetry={file && !(error instanceof ApiError && error.code === "too_large") ? explain : undefined} />}
        </div>

        {result && (
          <article className="memo" lang={result.language}>
            <header className="memo-head">
              <span className="memo-mark"><FileText size={16} aria-hidden="true" />{d.type}: {result.document_type}</span>
              <span className="small muted">{file?.name}</span>
            </header>
            <div className="memo-body">
              <h2 className="memo-label">{d.summary}</h2>
              <p className="memo-summary">{result.summary}</p>
              {result.truncated && <Notice tone="info"><p>{d.truncated}</p></Notice>}
              {result.old_codes.length > 0 && (
                <div style={{ margin: "14px 0" }}>
                  <Notice tone="warn">
                    <p><strong>{d.oldCodes}</strong></p>
                    {result.old_codes.map((c) => <p key={c.old}>{d.oldCodesText(c.old, c.replaced_by)}</p>)}
                  </Notice>
                </div>
              )}
              <Block label={d.dates} items={result.dates_and_deadlines} icon={<CalendarClock size={15} aria-hidden="true" />} />
              <Block label={d.keyPoints} items={result.key_points} />
              <Block label={d.parties} items={result.parties} />
              {result.what_to_do.length > 0 && (
                <section className="memo-section">
                  <h3 className="memo-label">{d.todo}</h3>
                  <ol className="steps">{result.what_to_do.map((x, i) => <li key={i}><span>{x}</span></li>)}</ol>
                </section>
              )}
              <Block label={d.ask} items={result.questions_to_ask_lawyer} />
              {result.provisions.length > 0 && (
                <section className="memo-section">
                  <h3 className="memo-label">{d.provisions}</h3>
                  {result.provisions.map((p) => (
                    <ProvisionCard key={p.key} citation={p.citation} label={p.label} heading={p.heading} why={p.why}
                      text={p.content} meta={<SourceMeta source={{ ...p, via: "" }} />}
                      badges={<span className={`tag${p.cited_in_document ? " tag-ok" : ""}`}>{p.cited_in_document ? d.citedHere : d.related}</span>} />
                  ))}
                </section>
              )}
              {result.unverified_citations.length > 0 && (
                <p className="small" style={{ color: "var(--warn)" }}>{d.unverified} {result.unverified_citations.join(", ")}</p>
              )}
            </div>
            <p className="memo-foot">{STRINGS[result.language].disclaimer}</p>
            <div className="memo-actions">
              <CopyButton text={plain(result)} label={t.copy} />
              <button className="btn btn-quiet btn-sm" onClick={() => window.print()}><Printer aria-hidden="true" />{t.print}</button>
            </div>
          </article>
        )}
      </div>
    </div>
  );
}
