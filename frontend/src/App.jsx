import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import Navbar from './components/Navbar'
import DashboardLayout from './components/DashboardLayout'
import Home from './pages/Home'
import Examples from './pages/Examples'
import About from './pages/About'
import Login from './pages/Login'
import UserDashboard from './pages/UserDashboard'
import Detect from './pages/Detect'
import History from './pages/History'

function App() {
  const { token } = useAuth()

  return (
    <Routes>
      {/* Public Routes (Navbar ke saath) */}
      <Route path="/" element={<><Navbar /><Home /></>} />
      <Route path="/examples" element={<><Navbar /><Examples /></>} />
      <Route path="/about" element={<><Navbar /><About /></>} />
      <Route path="/login" element={token ? <Navigate to="/dashboard" /> : <Login />} />
      
      {/* Protected Routes (Sidebar/DashboardLayout ke saath) */}
      <Route path="/dashboard" element={token ? <DashboardLayout><UserDashboard /></DashboardLayout> : <Navigate to="/login" />} />
      <Route path="/detect" element={token ? <DashboardLayout><Detect /></DashboardLayout> : <Navigate to="/login" />} />
      <Route path="/history" element={token ? <DashboardLayout><History /></DashboardLayout> : <Navigate to="/login" />} />
    </Routes>
  )
}

export default App;