export type Difficulty = "easy" | "medium" | "hard";

export interface Param { name: string; type: string }
export interface Signature { fn: string; params: Param[]; returns?: string; compare?: string; mutates?: string }

export interface TestCase {
  id: string;
  tags: string[];
  visible: boolean;
  input?: Record<string, unknown>;
  expected?: unknown;
  generated?: Record<string, unknown>;
}

export interface Spec {
  fn: string;
  params: Param[];
  returns?: string;
  compare: string;
  reference: string;
  generator?: string;
  checker?: string;
  mutates?: string;
  perf: { ratio?: number; floor_ms?: number };
  small_inputs?: Record<string, unknown>;
  design?: { class: string; methods?: unknown };
  tests: TestCase[];
}

export interface QuizOption { text?: string; pattern?: string; correct?: boolean; why: string }
export interface ApproachQuestion { question: string; options: QuizOption[] }
export interface WalkStep { title: string; explain: string; code: string }
export interface Mistake { id: string; tags: string[]; message: string; fix_hint: string; failed: string[]; code?: string; bug_lines?: number[] }

export interface VizStruct {
  name: string;
  kind: "array" | "map" | "set" | "stack" | "grid" | "linked" | "tree" | "trie" | "heap" | "calltree" | "graph"
    | "dp" | "intervals" | "unionfind" | "bits";
  value: unknown;
  pointers?: Record<string, number>;
  marks?: [unknown, string][];
  range?: [number, number];
  blocks?: number;
  rows?: number[];
  /** DP tables: axis labels, and arrows into a cell from the cells its value comes from. */
  row_labels?: unknown[];
  col_labels?: unknown[];
  deps?: [unknown, unknown[]][];
}
export interface VizFrame { line: number; say: string; structs: VizStruct[]; vars: Record<string, unknown> }
export interface VizRun { label: string; input: Record<string, unknown>; frames: VizFrame[]; result: unknown }

export interface Lesson {
  intuition: string; brute_force: string; bottleneck: string; key_insight: string;
  optimal: string; invariant: string; complexity: string; edge_cases: string;
}

export interface Problem {
  id: string;
  title: string;
  difficulty: Difficulty;
  pattern: string;
  subpattern?: string;
  lists: string[];
  leetcode_url: string;
  statement: string;
  examples: { input: Record<string, unknown>; output: unknown; explanation?: string }[];
  constraints: string[];
  signature: Signature;
  recognition: string;
  pattern_quiz?: QuizOption[];
  approach_quiz?: ApproachQuestion[];
  lesson: Lesson;
  hints: string[];
  pseudocode?: string;
  scaffold?: string;
  walkthrough?: WalkStep[];
  complexity: Record<string, { time: string; space: string }>;
  faq?: { q: string; a: string }[];
  follow_ups?: { q: string; a: string; links?: string[] }[];
  key_points: string[];
  solution: string;
  brute?: string | null;
  viz_code?: string | null;
  viz: VizRun[];
  spec: Spec;
  mistakes: Mistake[];
  starter: string;
}

export interface SeedProblem { id: string; title: string; difficulty: Difficulty; lists: string[] }

export interface Pattern {
  id: string;
  title: string;
  problems: SeedProblem[];
  /** Extended tier (SPEC §2.1): extra practice, unlocked once most of the pattern's core problems are solved. */
  extended?: SeedProblem[];
  authored: boolean;
  summary?: string;
  idea?: string;
  signals?: string[];
  template?: string;
  complexity?: string;
  pitfalls?: string[];
  related?: string[];
}

export interface Content {
  version: number;
  patterns: Pattern[];
  problems: Record<string, Problem>;
  harness: Record<string, string>;
}

// ---- runner results ----
export interface TestError { type: string; message: string; line: number | null; explain: string }
export interface Growth { n: number[]; ms: number[]; ref_ms: number[]; exponent: number | null; ref_exponent: number | null }
export interface TestResult {
  id: string;
  tags: string[];
  visible: boolean;
  input: Record<string, unknown> | string;
  expected: unknown;
  actual?: unknown;
  passed: boolean;
  stdout: string;
  ms?: number;
  ref_ms?: number;
  budget_ms?: number;
  tle?: boolean;
  /** Read-count check (problems with a `probe`): elements of the input read, and the allowed maximum. */
  reads?: number;
  read_limit?: number;
  read_target?: string;
  too_many_reads?: boolean;
  /** After a too-slow perf test: times at four sizes and the fitted growth exponents. */
  growth?: Growth | null;
  error?: TestError;
  invalid_input?: boolean;
}
export type RunStatus = "accepted" | "wrong_answer" | "runtime_error" | "compile_error" | "tle";
export interface RunResult {
  status: RunStatus;
  mode: "run" | "submit";
  tests: TestResult[];
  error?: TestError;
  failed_tags?: string[];
  passed?: number;
  total?: number;
  timedOutTest?: string;
}

export interface SmallFailure { input: Record<string, unknown>; expected: unknown; actual?: unknown; error?: TestError; code?: string }
/** Where the learner's run first parts ways with the reference: the values each produced, in order. */
export interface Divergence {
  index: number | null; same_before: number; frame?: number; line?: number | null;
  mine?: unknown; reference?: unknown; mine_final?: boolean; reference_final?: boolean;
  /** Short code-like descriptions, e.g. "seen[1] = 1" or "res.append(4)". */
  mine_what?: string; reference_what?: string;
}
/** The learner's own code, traced line by line (SPEC §7.4). */
export interface OwnTrace {
  frames: VizFrame[]; result?: unknown; truncated: boolean; error_at?: TestError; divergence: Divergence | null; code: string;
}
