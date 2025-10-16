import { Navigate, Route, Routes, useNavigate } from 'react-router-dom'
import { getAuthToken, clearAuthToken, API_BASE } from '../lib/api'
import LoginPage from './LoginPage'
import DashboardPage from './DashboardPage'

export default function App() {
  const isAuthed = !!getAuthToken();
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={isAuthed ? <DashboardPage /> : <Navigate to="/login" replace />} />
      <Route path="*" element={<Navigate to={isAuthed ? '/' : '/login'} replace />} />
    </Routes>
  )
}
