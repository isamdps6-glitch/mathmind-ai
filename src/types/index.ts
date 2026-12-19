/**
 * Core domain types for MathMind AI.
 *
 * These interfaces mirror the payloads expected from the future FastAPI
 * backend. They are the single source of truth shared by the API service
 * layer, the mock-data module and the UI components.
 */

// ---------------------------------------------------------------------------
// Taxonomy
// ---------------------------------------------------------------------------

/** The four assessed mathematics domains. */
export type TopicId = 'algebra' | 'advanced-math' | 'data-analysis' | 'geometry-trig'

export interface Topic {
  id: TopicId
  name: string
  /** Short description used in tooltips and cards. */
  description: string
}

export type Difficulty = 'easy' | 'medium' | 'hard'

/**
 * Categories a (potential) error can be classified into. Mirrors the labels
 * the future ML error classifier is expected to produce.
 */
export type ErrorCategory =
  | 'conceptual'
  | 'calculation'
  | 'misinterpretation'
  | 'time-pressure'

export const ERROR_CATEGORY_LABELS: Record<ErrorCategory, string> = {
  conceptual: 'Conceptual misunderstanding',
  calculation: 'Calculation error',
  misinterpretation: 'Misinterpretation',
  'time-pressure': 'Time pressure',
}

// ---------------------------------------------------------------------------
// Students
// ---------------------------------------------------------------------------

export interface Student {
  id: string
  name: string
  email: string
  gradeLevel: string
  /** ISO date string. */
  joinedAt: string
  avatarInitials: string
  /** Experimental cohort — used by the research dashboard. */
  cohort: 'adaptive' | 'conventional'
}

// ---------------------------------------------------------------------------
// Questions & attempts
// ---------------------------------------------------------------------------

export interface QuestionOption {
  id: string
  /** Rendered as plain text / lightweight math notation. */
  text: string
}

export interface Question {
  id: string
  subtopic?: string
  topic: TopicId
  difficulty: Difficulty
  prompt: string
  options: QuestionOption[]
  /** Option id of the correct answer. */
  correctOptionId: string
  /** Ordered, human-readable solution steps. */
  explanationSteps: string[]
  /** Approximate time budget in seconds (used for time-pressure signals). */
  expectedTimeSeconds: number
  responseType?: 'multiple-choice' | 'student-produced'
  familyId?: string
  validationStatus?: string
  alignment?: { skillId: string; officialSkill: string; sourceId: string; frameworkSourceId: string; frameworkSection: string }
  stimulus?: { kind: 'table' | 'graph'; caption: string; headers?: string[]; rows?: (string | number)[][]; lines?: number[][]; points?: number[][] }
}

export interface Attempt {
  id: string
  studentId: string
  questionId: string
  topic: TopicId
  difficulty: Difficulty
  selectedOptionId: string | null
  isCorrect: boolean
  /** Seconds the student spent before submitting. */
  timeSpentSeconds: number
  /**
   * Best-guess error category when the attempt is incorrect.
   * Populated by the future ML classifier; may be null for correct attempts
   * or when classification is unavailable.
   */
  errorCategory: ErrorCategory | null
  /** ISO datetime string. */
  createdAt: string
}

/** Payload for POST /api/attempts. */
export interface AttemptInput {
  sessionId?: string
  studentId: string
  questionId: string
  selectedOptionId: string | null
  timeSpentSeconds: number
}

/** Response for POST /api/attempts. */
export interface AttemptResult {
  attempt: Attempt
  correctOptionId: string
  explanationSteps: string[]
  /** Updated mastery estimate for the question's topic, if recomputed. */
  updatedMastery?: MasteryEstimate
}

// ---------------------------------------------------------------------------
// Sessions
// ---------------------------------------------------------------------------

export type SessionMode = 'diagnostic' | 'adaptive' | 'conventional' | 'sat' | 'mixed' | 'topic' | 'research-pre' | 'research-post'

