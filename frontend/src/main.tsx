import { StrictMode, useCallback, useEffect, useMemo, useState } from "react";
import { MotionConfig } from "motion/react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { SettingsContext, STRINGS } from "./lib/i18n";
import type { Lang } from "./lib/types";
import { AboutPage } from "./pages/About";
import { AskPage } from "./pages/Ask";
import { BrowsePage } from "./pages/Browse";
import { DocumentPage } from "./pages/Document";
import { DraftPage } from "./pages/Draft";
import "./styles.css";

function read(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}
function write(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* private mode */
  }
}

function initialLang(): Lang {
  const saved = read("bn-lang");
  if (saved === "en" || saved === "hi") return saved;
  return navigator.language?.toLowerCase().startsWith("hi") ? "hi" : "en";
}

function initialTheme(): "light" | "dark" {
  const saved = read("bn-theme");
  if (saved === "light" || saved === "dark") return saved;
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function App() {
  const [lang, setLangState] = useState<Lang>(initialLang);
  const [theme, setThemeState] = useState<"light" | "dark">(initialTheme);

  const setLang = useCallback((value: Lang) => {
    setLangState(value);
    write("bn-lang", value);
  }, []);
  const setTheme = useCallback((value: "light" | "dark") => {
    setThemeState(value);
    write("bn-theme", value);
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);
  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  const settings = useMemo(() => ({ lang, setLang, theme, setTheme, t: STRINGS[lang] }), [lang, setLang, theme, setTheme]);

  return (
    <SettingsContext.Provider value={settings}>
      <MotionConfig reducedMotion="user">
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<AskPage />} />
            <Route path="document" element={<DocumentPage />} />
            <Route path="draft" element={<DraftPage />} />
            <Route path="browse" element={<BrowsePage />} />
            <Route path="browse/:source" element={<BrowsePage />} />
            <Route path="browse/:source/:number" element={<BrowsePage />} />
            <Route path="about" element={<AboutPage />} />
            <Route path="*" element={<AskPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
      </MotionConfig>
    </SettingsContext.Provider>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
