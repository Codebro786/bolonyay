export type Lang = "en" | "hi";

export interface AppliedProvision {
  source_id: number;
  citation: string;
  label: string;
  heading: string;
  why: string;
  official_text: string;
}

export interface RelatedProvision {
  label: string;
  citation: string;
  heading: string;
  verified: boolean;
}

export interface Analysis {
  language: string;
  summary: string;
  facts: string[];
  assumptions: string[];
  issues: string[];
  applicable: AppliedProvision[];
  missing_facts: string[];
  next_steps: string[];
  possible_outcomes: string[];
  related: RelatedProvision[];
  not_covered: string[];
  unverified_citations: string[];
  generated: boolean;
  structured: boolean;
}

export interface SourceRef {
  id: number;
  citation: string;
  label: string;
  heading: string;
  content: string;
  source: string;
  edition: string;
  page: number;
  page_end: number;
  part: string;
  status: string;
  official_url: string;
  via: string;
  key: string;
  why?: string;
  cited_in_document?: boolean;
}

export interface AskResult {
  language: Lang;
  kind: "analysis" | "message" | "out_of_scope";
  message: string | null;
  analysis: Analysis | null;
  sources: SourceRef[];
  speech: string;
}

export interface Step {
  id: string;
  status: "pending" | "active" | "completed" | "error" | string;
  duration?: number | null;
}

export interface LawSource {
  id: string;
  title: string;
  short_name: string;
  abbreviation: string;
  unit: string;
  edition: string;
  official_url: string;
  publisher: string;
  provisions: number;
}

export interface ProvisionBrief {
  key: string;
  source_id: string;
  abbreviation: string;
  unit: string;
  number: string;
  heading: string;
  part: string;
  status: string;
  via: string;
}

export interface ProvisionDetail extends ProvisionBrief {
  citation: string;
  text: string;
  page_start: number;
  page_end: number;
  edition: string;
  official_url: string;
  source_title: string;
}

export interface DocumentResult {
  language: Lang;
  document_type: string;
  summary: string;
  key_points: string[];
  dates_and_deadlines: string[];
  parties: string[];
  what_to_do: string[];
  questions_to_ask_lawyer: string[];
  provisions: SourceRef[];
  unverified_citations: string[];
  old_codes: { old: string; replaced_by: string }[];
  pages: number;
  truncated: boolean;
}

export interface TemplateField {
  key: string;
  label_en: string;
  label_hi: string;
  kind: "text" | "textarea" | "longtext" | "date" | "yesno";
  required: boolean;
  placeholder_en: string;
  placeholder_hi: string;
}

export interface DraftTemplate {
  id: string;
  title_en: string;
  title_hi: string;
  description_en: string;
  description_hi: string;
  fields: TemplateField[];
  anchors: string[];
}

export interface Letter {
  template: string;
  language: Lang;
  title: string;
  to: string;
  subject: string;
  salutation: string;
  body: string[];
  closing: string;
  sender: string[];
  place_date: string;
  enclosures: string[];
  provisions: SourceRef[];
}

export interface Health {
  status: "ready" | "starting" | "error";
  llm: boolean;
  voice: boolean;
  provisions: number;
}
