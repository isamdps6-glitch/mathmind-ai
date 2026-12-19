import { Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from '@/components/layout/Layout'
import { Overview } from '@/pages/WelcomeOverview'
import { Diagnostic } from '@/pages/Diagnostic'
import { Practice } from '@/pages/Practice'
import { Progress } from '@/pages/Progress'
import { Insights } from '@/pages/Insights'
import { Research } from '@/pages/Research'
import { Tests } from '@/pages/Tests'
import { StudyPlan } from '@/pages/StudyPlan'
import { Review } from '@/pages/Review'
import { Lessons } from '@/pages/Lessons'
import { QuestionBank } from '@/pages/QuestionBank'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Overview />} />
        <Route path="diagnostic" element={<Diagnostic />} />
        <Route path="tests" element={<Tests />} />
        <Route path="practice" element={<Practice />} />
        <Route path="study" element={<StudyPlan />} />
        <Route path="review" element={<Review />} />
        <Route path="lessons" element={<Lessons />} />
        <Route path="question-bank" element={<QuestionBank />} />
        <Route path="progress" element={<Progress />} />
        <Route path="insights" element={<Insights />} />
        <Route path="research" element={<Research />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
