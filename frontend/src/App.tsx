import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import HomePage from './pages/HomePage'
import RacePage from './pages/RacePage'
import StrategyPage from './pages/StrategyPage'
import ComparePage from './pages/ComparePage'
import LeaderboardPage from './pages/LeaderboardPage'

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-f1dark text-white font-f1">
        <Navbar />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/race/:year/:round" element={<RacePage />} />
          <Route path="/strategy/:year/:round" element={<StrategyPage />} />
          <Route path="/compare/:year/:round" element={<ComparePage />} />
          <Route path="/leaderboard" element={<LeaderboardPage />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App