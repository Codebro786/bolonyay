import { BookOpen, FileText, MessageSquareText, Moon, PenLine, Sun } from "lucide-react";
import { motion } from "motion/react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import { SPRING } from "../lib/motion";
import { useSettings } from "../lib/i18n";
import { Segmented } from "./Segmented";

export function Seal({ size = 34 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
      <rect width="64" height="64" rx="15" fill="var(--text)" />
      <path d="M32 16v31M21 23h22M21 23l-5.5 12h11zM43 23l-5.5 12h11zM24 47h16" fill="none" stroke="var(--canvas)"
        strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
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
  const { pathname } = useLocation();
  const active = (to: string) => (to === "/" ? pathname === "/" : pathname.startsWith(to));
  return (
    <>
      <a className="skip" href="#main">{t.skip}</a>
      <header className="topbar">
        <div className="topbar-inner glass">
          <NavLink to="/" className="brand" aria-label="BoloNyay home">
            <Seal />
            <span className="brand-name">
              BoloNyay <span lang="hi" style={{ fontFamily: "var(--serif)" }}>· बोलो न्याय</span>
              <small>{t.tagline}</small>
            </span>
          </NavLink>
          <nav className="nav" aria-label="Main">
            {[...LINKS.map((l) => ({ to: l.to, label: t.nav[l.key] })), { to: "/about", label: t.nav.about }].map((link) => (
              <NavLink key={link.to} to={link.to} end={link.to === "/"}>
                {active(link.to) && <motion.span layoutId="nav-indicator" className="nav-indicator" transition={SPRING} />}
                {link.label}
              </NavLink>
            ))}
          </nav>
          <div className="top-actions">
            <Segmented value={lang} onChange={setLang} label={t.langToggleLabel}
              options={[{ value: "en", label: "EN" }, { value: "hi", label: "हिं", lang: "hi" }]} />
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

      <nav className="tabbar glass" aria-label="Main" lang={lang}>
        {LINKS.map(({ to, key, icon: Icon }) => (
          <NavLink key={to} to={to} end={to === "/"}>
            {active(to) && <motion.span layoutId="tab-indicator" className="nav-indicator" transition={SPRING} />}
            <Icon />{t.navShort[key]}
          </NavLink>
        ))}
      </nav>
    </>
  );
}
