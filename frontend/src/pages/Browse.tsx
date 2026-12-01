import { ArrowLeft, ExternalLink, Search } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { CopyButton, ErrorNotice, PageHead } from "../components/common";
import { api } from "../lib/api";
import { useSettings } from "../lib/i18n";
import type { LawSource, ProvisionBrief, ProvisionDetail } from "../lib/types";
import { lawName } from "./Ask";

function useDebounced<T>(value: T, ms: number) {
  const [v, setV] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setV(value), ms);
    return () => clearTimeout(id);
  }, [value, ms]);
  return v;
}

function label(p: { unit: string; number: string; abbreviation: string; source_id: string }) {
  return p.source_id === "coi" ? `${p.unit} ${p.number}` : `${p.abbreviation} ${p.unit === "Section" ? "s." : p.unit} ${p.number}`;
}

export function BrowsePage() {
  const { t, lang } = useSettings();
  const { source = "coi", number } = useParams();
  const navigate = useNavigate();
  const [laws, setLaws] = useState<LawSource[]>([]);
  const [items, setItems] = useState<ProvisionBrief[]>([]);
  const [filter, setFilter] = useState("");
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<ProvisionBrief[] | null>(null);
  const [detail, setDetail] = useState<ProvisionDetail | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(false);
  const q = useDebounced(query.trim(), 350);

  useEffect(() => { api.sources().then(setLaws).catch(setError); }, []);
  useEffect(() => {
    setLoading(true);
    setFilter("");
    api.browse(source).then((r) => { setItems(r.items); setError(null); }).catch(setError).finally(() => setLoading(false));
  }, [source]);
  useEffect(() => {
    if (!number) { setDetail(null); return; }
    api.provision(source, number).then((d) => { setDetail(d); setError(null); window.scrollTo({ top: 0 }); }).catch(setError);
  }, [source, number]);
  useEffect(() => {
    if (q.length < 3) { setResults(null); return; }
    let live = true;
    api.search(q).then((r) => live && setResults(r.items)).catch(() => live && setResults([]));
    return () => { live = false; };
  }, [q]);

  const law = laws.find((l) => l.id === source);
  const groups = useMemo(() => {
    const f = filter.trim().toLowerCase();
    const shown = f ? items.filter((p) => p.number.toLowerCase() === f || p.number.toLowerCase().startsWith(f) || p.heading.toLowerCase().includes(f)) : items;
    const out: { part: string; items: ProvisionBrief[] }[] = [];
    for (const p of shown) {
      const part = p.part || "";
      if (!out.length || out[out.length - 1].part !== part) out.push({ part, items: [] });
      out[out.length - 1].items.push(p);
    }
    return out;
  }, [items, filter]);

  return (
    <div className="wrap">
      <PageHead eyebrow={t.browse.eyebrow} title={t.browse.title} text={t.browse.text} />
      <div className="browse">
        <nav className="law-list no-print" aria-label={t.browse.eyebrow}>
          {laws.map((l) => (
            <button key={l.id} className="law-item" aria-pressed={l.id === source} onClick={() => navigate(`/browse/${l.id}`)}>
              <span className="law-abbr">{l.abbreviation}</span>
              <strong>{lawName(l.id, lang, l.short_name)}</strong>
              <small>{l.provisions} {t.browse.provisions}</small>
            </button>
          ))}
        </nav>

        <div style={{ display: "grid", gap: 16, minWidth: 0 }}>
          <div className="search no-print">
            <Search aria-hidden="true" />
            <label htmlFor="law-search" className="sr-only">{t.browse.search}</label>
            <input id="law-search" className="input" type="search" placeholder={t.browse.search} value={query} onChange={(e) => setQuery(e.target.value)} />
          </div>
          {error != null && <ErrorNotice error={error} />}

          {results && (
            <section className="plist" aria-label={t.browse.results}>
              <div className="pgroup">{t.browse.results}</div>
              {results.length === 0 && <p className="muted" style={{ padding: "14px 18px", margin: 0 }}>{t.browse.noResults}</p>}
              {results.map((p) => (
                <Link key={p.key} to={`/browse/${p.source_id}/${p.number}`} className="pitem" onClick={() => setQuery("")}>
                  <span className="num">{label(p)}</span>
                  <span className="head" lang="en">{p.heading}</span>
                </Link>
              ))}
            </section>
          )}

          {!results && detail && (
            <article className="detail">
              <Link to={`/browse/${source}`} className="btn btn-quiet btn-sm no-print" style={{ marginLeft: -10 }}><ArrowLeft aria-hidden="true" />{t.browse.back}</Link>
              <div className="eyebrow" style={{ marginTop: 14 }}>{detail.source_title}</div>
              <h2 lang="en"><span className="cite" style={{ fontSize: 15, verticalAlign: "middle", marginRight: 10 }}>{label(detail)}</span>{detail.heading}</h2>
              <p className="small muted" lang="en">{detail.part}</p>
              <p className="statute" lang="en">{detail.text}</p>
              <div className="row small muted" style={{ marginTop: 22, paddingTop: 14, borderTop: "1px solid var(--rule)" }}>
                <span>{t.browse.edition}: {detail.edition} · {t.page} {detail.page_start}{detail.page_end !== detail.page_start ? `–${detail.page_end}` : ""}</span>
                <span className="spacer" />
                <CopyButton text={`${detail.citation} — ${detail.heading}\n\n${detail.text}`} />
                <a className="btn btn-quiet btn-sm" href={detail.official_url} target="_blank" rel="noreferrer">{t.openSource}<ExternalLink aria-hidden="true" /></a>
              </div>
            </article>
          )}

          {!results && !detail && (
            <section className="plist" aria-label={law?.title || source} aria-busy={loading}>
              <div className="pgroup row" style={{ gap: 12 }}>
                <span style={{ flex: 1 }}>{law ? `${law.title} · ${law.edition}` : ""}</span>
                <label htmlFor="filter" className="sr-only">{t.browse.filter}</label>
                <input id="filter" className="input" style={{ minHeight: 34, maxWidth: 220, fontSize: 14, padding: "6px 10px" }}
                  placeholder={t.browse.filter} value={filter} onChange={(e) => setFilter(e.target.value)} />
              </div>
              {groups.map((g, gi) => (
                <div key={gi}>
                  {g.part && <div className="pgroup" style={{ background: "var(--surface)", color: "var(--muted)", fontWeight: 500 }} lang="en">{g.part}</div>}
                  {g.items.map((p) => (
                    <Link key={p.key} to={`/browse/${p.source_id}/${p.number}`} className={`pitem${p.status === "omitted" ? " omitted" : ""}`}>
                      <span className="num">{label(p)}</span>
                      <span className="head" lang="en">{p.heading}{p.status === "omitted" && <span className="tag" style={{ marginLeft: 8, textDecoration: "none" }}>{t.browse.omitted}</span>}</span>
                    </Link>
                  ))}
                </div>
              ))}
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
