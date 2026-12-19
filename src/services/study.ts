import { config } from '@/config/env'
import { request } from './api'
export const studentPath = () => encodeURIComponent(config.defaultStudentId)
export interface StudySettings { testDate: string | null; goalScore: number; minutesPerDay: number; studyDays: number[] }
export interface StudyPreferences { completed: boolean; priority: 'balanced' | 'foundations' | 'pacing'; focusTopics: string[]; baselineScore: number | null }
export const saveIntroduction = (settings: StudySettings, preferences: StudyPreferences) => request<StudyPlanData>(`/api/study/${studentPath()}/introduction`, { method:'PUT', body:JSON.stringify({...settings,...preferences}) })
export interface StudyAnalytics {
  firstAttempts: { answered: number; accuracy: number | null; averageSeconds: number | null }
  retries: { answered: number; accuracy: number | null; averageSeconds: number | null }
  uniqueQuestions: number; availableQuestions: number
  skills: { subtopic: string; topic: string; answered: number; correct: number; seconds: number; firstAnswered: number; firstCorrect: number; retryAnswered: number; retryCorrect: number }[]
  trend: { date: string; answered: number; correct: number; firstAnswered: number; firstCorrect: number }[]
  officialScores: { score: number; date: string; source: string; verification: string }[]
  scoreNotice: string
}
export interface StudyPlanData { settings: StudySettings; days: { date: string; plannedMinutes: number; tasks: { kind: string; title: string; minutes: number; href: string }[] }[]; dueReviews: number; coldStart: boolean; analytics: StudyAnalytics; notice: string }
export interface ReviewItem { questionId: string; prompt: string; topic: string; subtopic: string; difficulty: string; responseType: string; bookmarked: boolean; dueAt: string | null; wrongCount: number; stage: number | null; lastCorrect: boolean | null; seen: boolean; archived: boolean }
export interface ReviewData { items: ReviewItem[]; total: number; filter: string; offset: number }
export const getStudyPlan = () => request<StudyPlanData>(`/api/study/${studentPath()}`)
export const saveStudySettings = (settings: StudySettings) => request<StudyPlanData>(`/api/study/${studentPath()}/settings`, { method: 'PUT', body: JSON.stringify(settings) })
export const getReview = (filter: string, offset = 0) => request<ReviewData>(`/api/review/${studentPath()}?filter=${encodeURIComponent(filter)}&offset=${offset}&limit=30`)
