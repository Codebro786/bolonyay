import type {
  AskResult, DocumentResult, DraftTemplate, Health, LawSource, Letter, ProvisionBrief, ProvisionDetail, Step,
} from "./types";

/** An API failure with a stable code the UI translates (see i18n `errors`). */
export class ApiError extends Error {
  constructor(public code: string, public status = 0, public field = "", public retryAfter = 0) {
    super(code);
  }
}

async function errorFrom(response: Response): Promise<ApiError> {
  let code = response.status === 429 ? "rate_limited" : response.status >= 500 ? "server" : "failed";
  let field = "";
  try {
    const body = await response.json();
    code = body?.error?.code || code;
    field = body?.error?.field || "";
  } catch {
    /* non-JSON error page */
  }
  return new ApiError(code, response.status, field, Number(response.headers.get("Retry-After") || 0));
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, init);
  } catch {
    throw new ApiError("network");
  }
  if (!response.ok) throw await errorFrom(response);
  return response.json() as Promise<T>;
}

const json = (body: unknown): RequestInit => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  health: () => request<Health>("/api/health"),
  sources: () => request<LawSource[]>("/api/sources"),
  browse: (source: string) => request<{ items: ProvisionBrief[]; total: number }>(`/api/provisions?source=${encodeURIComponent(source)}`),
  search: (q: string) => request<{ items: ProvisionBrief[] }>(`/api/provisions?q=${encodeURIComponent(q)}`),
  provision: (source: string, number: string) =>
    request<ProvisionDetail>(`/api/provisions/${encodeURIComponent(source)}/${encodeURIComponent(number)}`),
  templates: () => request<DraftTemplate[]>("/api/draft/templates"),
  draft: (template: string, language: string, values: Record<string, string>) =>
    request<Letter>("/api/draft", json({ template, language, values })),
  document: (file: File, language: string) => {
    const form = new FormData();
    form.append("file", file);
    form.append("language", language);
    return request<DocumentResult>("/api/document", { method: "POST", body: form });
  },
  transcribe: async (audio: Blob, language: string) => {
    const form = new FormData();
    const ext = audio.type.includes("mp4") ? "m4a" : audio.type.includes("ogg") ? "ogg" : "webm";
    form.append("audio", audio, `recording.${ext}`);
    form.append("language", language);
    return request<{ text: string; language: "en" | "hi" }>("/api/transcribe", { method: "POST", body: form });
  },
  tts: async (text: string, language: string): Promise<Blob> => {
    let response: Response;
    try {
      response = await fetch("/api/tts", json({ text, language }));
    } catch {
      throw new ApiError("network");
    }
    if (!response.ok) throw await errorFrom(response);
    return response.blob();
  },
};

export interface HistoryTurn {
  role: "user" | "assistant";
  content: string;
  missing_facts?: string[];
}

/** POST /api/ask and read its server-sent events (progress..., then result | error). */
export async function ask(
  query: string,
  language: string,
  history: HistoryTurn[],
  onProgress: (steps: Step[]) => void,
  signal?: AbortSignal,
): Promise<AskResult> {
  let response: Response;
  try {
    response = await fetch("/api/ask", { ...json({ query, language, history }), signal });
  } catch (err) {
    if ((err as Error).name === "AbortError") throw new ApiError("aborted");
    throw new ApiError("network");
  }
  if (!response.ok || !response.body) throw await errorFrom(response);

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let cut: number;
    while ((cut = buffer.indexOf("\n\n")) !== -1) {
      const block = buffer.slice(0, cut);
      buffer = buffer.slice(cut + 2);
      let event = "message";
      let data = "";
      for (const line of block.split("\n")) {
        if (line.startsWith("event: ")) event = line.slice(7);
        else if (line.startsWith("data: ")) data += line.slice(6);
      }
      if (!data) continue;
      const payload = JSON.parse(data);
      if (event === "progress") onProgress(payload.steps || []);
      else if (event === "result") return payload as AskResult;
      else if (event === "error") throw new ApiError(payload.code || "failed");
    }
  }
  throw new ApiError("failed");
}
