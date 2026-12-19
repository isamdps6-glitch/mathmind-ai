/**
 * Demonstration data for MathMind AI.
 *
 * ──────────────────────────────────────────────────────────────────────────
 *  ⚠  ALL DATA IN THIS FILE IS SYNTHETIC DEMONSTRATION DATA.
 *     It does not represent real students, real performance, trained models
 *     or research findings. It exists solely so the frontend is fully
 *     navigable before the FastAPI backend, ML error classifier, adaptive
 *     engine and Bayesian Knowledge Tracing models are connected.
 * ──────────────────────────────────────────────────────────────────────────
 */

import type {
  AssessmentResult,
  DashboardData,
  InsightsData,
  PracticeSession,
  Question,
  ResearchData,
  Student,
  TopicId,
} from '@/types'

export const MOCK_STUDENT: Student = {
  id: 'stu_001',
  name: 'Arham Aamir',
  email: 'arham.aamir@mail.utoronto.ca',
  gradeLevel: 'Grade 11',
  joinedAt: '2026-09-02',
  avatarInitials: 'AA',
  cohort: 'adaptive',
}

// ---------------------------------------------------------------------------
// Question bank
// ---------------------------------------------------------------------------

// The backend JSON is the canonical bank in live and demonstration practice.
export async function getDemoQuestions(): Promise<Question[]> {
  const groups = await Promise.all([import('./demo/algebra.json'),import('./demo/advanced-math.json'),import('./demo/data-analysis.json'),import('./demo/geometry-trig.json')])
  return groups.flatMap((g) => g.default) as Question[]
}

export async function questionsByTopic(topic: TopicId): Promise<Question[]> {
  return (await getDemoQuestions()).filter((q) => q.topic === topic)
}

// ---------------------------------------------------------------------------
// Sessions
// ---------------------------------------------------------------------------

export const MOCK_SESSIONS: PracticeSession[] = [
  {
    id: 'ses_006',
    studentId: 'stu_001',
    mode: 'adaptive',
    startedAt: '2026-12-15T16:10:00Z',
    endedAt: '2026-12-15T16:34:00Z',
    questionsAnswered: 12,
    correctCount: 10,
    accuracy: 0.83,
    topics: ['algebra', 'advanced-math'],
  },
  {
    id: 'ses_005',
    studentId: 'stu_001',
    mode: 'adaptive',
    startedAt: '2026-12-12T14:02:00Z',
    endedAt: '2026-12-12T14:21:00Z',
    questionsAnswered: 10,
    correctCount: 7,
    accuracy: 0.7,
    topics: ['geometry-trig', 'data-analysis'],
  },
  {
    id: 'ses_004',
    studentId: 'stu_001',
    mode: 'diagnostic',
    startedAt: '2026-12-08T18:30:00Z',
    endedAt: '2026-12-08T18:52:00Z',
    questionsAnswered: 15,
    correctCount: 9,
    accuracy: 0.6,
    topics: ['algebra', 'advanced-math', 'data-analysis', 'geometry-trig'],
  },
  {
    id: 'ses_003',
    studentId: 'stu_001',
    mode: 'adaptive',
    startedAt: '2026-12-04T15:45:00Z',
    endedAt: '2026-12-04T16:03:00Z',
    questionsAnswered: 10,
    correctCount: 6,
    accuracy: 0.6,
    topics: ['advanced-math', 'geometry-trig'],
  },
  {
    id: 'ses_002',
    studentId: 'stu_001',
    mode: 'adaptive',
    startedAt: '2026-11-29T17:20:00Z',
    endedAt: '2026-11-29T17:38:00Z',
    questionsAnswered: 8,
    correctCount: 4,
    accuracy: 0.5,
    topics: ['geometry-trig'],
  },
  {
    id: 'ses_001',
    studentId: 'stu_001',
    mode: 'diagnostic',
    startedAt: '2026-11-24T19:00:00Z',
    endedAt: '2026-11-24T19:26:00Z',
    questionsAnswered: 15,
    correctCount: 7,
    accuracy: 0.47,
    topics: ['algebra', 'advanced-math', 'data-analysis', 'geometry-trig'],
  },
]

