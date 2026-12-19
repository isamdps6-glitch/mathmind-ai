import { Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from '@/components/layout/Layout'
import { Overview } from '@/pages/Overview'
import { Diagnostic } from '@/pages/Diagnostic'
import { Practice } from '@/pages/Practice'
import { Progress } from '@/pages/Progress'
import { Insights } from '@/pages/Insights'
import { Research } from '@/pages/Research'
import { Tests } from '@/pages/Tests'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Overview />} />
        <Route path="diagnostic" element={<Diagnostic />} />
        <Route path="tests" element={<Tests />} />
        <Route path="practice" element={<Practice />} />
        <Route path="progress" element={<Progress />} />
        <Route path="insights" element={<Insights />} />
        <Route path="research" element={<Research />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
