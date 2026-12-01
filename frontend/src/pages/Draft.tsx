import { Building2, FileSignature, Pencil, Printer, ShieldAlert, ShoppingBag } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { CopyButton, ErrorNotice, Notice, PageHead, ProvisionCard, SourceMeta } from "../components/common";
import { api, ApiError } from "../lib/api";
import { STRINGS, useSettings } from "../lib/i18n";
import type { DraftTemplate, Lang, Letter } from "../lib/types";

const ICONS: Record<string, typeof ShieldAlert> = {
  police_complaint: ShieldAlert, rti_application: Building2, consumer_complaint: ShoppingBag,
};

function letterText(letter: Letter): string {
  const t = STRINGS[letter.language].draft;
  return [
    letter.place_date,
    `${t.to}\n${letter.to}`,
    `${t.subject}: ${letter.subject}`,
    letter.salutation,
    ...letter.body,
    `${letter.closing}\n\n${letter.sender.join("\n")}`,
    letter.enclosures.length ? `${t.enclosures}:\n${letter.enclosures.map((e, i) => `${i + 1}. ${e}`).join("\n")}` : "",
  ].filter(Boolean).join("\n\n");
}

export function DraftPage() {
  const { t, lang } = useSettings();
  const [templates, setTemplates] = useState<DraftTemplate[]>([]);
  const [loadError, setLoadError] = useState<unknown>(null);
  const [chosen, setChosen] = useState<string>("");
  const [values, setValues] = useState<Record<string, string>>({});
  const [letterLang, setLetterLang] = useState<Lang>(lang);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [fieldError, setFieldError] = useState<{ field: string; code: string } | null>(null);
  const [letter, setLetter] = useState<Letter | null>(null);

  useEffect(() => {
    api.templates().then(setTemplates).catch(setLoadError);
  }, []);

  const template = useMemo(() => templates.find((x) => x.id === chosen), [templates, chosen]);

  const write = async () => {
    if (!template) return;
    const missing = template.fields.find((f) => f.required && !(values[f.key] || "").trim());
    if (missing) {
      setFieldError({ field: missing.key, code: "missing" });
      document.getElementById(`f-${missing.key}`)?.focus();
      return;
    }
    setFieldError(null);
    setError(null);
    setBusy(true);
    try {
      const result = await api.draft(template.id, letterLang, values);
      setLetter(result);
      requestAnimationFrame(() => document.getElementById("letter")?.scrollIntoView({ behavior: "smooth" }));
    } catch (err) {
      if (err instanceof ApiError && err.field) {
        setFieldError({ field: err.field, code: err.code });
        document.getElementById(`f-${err.field}`)?.focus();
      } else setError(err);
    } finally {
      setBusy(false);
    }
  };

  const L = letter ? STRINGS[letter.language].draft : t.draft;

  return (
    <div className="wrap">
      <PageHead eyebrow={t.draft.eyebrow} title={t.draft.title} text={t.draft.text} />
      <div className="tool">
        {loadError != null && <ErrorNotice error={loadError} onRetry={() => { setLoadError(null); api.templates().then(setTemplates).catch(setLoadError); }} />}

        {!letter && (
          <>
            <section aria-labelledby="choose" className="no-print">
              <h2 id="choose" className="side-title" style={{ marginBottom: 12 }}>{t.draft.choose}</h2>
              <div className="templates">
                {templates.map((tpl) => {
                  const Icon = ICONS[tpl.id] || FileSignature;
                  return (
                    <button key={tpl.id} className="template" aria-pressed={chosen === tpl.id} onClick={() => { setChosen(tpl.id); setFieldError(null); }}>
                      <Icon aria-hidden="true" />
                      <strong>{lang === "hi" ? tpl.title_hi : tpl.title_en}</strong>
                      <span>{lang === "hi" ? tpl.description_hi : tpl.description_en}</span>
                      <span className="cite">{tpl.anchors.join(" · ")}</span>
                    </button>
                  );
                })}
              </div>
            </section>

            {template && (
              <section className="panel no-print" aria-labelledby="details">
                <div className="row" style={{ marginBottom: 18 }}>
                  <h2 id="details" style={{ fontSize: 22 }}>{t.draft.details}</h2>
                  <span className="spacer" />
                  <span className="small">{t.draft.language}</span>
                  <div className="seg" role="group" aria-label={t.draft.language}>
                    <button aria-pressed={letterLang === "en"} onClick={() => setLetterLang("en")}>English</button>
                    <button aria-pressed={letterLang === "hi"} onClick={() => setLetterLang("hi")} lang="hi">हिन्दी</button>
                  </div>
                </div>
                <form className="form" onSubmit={(e) => { e.preventDefault(); void write(); }} noValidate>
                  {template.fields.map((f) => {
                    const label = lang === "hi" ? f.label_hi : f.label_en;
                    const placeholder = lang === "hi" ? f.placeholder_hi : f.placeholder_en;
                    const invalid = fieldError?.field === f.key;
                    const common = {
                      id: `f-${f.key}`, className: `input${f.kind === "longtext" ? " long" : ""}`, value: values[f.key] || "",
                      placeholder, "aria-invalid": invalid || undefined, "aria-describedby": invalid ? `e-${f.key}` : undefined,
                      onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
                        setValues((v) => ({ ...v, [f.key]: e.target.value })),
                    };
                    const wide = f.kind === "longtext" || f.kind === "textarea";
                    return (
                      <div key={f.key} className={`field${wide ? " full" : ""}`}>
                        <label htmlFor={`f-${f.key}`}>{label}{!f.required && <span className="opt"> ({t.draft.optional})</span>}</label>
                        {f.kind === "longtext" || f.kind === "textarea" ? <textarea {...common} />
                          : f.kind === "yesno" ? (
                            <select {...common}>
                              <option value="">—</option>
                              <option value="Yes">{t.draft.yes}</option>
                              <option value="No">{t.draft.no}</option>
                            </select>
                          ) : <input {...common} type={f.kind === "date" ? "date" : f.key === "phone" ? "tel" : f.key === "email" ? "email" : "text"} />}
                        {invalid && <span id={`e-${f.key}`} className="field-error">{t.errors[fieldError!.code] || t.errors.missing}</span>}
                      </div>
                    );
                  })}
                  <div className="field full row">
                    <span className="spacer" />
                    <button className="btn btn-primary" type="submit" disabled={busy}>
                      {busy ? <><span className="spinner" aria-hidden="true" />{t.draft.working}</> : <><FileSignature aria-hidden="true" />{t.draft.write}</>}
                    </button>
                  </div>
                </form>
                {error != null && <div style={{ marginTop: 14 }}><ErrorNotice error={error} onRetry={write} /></div>}
              </section>
            )}
          </>
        )}

        {letter && (
          <section className="letter-wrap" id="letter" aria-label={letter.title}>
            <div className="row no-print">
              <button className="btn btn-ghost btn-sm" onClick={() => setLetter(null)}><Pencil aria-hidden="true" />{t.draft.edit}</button>
              <span className="spacer" />
              <CopyButton text={letterText(letter)} label={t.draft.copy} />
              <button className="btn btn-primary btn-sm" onClick={() => window.print()}><Printer aria-hidden="true" />{t.draft.print}</button>
            </div>
            <div className="no-print"><Notice tone="warn"><p>{L.checkBefore}</p></Notice></div>
            <div className="letter" lang={letter.language}>
              <p className="l-date">{letter.place_date}</p>
              <p className="l-to">{!/^(Before|.*समक्ष)/.test(letter.to.split("\n")[0]) && <><strong>{L.to}</strong>{"\n"}</>}{letter.to}</p>
              <p className="l-subject">{L.subject}: {letter.subject}</p>
              <p>{letter.salutation}</p>
              {letter.body.map((para, i) => <p key={i}>{para}</p>)}
              <p className="l-sign">{letter.closing}</p>
              <p className="l-sender">{"\n\n"}{letter.sender.join("\n")}</p>
              {letter.enclosures.length > 0 && (
                <div className="l-encl">
                  <strong>{L.enclosures}:</strong>
                  <ol>{letter.enclosures.map((e, i) => <li key={i}>{e}</li>)}</ol>
                </div>
              )}
            </div>
            <div className="panel no-print" lang={letter.language}>
              <h3 className="memo-label">{L.lawCited}</h3>
              {letter.provisions.map((p) => (
                <ProvisionCard key={p.key} citation={p.citation} label={p.label} heading={p.heading} text={p.content}
                  meta={<SourceMeta source={{ ...p, via: "" }} />} />
              ))}
            </div>
          </section>
        )}
      </div>
    </div>
  );
}
