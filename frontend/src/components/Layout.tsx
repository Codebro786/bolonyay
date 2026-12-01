import { BookOpen, FileText, MessageSquareText, Moon, PenLine, Sun } from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";
import { useSettings } from "../lib/i18n";

export function Seal({ size = 34 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
      <rect width="64" height="64" rx="14" fill="var(--navy)" />
      <circle cx="32" cy="32" r="21" fill="none" stroke="#C9A45C" strokeWidth="2" />
      <path d="M32 17v30M22 24h20M22 24l-5 11h10zM42 24l-5 11h10zM25 47h14" fill="none" stroke="var(--on-navy)"
        strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

const LINKS = [
  { to: "/", key: "ask", icon: MessageSquareText },
  { to: "/document", key: "document", icon: FileText },
  { to: "/draft", key: "draft", icon: PenLine },
  { to: "/browse", key: "browse", icon: BookOpen },
] as const;

export function Layout() {
  const { t, lang, setLang, theme, setTheme } = useSettings();
  return (
    <>
      <a className="skip" href="#main">{t.skip}</a>
      <header className="topbar">
        <div className="wrap topbar-inner">
          <NavLink to="/" className="brand" aria-label="BoloNyay home">
            <Seal />
            <span className="brand-name">
              BoloNyay <span lang="hi" style={{ fontFamily: "var(--serif)" }}>· बोलो न्याय</span>
              <small>{t.tagline}</small>
            </span>
          </NavLink>
          <nav className="nav" aria-label="Main">
            {LINKS.map((link) => (
              <NavLink key={link.to} to={link.to} end={link.to === "/"}>{t.nav[link.key]}</NavLink>
            ))}
            <NavLink to="/about">{t.nav.about}</NavLink>
          </nav>
          <div className="top-actions">
            <button className="btn btn-ghost btn-sm" onClick={() => setLang(lang === "en" ? "hi" : "en")}
              aria-label={t.langToggleLabel} lang={lang === "en" ? "hi" : "en"}>
              {t.langToggle}
            </button>
            <button className="btn btn-quiet icon-btn" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
              aria-label={theme === "dark" ? t.themeLight : t.themeDark} title={theme === "dark" ? t.themeLight : t.themeDark}>
              {theme === "dark" ? <Sun /> : <Moon />}
            </button>
          </div>
        </div>
      </header>

      <main id="main" lang={lang}>
        <Outlet />
      </main>

      <footer className="footer" lang={lang}>
        <div className="wrap footer-inner">
          <div>
            <p>{t.disclaimer}</p>
            <p className="muted small">{t.privacy}</p>
            <p className="small">
              <NavLink to="/about">{t.nav.about}</NavLink> · <a href="https://github.com/Codebro786/bolonyay" target="_blank" rel="noreferrer">GitHub</a>
            </p>
          </div>
          <div className="helplines">
            <div className="helpline"><strong>15100</strong>{lang === "hi" ? "मुफ़्त कानूनी सहायता (NALSA)" : "Free legal aid (NALSA)"}</div>
            <div className="helpline"><strong>112</strong>{lang === "hi" ? "आपात स्थिति" : "Emergency"}</div>
            <div className="helpline"><strong>1930</strong>{lang === "hi" ? "साइबर अपराध" : "Cyber crime"}</div>
          </div>
        </div>
      </footer>

      <nav className="tabbar" aria-label="Main" lang={lang}>
        {LINKS.map(({ to, key, icon: Icon }) => (
          <NavLink key={to} to={to} end={to === "/"}><Icon />{t.navShort[key]}</NavLink>
        ))}
      </nav>
    </>
  );
}
