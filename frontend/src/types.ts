export type Status = 'not_started' | 'in_progress' | 'solved' | 'walkthrough_open';
export type Difficulty = 'easy' | 'medium' | 'hard';
export type RuntimeType = 'artifact' | 'service' | 'binary' | 'guided';

export interface TimerState {
  running: boolean;
  started_at: string | null;
  accumulated_seconds: number;
  total_seconds: number;
}

export interface Progress {
  status: Status;
  started_at: string | null;
  last_active_at: string | null;
  solved_at: string | null;
  surrendered_at: string | null;
  walkthrough_unlocked: boolean;
  walkthrough_unlocked_at: string | null;
  debrief_unlocked: boolean;
  score: number;
  base_points: number;
  max_possible_score: number;
  hints_unlocked: number;
  hints_total: number;
  hints_cost: number;
  total_attempts: number;
  wrong_attempts: number;
  reflection_completed: boolean;
  reflection_completed_at: string | null;
  needs_review: boolean;
  reviewed_at: string | null;
  timer: TimerState;
}

export interface RuntimeInfo {
  type: RuntimeType;
  label: string;
  exposure: string;
  needs_docker: boolean;
  vm_required: boolean;
  vm_optional: boolean;
  isolation: string;
}

export interface RuntimeFull extends RuntimeInfo {
  service: string | null;
  health: { type?: string; path?: string } | null;
  binary_name: string | null;
  simulator: string | null;
}

export interface ChallengeSummary {
  id: string;
  day: number;
  slug: string;
  title: string;
  subtitle: string;
  category: string;
  domain: string;
  difficulty: Difficulty;
  estimated_minutes: number;
  base_points: number;
  skills: string[];
  tags: string[];
  enrichment: string;
  runtime: RuntimeInfo;
  flag_format: string;
  hint_count: number;
  hint_costs: number[];
  progress: Progress;
}

export interface HintItem {
  level: number;
  title: string;
  body: string;
  cost: number;
  unlocked_at: string;
}

export interface Reflection {
  answers: string[];
  completed_at: string | null;
  needs_review: boolean;
  updated_at: string | null;
}

export interface FileItem {
  name: string;
  size: number;
  download_url: string;
}

export interface LabStatus {
  challenge_id: string;
  runtime_type: RuntimeType;
  state: string;
  running: boolean;
  prepared: boolean;
  healthy: boolean | null;
  host: string;
  port: number | null;
  target_url: string | null;
  exposure: string;
  files: FileItem[];
}

export interface ChallengeDetail extends ChallengeSummary {
  brief_md: string;
  objectives: string[];
  success_criteria: string[];
  deliverables: string[];
  prerequisites: string[];
  safe_scope: string;
  flag: { format: string; description: string };
  lab: { files: string[]; notes: string };
  runtime_full: RuntimeFull;
  hints: HintItem[];
  next_hint: { level: number; cost: number } | null;
  debrief_unlocked: boolean;
  mitigations: string[];
  reflection_questions: string[];
  debrief_md: string | null;
  note: string;
  reflection: Reflection;
  lab_status: LabStatus;
}

export interface CatalogFilters {
  domains: string[];
  categories: string[];
  difficulties: string[];
  statuses: string[];
}

export interface CatalogResponse {
  items: ChallengeSummary[];
  total: number;
  filters: CatalogFilters;
}

export interface DashboardData {
  totals: {
    challenges: number;
    solved: number;
    walkthrough_open: number;
    in_progress: number;
    not_started: number;
    score: number;
    max_score: number;
    hints_unlocked: number;
    attempts: number;
    review_due: number;
    study_days: number;
    completion_percent: number;
  };
  today: { day: number; challenge: ChallengeSummary };
  continue: ChallengeSummary;
  daily_grid: {
    day: number;
    challenge_id: string;
    title: string;
    domain: string;
    difficulty: Difficulty;
    status: Status;
    score: number;
  }[];
  domains: {
    domain: string;
    category: string;
    total: number;
    solved: number;
    walkthrough_open: number;
    in_progress: number;
    not_started: number;
    independent_solved: number;
    score: number;
    challenge_ids: string[];
  }[];
  recent: ChallengeSummary[];
  review_due_count: number;
}

export interface PlanDay {
  day: number;
  week: number;
  challenge: ChallengeSummary;
  focus: string;
  enrichment: string;
  estimated_minutes: number;
}

export interface PlanResponse {
  current_day: number;
  days: PlanDay[];
  weeks: number[];
  note: string;
}

export interface SkillsBucket {
  name: string;
  total: number;
  solved: number;
  walkthrough_open: number;
  in_progress: number;
  not_started: number;
  independent_solved: number;
  mastery_percent: number;
  challenges: { id: string; day: number; title: string; difficulty: Difficulty; status: Status }[];
}

export interface SkillsResponse {
  domains: SkillsBucket[];
  categories: SkillsBucket[];
  skills: { skill: string; total: number; solved: number; challenge_ids: string[] }[];
}

export interface ReviewItem {
  challenge: ChallengeSummary;
  reasons: string[];
  reflection: Reflection;
}

export interface ReviewResponse {
  items: ReviewItem[];
  count: number;
}

export interface ResourceItem {
  id: string;
  title: string;
  url: string;
  category: string;
  description: string;
  related_days: number[];
}

export interface MetaResponse {
  name: string;
  brand: string;
  tagline: string;
  principle: string;
  version: string;
  total_days: number;
  total_challenges: number;
  scoring: {
    formula: string;
    hint_penalty_locked_after_solve: boolean;
    walkthrough_preserves_earned_score: boolean;
  };
  safety: string;
  runtime: {
    default_host: string;
    docker_required: boolean;
    vm_required_for_core: boolean;
    note: string;
  };
}

export interface AttemptItem {
  id: number;
  submitted_at: string;
  correct: boolean;
}

export interface SubmitResponse {
  correct: boolean;
  already_solved: boolean;
  status: Status;
  score: number;
  progress: Progress;
  message: string;
}

export interface SurrenderResponse {
  progress: Progress;
  walkthrough_md: string;
  debrief_md: string;
  mitigations: string[];
  reflection_questions: string[];
}

export interface HintUnlockResponse extends HintItem {
  already_unlocked: boolean;
  progress: Progress;
}