export interface PracticeSession {
  id: string
  studentId: string
  mode: SessionMode
  /** ISO datetime string. */
  startedAt: string
  /** ISO datetime string, if the session has ended. */
  endedAt: string | null
  questionsAnswered: number
  correctCount: number
  /** Accuracy as a fraction in [0, 1]. */
  accuracy: number
  topics: TopicId[]
}

// ---------------------------------------------------------------------------
// Mastery (prepared for Bayesian Knowledge Tracing)
// ---------------------------------------------------------------------------

export interface MasteryEstimate {
  topic: TopicId
  /** Estimated mastery probability in [0, 1]. */
  mastery: number
  /** Change vs. the previous estimate, in [-1, 1]. */
  delta: number
  /** Observed accuracy for the topic in [0, 1]. */
  accuracy: number
  questionsAttempted: number
  /**
   * Confidence of the estimate in [0, 1]. BKT exposes this as a function of
   * the number of observations; included now so the UI can show uncertainty.
   */
  confidence: number
}

// ---------------------------------------------------------------------------
// Assessment results
// ---------------------------------------------------------------------------

export interface TopicPerformance {
  topic: TopicId
  correct: number
  total: number
  accuracy: number
}

export interface AssessmentResult {
  id: string
  studentId: string
  sessionId: string
  /** ISO datetime string. */
  completedAt: string
  totalQuestions: number
  correctCount: number
  accuracy: number
  totalTimeSeconds: number
  topicPerformance: TopicPerformance[]
  strengths: TopicId[]
  weaknesses: TopicId[]
  errorBreakdown: Record<ErrorCategory, number>
}

// ---------------------------------------------------------------------------
// Dashboard & insights aggregates
// ---------------------------------------------------------------------------

export interface AccuracyPoint {
  /** ISO date string (day granularity). */
  date: string
  accuracy: number
  questionsAnswered: number
}

export interface DifficultyPerformance {
  difficulty: Difficulty
  accuracy: number
  attempted: number
}

export interface Recommendation {
  id: string
  topic: TopicId
  title: string
  reason: string
  priority: 'high' | 'medium' | 'low'
}

export interface Misconception {
  id: string
  topic: TopicId
  description: string
  occurrences: number
  errorCategory: ErrorCategory
}

export interface DashboardData {
  student: Student
  overallMastery: number
  overallAccuracy: number
  questionsCompleted: number
  streakDays: number
  masteryByTopic: MasteryEstimate[]
  accuracyOverTime: AccuracyPoint[]
  difficultyPerformance: DifficultyPerformance[]
  recommendations: Recommendation[]
  recentSessions: PracticeSession[]
}

export interface InsightsData {
  errorBreakdown: Record<ErrorCategory, number>
  misconceptions: Misconception[]
  weakestTopics: MasteryEstimate[]
  masteryTrend: { topic: TopicId; previous: number; current: number }[]
  recommendations: Recommendation[]
}

// ---------------------------------------------------------------------------
// Research dashboard aggregates
// ---------------------------------------------------------------------------

export interface CohortComparisonPoint {
  label: string
  adaptive: number
  conventional: number
}

export interface ResearchData {
  prePostComparison: { topic: TopicId; pre: number; post: number }[]
  masteryImprovement: CohortComparisonPoint[]
  errorReduction: CohortComparisonPoint[]
  engagement: {
    cohort: 'adaptive' | 'conventional'
    activeStudents: number
    avgSessionsPerWeek: number
    avgQuestionsPerSession: number
    completionRate: number
  }[]
  summary: {
    participants: number
    studyWeeks: number
    avgMasteryGainAdaptive: number
    avgMasteryGainConventional: number
    avgErrorReductionAdaptive: number
    avgErrorReductionConventional: number
  }
  /** Set by the backend when no study has been run, explaining the empty state. */
  dataStatus?: string
}