// ---------------------------------------------------------------------------
// Dashboard
// ---------------------------------------------------------------------------

export const MOCK_DASHBOARD: DashboardData = {
  student: MOCK_STUDENT,
  overallMastery: 0.68,
  overallAccuracy: 0.71,
  questionsCompleted: 248,
  streakDays: 6,
  masteryByTopic: [
    {
      topic: 'algebra',
      mastery: 0.82,
      delta: 0.06,
      accuracy: 0.85,
      questionsAttempted: 74,
      confidence: 0.88,
    },
    {
      topic: 'advanced-math',
      mastery: 0.64,
      delta: 0.09,
      accuracy: 0.67,
      questionsAttempted: 58,
      confidence: 0.76,
    },
    {
      topic: 'data-analysis',
      mastery: 0.73,
      delta: 0.03,
      accuracy: 0.75,
      questionsAttempted: 61,
      confidence: 0.81,
    },
    {
      topic: 'geometry-trig',
      mastery: 0.52,
      delta: -0.02,
      accuracy: 0.56,
      questionsAttempted: 55,
      confidence: 0.69,
    },
  ],
  accuracyOverTime: [
    { date: '2026-11-24', accuracy: 0.47, questionsAnswered: 15 },
    { date: '2026-11-29', accuracy: 0.5, questionsAnswered: 8 },
    { date: '2026-12-04', accuracy: 0.6, questionsAnswered: 10 },
    { date: '2026-12-08', accuracy: 0.6, questionsAnswered: 15 },
    { date: '2026-12-12', accuracy: 0.7, questionsAnswered: 10 },
    { date: '2026-12-15', accuracy: 0.83, questionsAnswered: 12 },
  ],
  difficultyPerformance: [
    { difficulty: 'easy', accuracy: 0.89, attempted: 96 },
    { difficulty: 'medium', accuracy: 0.7, attempted: 104 },
    { difficulty: 'hard', accuracy: 0.48, attempted: 48 },
  ],
  recommendations: [
    {
      id: 'rec_1',
      topic: 'geometry-trig',
      title: 'Review trigonometric ratios',
      reason: 'Lowest estimated mastery (52%) with a recent downward trend.',
      priority: 'high',
    },
    {
      id: 'rec_2',
      topic: 'advanced-math',
      title: 'Practise exponential functions',
      reason: 'Repeated calculation errors on power and exponent questions.',
      priority: 'medium',
    },
    {
      id: 'rec_3',
      topic: 'data-analysis',
      title: 'Consolidate probability',
      reason: 'Accuracy is solid but mastery gains have slowed.',
      priority: 'low',
    },
  ],
  recentSessions: MOCK_SESSIONS.slice(0, 4),
}

// ---------------------------------------------------------------------------
// Insights
// ---------------------------------------------------------------------------

export const MOCK_INSIGHTS: InsightsData = {
  errorBreakdown: {
    conceptual: 34,
    calculation: 41,
    misinterpretation: 18,
    'time-pressure': 12,
  },
  misconceptions: [
    {
      id: 'mis_1',
      topic: 'geometry-trig',
      description: 'Confuses sine and cosine when identifying opposite vs. adjacent sides.',
      occurrences: 9,
      errorCategory: 'conceptual',
    },
    {
      id: 'mis_2',
      topic: 'advanced-math',
      description: 'Multiplies exponents instead of adding them when multiplying powers.',
      occurrences: 7,
      errorCategory: 'conceptual',
    },
    {
      id: 'mis_3',
      topic: 'algebra',
      description: 'Drops the negative sign when moving terms across the equals sign.',
      occurrences: 6,
      errorCategory: 'calculation',
    },
    {
      id: 'mis_4',
      topic: 'data-analysis',
      description: 'Uses the total count instead of favourable outcomes in probability.',
      occurrences: 4,
      errorCategory: 'misinterpretation',
    },
  ],
  weakestTopics: [
    {
      topic: 'geometry-trig',
      mastery: 0.52,
      delta: -0.02,
      accuracy: 0.56,
      questionsAttempted: 55,
      confidence: 0.69,
    },
    {
      topic: 'advanced-math',
      mastery: 0.64,
      delta: 0.09,
      accuracy: 0.67,
      questionsAttempted: 58,
      confidence: 0.76,
    },
  ],
  masteryTrend: [
    { topic: 'algebra', previous: 0.76, current: 0.82 },
    { topic: 'advanced-math', previous: 0.55, current: 0.64 },
    { topic: 'data-analysis', previous: 0.7, current: 0.73 },
    { topic: 'geometry-trig', previous: 0.54, current: 0.52 },
  ],
  recommendations: MOCK_DASHBOARD.recommendations,
}

