import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import GarmentList from './pages/GarmentList'
import GarmentDetail from './pages/GarmentDetail'
import CreateGarment from './pages/CreateGarment'
import HealthStatus from './components/HealthStatus'
import './App.css'

function App() {
  return (
    <BrowserRouter>
      {/* Grain texture overlay for background */}
      <div className="grain-overlay"></div>
      
      <div className="header">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
          <div>
            <h1>Fashion PLM System</h1>
            <nav className="nav">
              <Link to="/">Garments</Link>
            </nav>
          </div>
          <HealthStatus />
        </div>
      </div>
      <div className="container">
        <Routes>
          <Route path="/" element={<GarmentList />} />
          <Route path="/garments/new" element={<CreateGarment />} />
          <Route path="/garments/:id" element={<GarmentDetail />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App

