import { useState, useEffect } from 'react'
import apiClient from '../api/client'

interface HealthStatus {
  status: string
  backend: string
  database: string
  timestamp: string
}

function HealthStatus() {
  const [health, setHealth] = useState<HealthStatus | null>(null)
  const [isOnline, setIsOnline] = useState(true)
  const [lastCheck, setLastCheck] = useState<Date>(new Date())

  const checkHealth = async () => {
    try {
      const response = await apiClient.get('/health')
      if (response.data && response.data.data) {
        setHealth(response.data.data)
        setIsOnline(true)
        setLastCheck(new Date())
      }
    } catch (error) {
      setIsOnline(false)
      setHealth(null)
      setLastCheck(new Date())
    }
  }

  useEffect(() => {
    // Check immediately
    checkHealth()
    
    // Then check every 10 seconds
    const interval = setInterval(checkHealth, 10000)
    
    return () => clearInterval(interval)
  }, [])

  const getStatusColor = () => {
    if (!isOnline) return '#e74c3c' // Red - offline
    if (health?.database === 'connected') return '#27ae60' // Green - all good
    return '#f39c12' // Orange - backend online but DB issue
  }

  const getStatusText = () => {
    if (!isOnline) return 'Backend Offline'
    if (health?.database === 'connected') return 'All Systems Online'
    return 'Backend Online, DB Issue'
  }

  const formatLastCheck = (date: Date) => {
    const now = new Date()
    const diff = Math.floor((now.getTime() - date.getTime()) / 1000)
    if (diff < 60) return `${diff}s ago`
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
    return date.toLocaleTimeString()
  }

  return (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      gap: '10px',
      fontSize: '12px',
      padding: '5px 10px',
      backgroundColor: '#f8f9fa',
      borderRadius: '4px',
      border: `1px solid ${getStatusColor()}`
    }}>
      <div style={{
        width: '10px',
        height: '10px',
        borderRadius: '50%',
        backgroundColor: getStatusColor(),
        animation: isOnline && health?.database === 'connected' ? 'pulse 2s infinite' : 'none'
      }} />
      <span style={{ color: '#333', fontWeight: 500 }}>
        {getStatusText()}
      </span>
      {health && (
        <span style={{ color: '#666', fontSize: '11px' }}>
          • DB: {health.database === 'connected' ? '✓' : '✗'}
        </span>
      )}
      <span style={{ color: '#999', fontSize: '11px' }}>
        Checked {formatLastCheck(lastCheck)}
      </span>
      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }
      `}</style>
    </div>
  )
}

export default HealthStatus

