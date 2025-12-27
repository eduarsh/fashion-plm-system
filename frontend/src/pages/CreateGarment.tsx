import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { garmentAPI, APIResponse, Garment } from '../api/client'

const LIFECYCLE_STATES = [
  'CONCEPT',
  'DESIGN',
  'SAMPLE',
  'APPROVED',
  'MASS_PRODUCTION',
  'IN_STORES',
  'REBRANDING',
]

function CreateGarment() {
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [lifecycleState, setLifecycleState] = useState('CONCEPT')
  const [baseGarmentId, setBaseGarmentId] = useState<string>('')
  const [category, setCategory] = useState('')
  const [gender, setGender] = useState('')
  const [size, setSize] = useState('')
  const [color, setColor] = useState('')
  const [fit, setFit] = useState('')
  const [length, setLength] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setSuccess(null)

    try {
      const data: any = {
        name: name.trim(),
        description: description.trim() || undefined,
        lifecycle_state: lifecycleState,
        category: category.trim() || undefined,
        gender: gender || undefined,
        size: size.trim() || undefined,
        color: color.trim() || undefined,
        fit: fit || undefined,
        length: length || undefined,
      }

      if (baseGarmentId) {
        data.base_garment_id = parseInt(baseGarmentId)
      }

      const response: APIResponse<Garment> = await garmentAPI.create(data)

      if (response.error) {
        setError(response.error.message)
      } else if (response.data) {
        setSuccess('Garment created successfully!')
        // Redirect to the new garment detail page after 1 second
        setTimeout(() => {
          navigate(`/garments/${response.data!.id}`)
        }, 1000)
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create garment')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
            <Link to="/" style={{ color: '#3498db', textDecoration: 'none', fontSize: '14px' }}>
              ← Back to Main
            </Link>
            <h2 style={{ margin: 0 }}>Create New Garment</h2>
          </div>
          <button
            className="btn btn-secondary"
            onClick={() => navigate('/')}
          >
            Cancel
          </button>
        </div>

        {error && <div className="error">{error}</div>}
        {success && <div className="success">{success}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="name">
              Name <span style={{ color: '#e74c3c' }}>*</span>
            </label>
            <input
              id="name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Enter garment name"
              required
              minLength={1}
              maxLength={200}
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="description">Description</label>
            <textarea
              id="description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Enter garment description (optional)"
              rows={4}
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="lifecycleState">
              Initial Lifecycle State <span style={{ color: '#e74c3c' }}>*</span>
            </label>
            <select
              id="lifecycleState"
              value={lifecycleState}
              onChange={(e) => setLifecycleState(e.target.value)}
              required
              disabled={loading}
            >
              {LIFECYCLE_STATES.map((state) => (
                <option key={state} value={state}>
                  {state}
                </option>
              ))}
            </select>
            <p style={{ fontSize: '12px', color: '#666', marginTop: '5px' }}>
              Select the initial state for this garment. Default is CONCEPT.
            </p>
          </div>

          <div className="form-group">
            <label htmlFor="baseGarmentId">Base Garment (for variations)</label>
            <input
              id="baseGarmentId"
              type="number"
              value={baseGarmentId}
              onChange={(e) => setBaseGarmentId(e.target.value)}
              placeholder="Enter base garment ID (optional)"
              min="1"
              disabled={loading}
            />
            <p style={{ fontSize: '12px', color: '#666', marginTop: '5px' }}>
              Leave empty to create a new base garment. Enter an ID to create a variation that inherits materials and attributes.
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginTop: '20px' }}>
            <div className="form-group">
              <label htmlFor="category">Category</label>
              <select
                id="category"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                disabled={loading}
              >
                <option value="">Select category</option>
                <option value="Top">Top</option>
                <option value="Bottom">Bottom</option>
                <option value="Outerwear">Outerwear</option>
                <option value="Dress">Dress</option>
                <option value="Accessories">Accessories</option>
                <option value="Footwear">Footwear</option>
                <option value="Underwear">Underwear</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="gender">Gender</label>
              <select
                id="gender"
                value={gender}
                onChange={(e) => setGender(e.target.value)}
                disabled={loading}
              >
                <option value="">Select gender</option>
                <option value="Men">Men</option>
                <option value="Women">Women</option>
                <option value="Unisex">Unisex</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="size">Size</label>
              <input
                id="size"
                type="text"
                value={size}
                onChange={(e) => setSize(e.target.value)}
                placeholder="XS, S, M, L, XL, or numeric"
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="color">Color</label>
              <input
                id="color"
                type="text"
                value={color}
                onChange={(e) => setColor(e.target.value)}
                placeholder="Enter color"
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="fit">Fit</label>
              <select
                id="fit"
                value={fit}
                onChange={(e) => setFit(e.target.value)}
                disabled={loading}
              >
                <option value="">Select fit</option>
                <option value="Slim">Slim</option>
                <option value="Regular">Regular</option>
                <option value="Oversized">Oversized</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="length">Length</label>
              <select
                id="length"
                value={length}
                onChange={(e) => setLength(e.target.value)}
                disabled={loading}
              >
                <option value="">Select length</option>
                <option value="Short">Short</option>
                <option value="Regular">Regular</option>
                <option value="Long">Long</option>
              </select>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '10px', marginTop: '20px' }}>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={loading || !name.trim()}
            >
              {loading ? 'Creating...' : 'Create Garment'}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => navigate('/')}
              disabled={loading}
            >
              Cancel
            </button>
          </div>
        </form>
      </div>

      <div className="card" style={{ marginTop: '20px' }}>
        <h3>Lifecycle States Guide</h3>
        <ul style={{ lineHeight: '1.8' }}>
          <li><strong>CONCEPT</strong> - Initial idea stage</li>
          <li><strong>DESIGN</strong> - Design phase</li>
          <li><strong>SAMPLE</strong> - Sample production</li>
          <li><strong>APPROVED</strong> - Design approved for production</li>
          <li><strong>MASS_PRODUCTION</strong> - In mass production</li>
          <li><strong>IN_STORES</strong> - Available in stores</li>
        </ul>
        <p style={{ fontSize: '12px', color: '#666', marginTop: '10px' }}>
          Note: Garments in MASS_PRODUCTION or IN_STORES cannot be deleted.
        </p>
      </div>
    </div>
  )
}

export default CreateGarment

