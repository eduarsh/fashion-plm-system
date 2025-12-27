import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { garmentAPI, Garment, APIResponse, PaginatedResponse } from '../api/client'

const LIFECYCLE_STATES = [
  'CONCEPT',
  'DESIGN',
  'SAMPLE',
  'APPROVED',
  'MASS_PRODUCTION',
  'IN_STORES',
  'REBRANDING',
]

const REFRESH_INTERVALS = [
  { label: '30 sec', value: 30000 },
  { label: '1 min', value: 60000 },
  { label: '5 min', value: 300000 },
  { label: '10 min', value: 600000 },
  { label: '1 hour', value: 3600000 },
]

function GarmentList() {
  const [garments, setGarments] = useState<Garment[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [lifecycleState, setLifecycleState] = useState<string>('')
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [lastRefresh, setLastRefresh] = useState<Date>(new Date())
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [refreshInterval, setRefreshInterval] = useState<number>(() => {
    // Load from localStorage or default to 30 seconds
    const saved = localStorage.getItem('garmentListRefreshInterval')
    return saved ? parseInt(saved, 10) : 30000
  })
  const [timeSinceRefresh, setTimeSinceRefresh] = useState(0)

  const loadGarments = async (showLoading = true) => {
    if (showLoading) {
      setLoading(true)
    } else {
      setIsRefreshing(true)
    }
    setError(null)
    try {
      const params: any = { page, page_size: 20 }
      if (lifecycleState) params.lifecycle_state = lifecycleState
      if (search) params.search = search

      const response: APIResponse<PaginatedResponse<Garment>> =
        await garmentAPI.list(params)
      if (response.error) {
        setError(response.error.message)
      } else if (response.data) {
        setGarments(response.data.items)
        setTotal(response.data.total)
        setLastRefresh(new Date())
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load garments')
    } finally {
      if (showLoading) {
        setLoading(false)
      } else {
        setIsRefreshing(false)
      }
    }
  }

  useEffect(() => {
    loadGarments()
  }, [page, lifecycleState])

  // Auto-refresh based on selected interval
  useEffect(() => {
    if (refreshInterval <= 0) return // Don't auto-refresh if interval is 0 or negative
    
    const interval = setInterval(() => {
      loadGarments(false) // Don't show loading spinner for background refresh
    }, refreshInterval)

    return () => clearInterval(interval)
  }, [page, lifecycleState, search, refreshInterval]) // Refresh when filters or interval change

  // Real-time update of "Last updated" display
  useEffect(() => {
    const timer = setInterval(() => {
      const now = new Date()
      const diff = Math.floor((now.getTime() - lastRefresh.getTime()) / 1000)
      setTimeSinceRefresh(diff)
    }, 1000) // Update every second

    return () => clearInterval(timer)
  }, [lastRefresh])

  // Save refresh interval to localStorage when it changes
  useEffect(() => {
    localStorage.setItem('garmentListRefreshInterval', refreshInterval.toString())
  }, [refreshInterval])

  const handleSearch = () => {
    setPage(1)
    loadGarments()
  }

  const getStateBadgeClass = (state: string) => {
    const stateLower = state.toLowerCase().replace('_', '-')
    return `badge badge-${stateLower}`
  }

  const formatLastRefresh = (seconds: number) => {
    if (seconds < 60) return `${seconds}s ago`
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`
    return `${Math.floor(seconds / 3600)}h ago`
  }

  const handleRefreshIntervalChange = (value: number) => {
    setRefreshInterval(value)
  }

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ margin: 0 }}>Garments</h2>
          <div style={{ fontSize: '12px', color: '#666', display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
            {isRefreshing && <span>Refreshing...</span>}
            <span>Last updated: {formatLastRefresh(timeSinceRefresh)}</span>
            <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
              <label style={{ fontSize: '12px' }}>Auto-refresh:</label>
              <select
                value={refreshInterval}
                onChange={(e) => handleRefreshIntervalChange(parseInt(e.target.value, 10))}
                style={{
                  padding: '4px 8px',
                  fontSize: '12px',
                  border: '1px solid #ddd',
                  borderRadius: '4px',
                  backgroundColor: 'white',
                }}
              >
                {REFRESH_INTERVALS.map((interval) => (
                  <option key={interval.value} value={interval.value}>
                    {interval.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>
        <div className="filters">
          <input
            type="text"
            placeholder="Search by name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
          />
          <select
            value={lifecycleState}
            onChange={(e) => setLifecycleState(e.target.value)}
          >
            <option value="">All States</option>
            {LIFECYCLE_STATES.map((state) => (
              <option key={state} value={state}>
                {state}
              </option>
            ))}
          </select>
          <button className="btn btn-primary" onClick={handleSearch}>
            Search
          </button>
          <Link to="/garments/new" className="btn btn-primary">
            Create Garment
          </Link>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      {loading ? (
        <div>Loading...</div>
      ) : (
        <>
          <div className="card">
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Description</th>
                  <th>State</th>
                  <th>Supplier Offers</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {garments.length === 0 ? (
                  <tr>
                    <td colSpan={6}>No garments found</td>
                  </tr>
                ) : (
                  garments.map((garment) => (
                    <tr key={garment.id}>
                      <td>{garment.id}</td>
                      <td>
                        <Link to={`/garments/${garment.id}`}>
                          {garment.name}
                        </Link>
                      </td>
                      <td>{garment.description || '-'}</td>
                      <td>
                        <span className={getStateBadgeClass(garment.lifecycle_state)}>
                          {garment.lifecycle_state}
                        </span>
                      </td>
                      <td>
                        {garment.offer_status === 'in_progress' && (
                          <span
                            style={{
                              display: 'inline-block',
                              width: '16px',
                              height: '16px',
                              borderRadius: '50%',
                              backgroundColor: '#dc3545',
                              border: '2px solid #fff',
                              boxShadow: '0 0 0 1px #dc3545',
                            }}
                            title="Offers in progress"
                          />
                        )}
                        {garment.offer_status === 'all_accepted' && (
                          <span
                            style={{
                              display: 'inline-block',
                              width: '16px',
                              height: '16px',
                              borderRadius: '50%',
                              backgroundColor: '#28a745',
                              border: '2px solid #fff',
                              boxShadow: '0 0 0 1px #28a745',
                            }}
                            title="All offers accepted"
                          />
                        )}
                        {!garment.offer_status && (
                          <span style={{ color: '#999', fontSize: '12px' }}>-</span>
                        )}
                      </td>
                      <td>
                        <Link
                          to={`/garments/${garment.id}`}
                          className="btn btn-secondary"
                          style={{ padding: '5px 10px', fontSize: '12px' }}
                        >
                          View
                        </Link>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
            <div style={{ marginTop: '15px' }}>
              Page {page} of {Math.ceil(total / 20)} (Total: {total})
              {page > 1 && (
                <button
                  className="btn btn-secondary"
                  onClick={() => setPage(page - 1)}
                  style={{ marginLeft: '10px' }}
                >
                  Previous
                </button>
              )}
              {page < Math.ceil(total / 20) && (
                <button
                  className="btn btn-secondary"
                  onClick={() => setPage(page + 1)}
                  style={{ marginLeft: '10px' }}
                >
                  Next
                </button>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}

export default GarmentList

