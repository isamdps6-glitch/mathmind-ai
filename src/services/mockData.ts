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

export const MOCK_QUESTIONS: Question[] = [
  {
    id: 'q_alg_1',
    topic: 'algebra',
    difficulty: 'easy',
    prompt: 'Solve for x:  3x + 5 = 20',
    options: [
      { id: 'a', text: 'x = 3' },
      { id: 'b', text: 'x = 5' },
      { id: 'c', text: 'x = 7.5' },
      { id: 'd', text: 'x = 15' },
    ],
    correctOptionId: 'b',
    explanationSteps: [
      'Subtract 5 from both sides:  3x = 15.',
      'Divide both sides by 3:  x = 5.',
      'Check:  3(5) + 5 = 20. ✓',
    ],
    expectedTimeSeconds: 45,
  },
  {
    id: 'q_alg_2',
    topic: 'algebra',
    difficulty: 'medium',
    prompt: 'If 2(x − 4) = 3x + 1, what is the value of x?',
    options: [
      { id: 'a', text: 'x = −9' },
      { id: 'b', text: 'x = −7' },
      { id: 'c', text: 'x = 7' },
      { id: 'd', text: 'x = 9' },
    ],
    correctOptionId: 'a',
    explanationSteps: [
      'Expand the left side:  2x − 8 = 3x + 1.',
      'Subtract 2x from both sides:  −8 = x + 1.',
      'Subtract 1 from both sides:  x = −9.',
    ],
    expectedTimeSeconds: 75,
  },
  {
    id: 'q_alg_3',
    topic: 'algebra',
    difficulty: 'hard',
    prompt:
      'A line passes through (2, 3) and (6, 11). Which equation describes the line?',
    options: [
      { id: 'a', text: 'y = 2x − 1' },
      { id: 'b', text: 'y = 2x + 1' },
      { id: 'c', text: 'y = x + 1' },
      { id: 'd', text: 'y = 3x − 3' },
    ],
    correctOptionId: 'a',
    explanationSteps: [
      'Slope = (11 − 3) / (6 − 2) = 8 / 4 = 2.',
      'Use point-slope with (2, 3):  y − 3 = 2(x − 2).',
      'Simplify:  y = 2x − 4 + 3 = 2x − 1.',
    ],
    expectedTimeSeconds: 110,
  },
  {
    id: 'q_adv_1',
    topic: 'advanced-math',
    difficulty: 'medium',
    prompt: 'What are the solutions to  x² − 5x + 6 = 0 ?',
    options: [
      { id: 'a', text: 'x = 1 and x = 6' },
      { id: 'b', text: 'x = 2 and x = 3' },
      { id: 'c', text: 'x = −2 and x = −3' },
      { id: 'd', text: 'x = −1 and x = 6' },
    ],
    correctOptionId: 'b',
    explanationSteps: [
      'Factor the quadratic:  (x − 2)(x − 3) = 0.',
      'Set each factor to zero:  x − 2 = 0 or x − 3 = 0.',
      'Solve:  x = 2 or x = 3.',
    ],
    expectedTimeSeconds: 90,
  },
  {
    id: 'q_adv_2',
    topic: 'advanced-math',
    difficulty: 'hard',
    prompt: 'If f(x) = 2ˣ, what is f(5) − f(3)?',
    options: [
      { id: 'a', text: '4' },
      { id: 'b', text: '16' },
      { id: 'c', text: '24' },
      { id: 'd', text: '32' },
    ],
    correctOptionId: 'c',
    explanationSteps: [
      'Evaluate f(5) = 2⁵ = 32.',
      'Evaluate f(3) = 2³ = 8.',
      'Subtract:  32 − 8 = 24.',
    ],
    expectedTimeSeconds: 80,
  },
  {
    id: 'q_adv_3',
    topic: 'advanced-math',
    difficulty: 'easy',
    prompt: 'Simplify:  (x³)(x⁴)',
    options: [
      { id: 'a', text: 'x⁷' },
      { id: 'b', text: 'x¹²' },
      { id: 'c', text: 'x¹' },
      { id: 'd', text: '2x⁷' },
    ],
    correctOptionId: 'a',
    explanationSteps: [
      'When multiplying powers with the same base, add the exponents.',
      '3 + 4 = 7, so the result is x⁷.',
    ],
    expectedTimeSeconds: 40,
  },
  {
    id: 'q_data_1',
    topic: 'data-analysis',
    difficulty: 'easy',
    prompt: 'The mean of 4, 8, 10 and 18 is:',
    options: [
      { id: 'a', text: '8' },
      { id: 'b', text: '9' },
      { id: 'c', text: '10' },
      { id: 'd', text: '40' },
    ],
    correctOptionId: 'c',
    explanationSteps: [
      'Add the values:  4 + 8 + 10 + 18 = 40.',
      'Divide by the count (4):  40 / 4 = 10.',
    ],
    expectedTimeSeconds: 45,
  },
  {
    id: 'q_data_2',
    topic: 'data-analysis',
    difficulty: 'medium',
    prompt:
      'A recipe uses 3 cups of flour for every 2 cups of sugar. For 12 cups of flour, how much sugar is needed?',
    options: [
      { id: 'a', text: '6 cups' },
      { id: 'b', text: '8 cups' },
      { id: 'c', text: '9 cups' },
      { id: 'd', text: '18 cups' },
    ],
    correctOptionId: 'b',
    explanationSteps: [
      'Set up the ratio flour : sugar = 3 : 2.',
      '12 cups of flour is 12 / 3 = 4 times the base amount.',
      'Multiply sugar accordingly:  2 × 4 = 8 cups.',
    ],
    expectedTimeSeconds: 85,
  },
  {
    id: 'q_data_3',
    topic: 'data-analysis',
    difficulty: 'hard',
    prompt:
      'A bag has 5 red and 3 blue marbles. If one marble is drawn at random, what is the probability it is blue?',
    options: [
      { id: 'a', text: '3/8' },
      { id: 'b', text: '3/5' },
      { id: 'c', text: '5/8' },
      { id: 'd', text: '1/3' },
    ],
    correctOptionId: 'a',
    explanationSteps: [
      'Total marbles = 5 + 3 = 8.',
      'Favourable outcomes (blue) = 3.',
      'Probability = 3 / 8.',
    ],
    expectedTimeSeconds: 70,
  },
  {
    id: 'q_geo_1',
    topic: 'geometry-trig',
    difficulty: 'easy',
    prompt: 'A right triangle has legs of length 3 and 4. What is the hypotenuse?',
    options: [
      { id: 'a', text: '5' },
      { id: 'b', text: '6' },
      { id: 'c', text: '7' },
      { id: 'd', text: '12' },
    ],
    correctOptionId: 'a',
    explanationSteps: [
      'Apply the Pythagorean theorem:  c² = 3² + 4².',
      'c² = 9 + 16 = 25.',
      'c = √25 = 5.',
    ],
    expectedTimeSeconds: 50,
  },
  {
    id: 'q_geo_2',
    topic: 'geometry-trig',
    difficulty: 'medium',
    prompt: 'In a right triangle, if sin(θ) = 0.6, what is cos(θ)? (θ acute)',
    options: [
      { id: 'a', text: '0.4' },
      { id: 'b', text: '0.6' },
      { id: 'c', text: '0.8' },
      { id: 'd', text: '1.0' },
    ],
    correctOptionId: 'c',
    explanationSteps: [
      'Use the identity sin²θ + cos²θ = 1.',
      'cos²θ = 1 − 0.36 = 0.64.',
      'Since θ is acute, cos(θ) = √0.64 = 0.8.',
    ],
    expectedTimeSeconds: 95,
  },
  {
    id: 'q_geo_3',
    topic: 'geometry-trig',
    difficulty: 'hard',
    prompt:
      'A circle has a radius of 6. What is the area of a sector with a central angle of 60°?',
    options: [
      { id: 'a', text: '6π' },
      { id: 'b', text: '9π' },
      { id: 'c', text: '12π' },
      { id: 'd', text: '36π' },
    ],
    correctOptionId: 'a',
    explanationSteps: [
      'Area of the full circle = πr² = 36π.',
      'A 60° sector is 60 / 360 = 1/6 of the circle.',
      'Sector area = 36π × 1/6 = 6π.',
    ],
    expectedTimeSeconds: 120,
  },
]

export function questionsByTopic(topic: TopicId): Question[] {
  return MOCK_QUESTIONS.filter((q) => q.topic === topic)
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
