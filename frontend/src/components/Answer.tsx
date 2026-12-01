import { AlertTriangle, Printer, Scale, Share2 } from "lucide-react";
import { useSettings } from "../lib/i18n";
import { STRINGS } from "../lib/i18n";
import type { AskResult } from "../lib/types";
import { CopyButton, ListenButton, Notice, ProvisionCard, SourceMeta, VerifiedTag } from "./common";

function List({ items, ordered = false }: { items: string[]; ordered?: boolean }) {
  if (ordered) return <ol className="steps">{items.map((x, i) => <li key={i}><span>{x}</span></li>)}</ol>;
  return <ul>{items.map((x, i) => <li key={i}>{x}</li>)}</ul>;
}

function Section({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <section className="memo-section">
      <h3 className="memo-label">{label}</h3>
      {children}
    </section>
  );
}

export function answerText(result: AskResult): string {
  const a = result.analysis;
  if (!a) return result.message || "";
  const h = STRINGS[result.language].headings;
  const parts = [a.summary];
  const add = (title: string, items: string[]) => items.length && parts.push(`${title}\n${items.map((x) => `- ${x}`).join("\n")}`);
  add(h.facts, a.facts);
  add(h.issues, a.issues);
  if (a.applicable.length) parts.push(`${h.applicable}\n${a.applicable.map((p) => `- ${p.citation} — ${p.heading}${p.why ? `: ${p.why}` : ""}`).join("\n")}`);
  add(h.next, a.next_steps);
  add(h.missing, a.missing_facts);
  add(h.outcomes, a.possible_outcomes);
  parts.push(STRINGS[result.language].disclaimer);
  return parts.filter(Boolean).join("\n\n");
}

export function AnswerMemo({ result, onFollowUp, autoSpeak, onRetry }: {
  result: AskResult;
  onFollowUp: (question: string) => void;
  autoSpeak?: boolean;
  onRetry?: () => void;
}) {
  const { t: ui } = useSettings();
  const t = STRINGS[result.language];   // the answer keeps its own language
  const a = result.analysis;

  if (!a) {
    return (
      <div className="plain-answer" lang={result.language}>
        <p>{result.message}</p>
      </div>
    );
  }

  const sources = new Map(result.sources.map((s) => [s.citation, s]));
  const share = async () => {
    const text = answerText(result);
    try {
      if (navigator.share) await navigator.share({ title: "BoloNyay", text });
      else await navigator.clipboard.writeText(text);
    } catch {
      /* cancelled */
    }
  };

  return (
    <article className="memo" lang={result.language} aria-label={t.headings.summary}>
      <header className="memo-head">
        <span className="memo-mark"><Scale size={16} aria-hidden="true" />BoloNyay</span>
        {a.generated && a.applicable.length > 0 && <VerifiedTag />}
      </header>
      <div className="memo-body">
        {!a.generated && (
          <div style={{ marginBottom: 16 }}>
            <Notice tone="warn" action={onRetry && <button className="btn btn-ghost btn-sm" onClick={onRetry}>{ui.retry}</button>}>
              <p>{t.busyNotice}</p>
            </Notice>
          </div>
        )}
        {a.summary && a.generated && <p className="memo-summary">{a.summary}</p>}

        {a.missing_facts.length > 0 && (
          <Section label={t.headings.missing}>
            <div className="followups">
              {a.missing_facts.map((q, i) => (
                <div className="followup" key={i}>
                  <span>{q}</span>
                  <button className="btn btn-ghost btn-sm no-print" onClick={() => onFollowUp(q)}>{t.answerFollowUp}</button>
                </div>
              ))}
            </div>
          </Section>
        )}

        {(a.facts.length > 0 || a.issues.length > 0) && (
          <section className="memo-section two-col">
            {a.facts.length > 0 && <div><h3 className="memo-label">{t.headings.facts}</h3><List items={a.facts} /></div>}
            {a.issues.length > 0 && <div><h3 className="memo-label">{t.headings.issues}</h3><List items={a.issues} /></div>}
          </section>
        )}

        {a.applicable.length > 0 && (
          <Section label={t.headings.applicable}>
            {a.applicable.map((p) => {
              const source = sources.get(p.citation);
              return (
                <ProvisionCard key={p.citation} citation={p.citation} label={p.label} heading={p.heading} why={p.why}
                  text={p.official_text} meta={source && <SourceMeta source={source} />} />
              );
            })}
          </Section>
        )}

        {a.next_steps.length > 0 && <Section label={t.headings.next}><List items={a.next_steps} ordered /></Section>}

        {(a.possible_outcomes.length > 0 || a.assumptions.length > 0) && (
          <section className="memo-section two-col">
            {a.possible_outcomes.length > 0 && <div><h3 className="memo-label">{t.headings.outcomes}</h3><List items={a.possible_outcomes} /></div>}
            {a.assumptions.length > 0 && <div><h3 className="memo-label">{t.headings.assumptions}</h3><List items={a.assumptions} /></div>}
          </section>
        )}

        {a.related.length > 0 && (
          <Section label={t.headings.related}>
            <ul>
              {a.related.map((r, i) => (
                <li key={i}>
                  {r.verified ? <><span className="cite">{r.label}</span> <span lang="en">{r.heading}</span></>
                    : <>{r.label} <span className="muted">({t.headings.unverified})</span></>}
                </li>
              ))}
            </ul>
          </Section>
        )}

        {a.not_covered.length > 0 && (
          <Section label={t.headings.notCovered}>
            <Notice tone="info"><List items={a.not_covered} /></Notice>
          </Section>
        )}

        {a.unverified_citations.length > 0 && (
          <Section label={t.headings.unverified}>
            <p className="row small" style={{ color: "var(--warn)", margin: 0 }}>
              <AlertTriangle size={15} aria-hidden="true" />{a.unverified_citations.join(", ")}
            </p>
          </Section>
        )}
      </div>
      <p className="memo-foot">{t.disclaimer}</p>
      <div className="memo-actions">
        {result.speech && <ListenButton text={result.speech} language={result.language} autoPlay={autoSpeak} />}
        <CopyButton text={answerText(result)} label={ui.copy} />
        <button className="btn btn-quiet btn-sm" onClick={() => window.print()}><Printer aria-hidden="true" />{ui.print}</button>
        <button className="btn btn-quiet btn-sm" onClick={share}><Share2 aria-hidden="true" />{ui.share}</button>
      </div>
    </article>
  );
}
