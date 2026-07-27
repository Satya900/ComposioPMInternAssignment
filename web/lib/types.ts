export type Verdict = "green" | "yellow" | "red";

export interface Evidence {
  field: string;
  url: string;
  quote?: string;
}

export interface VerificationCheck {
  field: string;
  status: "supported" | "contradicted" | "not_found";
  corrected_value?: unknown;
  reason?: string;
  best_url?: string;
}

export interface AppRecord {
  id: number;
  name: string;
  category: string;
  hint: string;
  one_liner: string;
  auth_methods: string[];
  access_model: string;
  api_type: string;
  api_breadth: string;
  has_official_mcp: boolean | null;
  has_webhooks: boolean | null;
  verdict: Verdict | "";
  main_blocker: string;
  evidence: Evidence[];
  confidence: number;
  notes: string;
  needs_human: boolean;
  errors: string[];
  sources_fetched?: string[];
  verification?: {
    checked: boolean;
    pages_refetched: number;
    checks: VerificationCheck[];
  };
  composio_status?: {
    in_catalog: boolean;
    slug: string;
    n_tools: number | null;
    source: string;
  };
}

export interface Correction {
  app_id: number;
  app: string;
  field: string;
  pass1_value: unknown;
  corrected_value: unknown;
  reason: string;
  url: string;
}

export interface HumanCheck {
  sample_size: number;
  checks: {
    app_id: number;
    app: string;
    field: string;
    claim: unknown;
    verdict: "y" | "n" | "p";
    correction?: string;
  }[];
  summary?: {
    fields_checked: number;
    correct: number;
    partial: number;
    wrong: number;
    accuracy_strict: number | null;
    accuracy_lenient: number | null;
  };
}

export interface Report {
  totals: {
    apps: number;
    green: number;
    yellow: number;
    red: number;
    self_serve: number;
    gated: number;
    official_mcp: number;
    in_composio_catalog: number;
    needs_human: number;
  };
  auth_distribution: Record<string, number>;
  access_by_category: Record<string, Record<string, number>>;
  verdict_by_category: Record<string, Record<string, number>>;
  top_blockers: Record<string, number>;
  verification: {
    fields_checked: number;
    fields_corrected: number;
    pass1_field_accuracy: number | null;
    corrections_by_field: Record<string, number>;
    corrections: Correction[];
  };
  human_check: HumanCheck | null;
}