// ---------------------------------------------------------------------------
// Assessment result (sample, for the diagnostic results view fallback)
// ---------------------------------------------------------------------------

export const MOCK_ASSESSMENT_RESULT: AssessmentResult = {
  id: 'asmt_001',
  studentId: 'stu_001',
  sessionId: 'ses_004',
  completedAt: '2026-12-08T18:52:00Z',
  totalQuestions: 12,
  correctCount: 8,
  accuracy: 0.67,
  totalTimeSeconds: 742,
  topicPerformance: [
    { topic: 'algebra', correct: 3, total: 3, accuracy: 1 },
    { topic: 'advanced-math', correct: 2, total: 3, accuracy: 0.67 },
    { topic: 'data-analysis', correct: 2, total: 3, accuracy: 0.67 },
    { topic: 'geometry-trig', correct: 1, total: 3, accuracy: 0.33 },
  ],
  strengths: ['algebra'],
  weaknesses: ['geometry-trig'],
  errorBreakdown: {
    conceptual: 2,
    calculation: 1,
    misinterpretation: 1,
    'time-pressure': 0,
  },
}

// ---------------------------------------------------------------------------
// Research dashboard
// ---------------------------------------------------------------------------

export const MOCK_RESEARCH: ResearchData = {
  prePostComparison: [
    { topic: 'algebra', pre: 0.58, post: 0.82 },
    { topic: 'advanced-math', pre: 0.44, post: 0.64 },
    { topic: 'data-analysis', pre: 0.61, post: 0.73 },
    { topic: 'geometry-trig', pre: 0.4, post: 0.52 },
  ],
  masteryImprovement: [
    { label: 'Week 1', adaptive: 0.51, conventional: 0.5 },
    { label: 'Week 2', adaptive: 0.57, conventional: 0.53 },
    { label: 'Week 3', adaptive: 0.63, conventional: 0.56 },
    { label: 'Week 4', adaptive: 0.68, conventional: 0.59 },
    { label: 'Week 5', adaptive: 0.72, conventional: 0.61 },
    { label: 'Week 6', adaptive: 0.76, conventional: 0.63 },
  ],
  errorReduction: [
    { label: 'Conceptual', adaptive: 0.38, conventional: 0.19 },
    { label: 'Calculation', adaptive: 0.31, conventional: 0.22 },
    { label: 'Misinterpretation', adaptive: 0.44, conventional: 0.25 },
    { label: 'Time pressure', adaptive: 0.29, conventional: 0.2 },
  ],
  engagement: [
    {
      cohort: 'adaptive',
      activeStudents: 64,
      avgSessionsPerWeek: 3.8,
      avgQuestionsPerSession: 11.2,
      completionRate: 0.87,
    },
    {
      cohort: 'conventional',
      activeStudents: 61,
      avgSessionsPerWeek: 2.9,
      avgQuestionsPerSession: 9.4,
      completionRate: 0.74,
    },
  ],
  summary: {
    participants: 125,
    studyWeeks: 6,
    avgMasteryGainAdaptive: 0.25,
    avgMasteryGainConventional: 0.13,
    avgErrorReductionAdaptive: 0.36,
    avgErrorReductionConventional: 0.21,
  },
}
