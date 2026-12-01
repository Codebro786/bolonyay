import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { PageHead } from "../components/common";
import { api } from "../lib/api";
import { useSettings } from "../lib/i18n";
import type { LawSource } from "../lib/types";
import { lawName } from "./Ask";

export function AboutPage() {
  const { t, lang } = useSettings();
  const [laws, setLaws] = useState<LawSource[]>([]);
  useEffect(() => { api.sources().then(setLaws).catch(() => {}); }, []);
  return (
    <div className="wrap" style={{ paddingBottom: 72 }}>
      <PageHead eyebrow={t.about.eyebrow} title={t.about.title} text={t.heroText} />
      <div className="prose">
        <h2>{t.about.how}</h2>
        <ol>{t.about.howSteps.map((s) => <li key={s}>{s}</li>)}</ol>
        <h2>{t.about.laws}</h2>
        <ul>
          {laws.map((l) => (
            <li key={l.id}>
              <Link to={`/browse/${l.id}`}>{lawName(l.id, lang, l.title)}</Link>{" "}
              <span className="muted small">· {l.edition} · <a href={l.official_url} target="_blank" rel="noreferrer">{l.publisher}</a></span>
            </li>
          ))}
        </ul>
        <h2>{t.about.limits}</h2>
        <ul>{t.about.limitsList.map((s) => <li key={s}>{s}</li>)}</ul>
        <p className="muted" style={{ marginTop: 32 }}>
          {t.about.project} <a href="https://github.com/Codebro786/bolonyay" target="_blank" rel="noreferrer">github.com/Codebro786/bolonyay</a>
        </p>
      </div>
    </div>
  );
}
