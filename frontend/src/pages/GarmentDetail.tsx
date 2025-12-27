import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import {
  garmentAPI,
  materialAPI,
  attributeAPI,
  supplierAPI,
  offerAPI,
  progressAPI,
  Garment,
  Material,
  Attribute,
  Supplier,
  SupplierOffer,
  SupplierProgress,
} from '../api/client'

// State transition map matching backend rules
const STATE_TRANSITIONS: Record<string, string[]> = {
  'CONCEPT': ['DESIGN'],
  'DESIGN': ['SAMPLE'],
  'SAMPLE': ['APPROVED'],
  'APPROVED': ['MASS_PRODUCTION'],
  'MASS_PRODUCTION': ['IN_STORES'],
  'IN_STORES': ['REBRANDING'],
  'REBRANDING': ['DESIGN'],
}

// Production states enum (for reference)
// const PRODUCTION_STATES = [
//   'OFFERED',
//   'SAMPLING',
//   'APPROVED',
//   'MASS_PRODUCTION',
//   'IN_STORES',
//   'DROPPED',
// ]

function GarmentDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [garment, setGarment] = useState<Garment | null>(null)
  const [materials, setMaterials] = useState<Material[]>([])
  const [attributes, setAttributes] = useState<Attribute[]>([])
  const [suppliers, setSuppliers] = useState<Supplier[]>([])
  const [offers, setOffers] = useState<SupplierOffer[]>([])
  const [progress, setProgress] = useState<SupplierProgress[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const [showRebrandingModal, setShowRebrandingModal] = useState(false)
  const [pendingTransitionState, setPendingTransitionState] = useState<string | null>(null)
  const [lastRefresh, setLastRefresh] = useState<Date>(new Date())
  const [isRefreshing, setIsRefreshing] = useState(false)

  const [editing, setEditing] = useState(false)
  const [editName, setEditName] = useState('')
  const [editDescription, setEditDescription] = useState('')
  const [editCategory, setEditCategory] = useState('')
  const [editGender, setEditGender] = useState('')
  const [editSize, setEditSize] = useState('')
  const [editColor, setEditColor] = useState('')
  const [editFit, setEditFit] = useState('')
  const [editLength, setEditLength] = useState('')

  const [showVariationForm, setShowVariationForm] = useState(false)
  const [variationName, setVariationName] = useState('')
  const [variationDescription, setVariationDescription] = useState('')

  const [showOfferForm, setShowOfferForm] = useState(false)
  const [newOffer, setNewOffer] = useState({
    supplier_id: 0,
    price: 0,
    currency: 'USD',
    lead_time_days: 0,
    moq: 0,
  })
  const [showCreateSupplierForm, setShowCreateSupplierForm] = useState(false)
  const [newSupplier, setNewSupplier] = useState({
    name: '',
    contact_email: '',
    contact_phone: '',
  })
  const [editingOfferId, setEditingOfferId] = useState<number | null>(null)
  const [editingOffer, setEditingOffer] = useState({
    supplier_id: 0,
    price: 0,
    currency: 'USD',
    lead_time_days: 0,
    moq: 0,
    status: 'PENDING',
  })

  const [showMaterialForm, setShowMaterialForm] = useState(false)
  const [newMaterialName, setNewMaterialName] = useState('')
  const [editingMaterialId, setEditingMaterialId] = useState<number | null>(null)
  const [editingMaterialName, setEditingMaterialName] = useState('')

  const [showAttributeForm, setShowAttributeForm] = useState(false)
  const [newAttributeName, setNewAttributeName] = useState('')
  const [editingAttributeId, setEditingAttributeId] = useState<number | null>(null)
  const [editingAttributeName, setEditingAttributeName] = useState('')

  // Tooltip timeout refs to prevent quick disappearance
  const materialTooltipTimeouts = useRef<{ [key: number]: ReturnType<typeof setTimeout> }>({})
  const attributeTooltipTimeouts = useRef<{ [key: number]: ReturnType<typeof setTimeout> }>({})
  const offerTooltipTimeouts = useRef<{ [key: number]: ReturnType<typeof setTimeout> }>({})

  const loadData = async (showLoading = true) => {
    if (!id) return
    if (showLoading) {
      setLoading(true)
    } else {
      setIsRefreshing(true)
    }
    setError(null)
    try {
      const garmentResponse = await garmentAPI.get(parseInt(id))
      if (garmentResponse.error) {
        setError(garmentResponse.error.message)
        return
      }
      if (garmentResponse.data) {
        setGarment(garmentResponse.data)
        // Only update edit fields if not currently editing
        if (!editing) {
          setEditName(garmentResponse.data.name)
          setEditDescription(garmentResponse.data.description || '')
          setEditCategory(garmentResponse.data.category || '')
          setEditGender(garmentResponse.data.gender || '')
          setEditSize(garmentResponse.data.size || '')
          setEditColor(garmentResponse.data.color || '')
          setEditFit(garmentResponse.data.fit || '')
          setEditLength(garmentResponse.data.length || '')
        }
      }

      const [materialsRes, attributesRes, suppliersRes, offersRes, progressRes] =
        await Promise.all([
          materialAPI.list(),
          attributeAPI.list(),
          supplierAPI.list(),
          offerAPI.list(parseInt(id)),
          progressAPI.list(parseInt(id)),
        ])

      if (materialsRes.data) setMaterials(materialsRes.data.items)
      if (attributesRes.data) setAttributes(attributesRes.data.items)
      if (suppliersRes.data) setSuppliers(suppliersRes.data.items)
      if (offersRes.data) setOffers(offersRes.data)
      if (progressRes.data) setProgress(progressRes.data)
      
      setLastRefresh(new Date())
    } catch (err: any) {
      setError(err.message || 'Failed to load data')
    } finally {
      if (showLoading) {
        setLoading(false)
      } else {
        setIsRefreshing(false)
      }
    }
  }

  useEffect(() => {
    loadData()
  }, [id])

  // Auto-refresh every 30 seconds (only when not editing)
  useEffect(() => {
    if (editing || showVariationForm || showOfferForm || showCreateSupplierForm) return // Don't refresh while user is editing
    
    const interval = setInterval(() => {
      loadData(false) // Don't show loading spinner for background refresh
    }, 30000) // 30 seconds

    return () => clearInterval(interval)
  }, [id, editing, showVariationForm, showOfferForm, showCreateSupplierForm])

  const handleUpdate = async () => {
    if (!id) return
    try {
      const response = await garmentAPI.update(parseInt(id), {
        name: editName,
        description: editDescription,
        category: editCategory || undefined,
        gender: editGender || undefined,
        size: editSize || undefined,
        color: editColor || undefined,
        fit: editFit || undefined,
        length: editLength || undefined,
      })
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Garment updated successfully')
        setEditing(false)
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update garment')
    }
  }

  const handleTransition = async (toState: string) => {
    if (!id) return
    
    // Show confirmation modal for REBRANDING transition
    if (toState === 'REBRANDING') {
      setPendingTransitionState(toState)
      setShowRebrandingModal(true)
      return
    }
    
    await performTransition(toState)
  }

  const performTransition = async (toState: string) => {
    if (!id) return
    
    try {
      const response = await garmentAPI.transition(parseInt(id), toState)
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('State transitioned successfully')
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to transition state')
    }
  }

  const handleConfirmRebranding = () => {
    setShowRebrandingModal(false)
    if (pendingTransitionState) {
      performTransition(pendingTransitionState)
      setPendingTransitionState(null)
    }
  }

  const handleCancelRebranding = () => {
    setShowRebrandingModal(false)
    setPendingTransitionState(null)
  }

  const handleDelete = async () => {
    if (!id || !confirm('Are you sure you want to delete this garment?')) return
    try {
      const response = await garmentAPI.delete(parseInt(id))
      if (response.error) {
        setError(response.error.message)
      } else {
        navigate('/')
      }
    } catch (err: any) {
      setError(err.message || 'Failed to delete garment')
    }
  }

  const handleCreateVariation = async () => {
    if (!id) return
    try {
      const response = await garmentAPI.createVariation(parseInt(id), {
        name: variationName,
        description: variationDescription,
      })
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Variation created successfully')
        setShowVariationForm(false)
        setVariationName('')
        setVariationDescription('')
        navigate(`/garments/${response.data?.id}`)
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create variation')
    }
  }

  const handleUpdateMaterials = async (materialIds: number[]) => {
    if (!id) return
    try {
      const response = await garmentAPI.updateMaterials(parseInt(id), materialIds)
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Materials updated successfully')
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update materials')
    }
  }

  const handleUpdateAttributes = async (attributeIds: number[]) => {
    if (!id) return
    try {
      const response = await garmentAPI.updateAttributes(parseInt(id), attributeIds)
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Attributes updated successfully')
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update attributes')
    }
  }

  const handleCreateSupplier = async () => {
    if (!newSupplier.name.trim()) {
      setError('Supplier name is required')
      return
    }
    try {
      const response = await supplierAPI.create({
        name: newSupplier.name.trim(),
        contact_email: newSupplier.contact_email.trim() || undefined,
        contact_phone: newSupplier.contact_phone.trim() || undefined,
      })
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Supplier created successfully')
        // Refresh suppliers list
        const suppliersRes = await supplierAPI.list()
        if (suppliersRes.data) {
          setSuppliers(suppliersRes.data.items)
          // Auto-select the newly created supplier
          if (response.data) {
            setNewOffer({ ...newOffer, supplier_id: response.data.id })
          }
        }
        // Close the form and reset
        setShowCreateSupplierForm(false)
        setNewSupplier({ name: '', contact_email: '', contact_phone: '' })
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create supplier')
    }
  }

  const handleCreateOffer = async () => {
    if (!id) return
    try {
      const response = await offerAPI.create(parseInt(id), {
        ...newOffer,
        supplier_id: newOffer.supplier_id,
      })
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Offer created successfully')
        setShowOfferForm(false)
        setNewOffer({
          supplier_id: 0,
          price: 0,
          currency: 'USD',
          lead_time_days: 0,
          moq: 0,
        })
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create offer')
    }
  }

  const handleEditOffer = (offer: SupplierOffer) => {
    setEditingOfferId(offer.id)
    setEditingOffer({
      supplier_id: offer.supplier_id,
      price: offer.price,
      currency: offer.currency,
      lead_time_days: offer.lead_time_days || 0,
      moq: offer.moq || 0,
      status: offer.status,
    })
    setShowOfferForm(false)
  }

  const handleUpdateOffer = async () => {
    if (!editingOfferId) return
    try {
      const response = await offerAPI.update(editingOfferId, {
        supplier_id: editingOffer.supplier_id,
        price: editingOffer.price,
        currency: editingOffer.currency,
        lead_time_days: editingOffer.lead_time_days,
        moq: editingOffer.moq,
        status: editingOffer.status,
      })
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Offer updated successfully')
        setEditingOfferId(null)
        setEditingOffer({
          supplier_id: 0,
          price: 0,
          currency: 'USD',
          lead_time_days: 0,
          moq: 0,
          status: 'PENDING',
        })
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update offer')
    }
  }

  const handleDeleteOffer = async (offerId: number, supplierName: string) => {
    if (!confirm(`Are you sure you want to delete the offer from ${supplierName}?`)) {
      return
    }
    try {
      const response = await offerAPI.delete(offerId)
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Offer deleted successfully')
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to delete offer')
    }
  }

  const handleCreateMaterial = async () => {
    if (!newMaterialName.trim()) {
      setError('Material name is required')
      return
    }
    try {
      const response = await materialAPI.create(newMaterialName.trim())
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Material created successfully')
        setShowMaterialForm(false)
        setNewMaterialName('')
        loadData() // Reload to get the new material in the list
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create material')
    }
  }

  const handleCreateAttribute = async () => {
    if (!newAttributeName.trim()) {
      setError('Attribute name is required')
      return
    }
    try {
      const response = await attributeAPI.create(newAttributeName.trim())
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Attribute created successfully')
        setShowAttributeForm(false)
        setNewAttributeName('')
        loadData() // Reload to get the new attribute in the list
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create attribute')
    }
  }

  const handleEditMaterial = (material: Material) => {
    setEditingMaterialId(material.id)
    setEditingMaterialName(material.name)
    setShowMaterialForm(false)
  }

  const handleSaveMaterial = async () => {
    if (!editingMaterialId || !editingMaterialName.trim()) {
      setError('Material name is required')
      return
    }
    try {
      const response = await materialAPI.update(editingMaterialId, editingMaterialName.trim())
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Material updated successfully')
        setEditingMaterialId(null)
        setEditingMaterialName('')
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update material')
    }
  }

  const handleDeleteMaterial = async (materialId: number, materialName: string) => {
    if (!confirm(`Are you sure you want to delete material "${materialName}"? This will remove it from all garments.`)) {
      return
    }
    try {
      const response = await materialAPI.delete(materialId)
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Material deleted successfully')
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to delete material')
    }
  }

  const handleEditAttribute = (attribute: Attribute) => {
    setEditingAttributeId(attribute.id)
    setEditingAttributeName(attribute.name)
    setShowAttributeForm(false)
  }

  const handleSaveAttribute = async () => {
    if (!editingAttributeId || !editingAttributeName.trim()) {
      setError('Attribute name is required')
      return
    }
    try {
      const response = await attributeAPI.update(editingAttributeId, editingAttributeName.trim())
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Attribute updated successfully')
        setEditingAttributeId(null)
        setEditingAttributeName('')
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update attribute')
    }
  }

  const handleDeleteAttribute = async (attributeId: number, attributeName: string) => {
    if (!confirm(`Are you sure you want to delete attribute "${attributeName}"? This will remove it from all garments.`)) {
      return
    }
    try {
      const response = await attributeAPI.delete(attributeId)
      if (response.error) {
        setError(response.error.message)
      } else {
        setSuccess('Attribute deleted successfully')
        loadData()
      }
    } catch (err: any) {
      setError(err.message || 'Failed to delete attribute')
    }
  }

  const getStateBadgeClass = (state: string) => {
    const stateLower = state.toLowerCase().replace('_', '-')
    return `badge badge-${stateLower}`
  }

  const formatLastRefresh = (date: Date) => {
    const now = new Date()
    const diff = Math.floor((now.getTime() - date.getTime()) / 1000)
    if (diff < 60) return `${diff}s ago`
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
    return date.toLocaleTimeString()
  }

  if (loading) return <div>Loading...</div>
  if (!garment) return <div>Garment not found</div>

  // Get valid next states from transition map
  const nextStates = STATE_TRANSITIONS[garment.lifecycle_state] || []

  return (
    <div>
      <div style={{ marginBottom: '15px' }}>
        <Link to="/" style={{ color: '#3498db', textDecoration: 'none', fontSize: '14px', display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
          ← Back to Main
        </Link>
      </div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h2 style={{ margin: 0 }}>{garment.name}</h2>
            <div style={{ fontSize: '12px', color: '#666', marginTop: '5px' }}>
              {isRefreshing && <span>Refreshing... </span>}
              <span>Last updated: {formatLastRefresh(lastRefresh)}</span>
            </div>
          </div>
          <div>
            {!editing ? (
              <>
                <button
                  className="btn btn-primary"
                  onClick={() => setEditing(true)}
                  style={{ marginRight: '10px' }}
                >
                  Edit
                </button>
                <button className="btn btn-danger" onClick={handleDelete}>
                  Delete
                </button>
              </>
            ) : (
              <>
                <button
                  className="btn btn-primary"
                  onClick={handleUpdate}
                  style={{ marginRight: '10px' }}
                >
                  Save
                </button>
                <button
                  className="btn btn-secondary"
                  onClick={() => {
                    setEditing(false)
                    setEditName(garment.name)
                    setEditDescription(garment.description || '')
                    setEditCategory(garment.category || '')
                    setEditGender(garment.gender || '')
                    setEditSize(garment.size || '')
                    setEditColor(garment.color || '')
                    setEditFit(garment.fit || '')
                    setEditLength(garment.length || '')
                  }}
                >
                  Cancel
                </button>
              </>
            )}
          </div>
        </div>

        {error && <div className="error">{error}</div>}
        {success && <div className="success">{success}</div>}

        {editing ? (
          <div>
            <div className="form-group">
              <label>Name</label>
              <input
                type="text"
                value={editName}
                onChange={(e) => setEditName(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea
                value={editDescription}
                onChange={(e) => setEditDescription(e.target.value)}
              />
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginTop: '15px' }}>
              <div className="form-group">
                <label>Category</label>
                <select
                  value={editCategory}
                  onChange={(e) => setEditCategory(e.target.value)}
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
                <label>Gender</label>
                <select
                  value={editGender}
                  onChange={(e) => setEditGender(e.target.value)}
                >
                  <option value="">Select gender</option>
                  <option value="Men">Men</option>
                  <option value="Women">Women</option>
                  <option value="Unisex">Unisex</option>
                </select>
              </div>
              <div className="form-group">
                <label>Size</label>
                <input
                  type="text"
                  value={editSize}
                  onChange={(e) => setEditSize(e.target.value)}
                  placeholder="XS, S, M, L, XL, or numeric"
                />
              </div>
              <div className="form-group">
                <label>Color</label>
                <input
                  type="text"
                  value={editColor}
                  onChange={(e) => setEditColor(e.target.value)}
                  placeholder="Enter color"
                />
              </div>
              <div className="form-group">
                <label>Fit</label>
                <select
                  value={editFit}
                  onChange={(e) => setEditFit(e.target.value)}
                >
                  <option value="">Select fit</option>
                  <option value="Slim">Slim</option>
                  <option value="Regular">Regular</option>
                  <option value="Oversized">Oversized</option>
                </select>
              </div>
              <div className="form-group">
                <label>Length</label>
                <select
                  value={editLength}
                  onChange={(e) => setEditLength(e.target.value)}
                >
                  <option value="">Select length</option>
                  <option value="Short">Short</option>
                  <option value="Regular">Regular</option>
                  <option value="Long">Long</option>
                </select>
              </div>
            </div>
          </div>
        ) : (
          <div>
            <p>
              <strong>Description:</strong> {garment.description || 'N/A'}
            </p>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginTop: '10px' }}>
              <p>
                <strong>Category:</strong> {garment.category || 'N/A'}
              </p>
              <p>
                <strong>Gender:</strong> {garment.gender || 'N/A'}
              </p>
              <p>
                <strong>Size:</strong> {garment.size || 'N/A'}
              </p>
              <p>
                <strong>Color:</strong> {garment.color || 'N/A'}
              </p>
              <p>
                <strong>Fit:</strong> {garment.fit || 'N/A'}
              </p>
              <p>
                <strong>Length:</strong> {garment.length || 'N/A'}
              </p>
            </div>
            <p style={{ marginTop: '10px' }}>
              <strong>State:</strong>{' '}
              <span className={getStateBadgeClass(garment.lifecycle_state)}>
                {garment.lifecycle_state}
              </span>
            </p>
            {garment.base_garment_id && (
              <p>
                <strong>Variation of:</strong> Garment #{garment.base_garment_id}
              </p>
            )}
          </div>
        )}

        <div style={{ marginTop: '20px' }}>
          <h3>Lifecycle Transition</h3>
          {nextStates.length > 0 ? (
            <button
              className="btn btn-primary"
              onClick={() => handleTransition(nextStates[0])}
            >
              Transition to {nextStates[0]}
            </button>
          ) : (
            <p>No further transitions available</p>
          )}
        </div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
          <h3>Materials</h3>
          <button
            className="btn btn-primary"
            onClick={() => setShowMaterialForm(!showMaterialForm)}
            style={{ padding: '6px 12px', fontSize: '13px' }}
          >
            {showMaterialForm ? '✕ Cancel' : '+ Add Material'}
          </button>
        </div>

        {showMaterialForm && (
          <div style={{ marginBottom: '20px', padding: '15px', backgroundColor: '#f8f9fa', borderRadius: '6px', border: '1px solid #e0e0e0' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'flex-end' }}>
              <div style={{ flex: 1 }}>
                <label style={{ display: 'block', marginBottom: '5px', fontSize: '13px', fontWeight: 500 }}>Material Name</label>
                <input
                  type="text"
                  value={newMaterialName}
                  onChange={(e) => setNewMaterialName(e.target.value)}
                  placeholder="e.g., Cotton, Polyester, Wool"
                  onKeyPress={(e) => e.key === 'Enter' && handleCreateMaterial()}
                  style={{ width: '100%', padding: '8px', borderRadius: '4px', border: '1px solid #ddd' }}
                />
              </div>
              <button className="btn btn-primary" onClick={handleCreateMaterial} style={{ padding: '8px 16px' }}>
                Add
              </button>
            </div>
          </div>
        )}

        {editingMaterialId && (
          <div style={{ marginBottom: '20px', padding: '15px', backgroundColor: '#fff9e6', borderRadius: '6px', border: '1px solid #ffc107' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'flex-end' }}>
              <div style={{ flex: 1 }}>
                <label style={{ display: 'block', marginBottom: '5px', fontSize: '13px', fontWeight: 500 }}>Edit Material</label>
                <input
                  type="text"
                  value={editingMaterialName}
                  onChange={(e) => setEditingMaterialName(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSaveMaterial()}
                  style={{ width: '100%', padding: '8px', borderRadius: '4px', border: '1px solid #ffc107' }}
                />
              </div>
              <button className="btn btn-primary" onClick={handleSaveMaterial} style={{ padding: '8px 16px', marginRight: '5px' }}>
                Save
              </button>
              <button
                className="btn btn-secondary"
                onClick={() => {
                  setEditingMaterialId(null)
                  setEditingMaterialName('')
                }}
                style={{ padding: '8px 16px' }}
              >
                Cancel
              </button>
            </div>
          </div>
        )}

        <div style={{ marginBottom: '15px' }}>
          <div style={{ fontSize: '13px', fontWeight: 500, marginBottom: '10px', color: '#555' }}>
            Selected Materials:
          </div>
          {garment.materials && garment.materials.length > 0 ? (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '15px' }}>
              {garment.materials.map((m) => (
                <span
                  key={m.id}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    padding: '6px 12px',
                    backgroundColor: '#3498db',
                    color: 'white',
                    borderRadius: '20px',
                    fontSize: '13px',
                    fontWeight: 500,
                  }}
                >
                  {m.name}
                </span>
              ))}
            </div>
          ) : (
            <p style={{ fontSize: '13px', color: '#999', fontStyle: 'italic', marginBottom: '15px' }}>No materials selected</p>
          )}
        </div>

        <div>
          <div style={{ fontSize: '13px', fontWeight: 500, marginBottom: '10px', color: '#555' }}>
            Available Materials:
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '15px' }}>
            {materials.map((m) => {
              const isSelected = garment.materials?.some((gm) => gm.id === m.id) || false
              return (
                <div
                  key={m.id}
                  style={{
                    position: 'relative',
                    display: 'inline-flex',
                  }}
                  onMouseEnter={(e) => {
                    // Clear any pending hide timeout
                    if (materialTooltipTimeouts.current[m.id]) {
                      clearTimeout(materialTooltipTimeouts.current[m.id])
                      delete materialTooltipTimeouts.current[m.id]
                    }
                    const tooltip = e.currentTarget.querySelector('.material-tooltip') as HTMLElement
                    if (tooltip) tooltip.style.display = 'flex'
                  }}
                  onMouseLeave={(e) => {
                    const tooltip = e.currentTarget.querySelector('.material-tooltip') as HTMLElement
                    // Add delay before hiding
                    materialTooltipTimeouts.current[m.id] = setTimeout(() => {
                      if (tooltip) tooltip.style.display = 'none'
                      delete materialTooltipTimeouts.current[m.id]
                    }, 200)
                  }}
                >
                  <button
                    onClick={() => {
                      const currentIds = garment.materials?.map((gm) => gm.id) || []
                      if (isSelected) {
                        handleUpdateMaterials(currentIds.filter((id) => id !== m.id))
                      } else {
                        handleUpdateMaterials([...currentIds, m.id])
                      }
                    }}
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                      padding: '8px 14px',
                      backgroundColor: isSelected ? '#27ae60' : '#ecf0f1',
                      color: isSelected ? 'white' : '#2c3e50',
                      border: isSelected ? 'none' : '1px solid #bdc3c7',
                      borderRadius: '20px',
                      fontSize: '13px',
                      fontWeight: 500,
                      cursor: 'pointer',
                      transition: 'all 0.2s',
                    }}
                    onMouseEnter={(e) => {
                      if (!isSelected) {
                        e.currentTarget.style.backgroundColor = '#d5dbdb'
                      }
                    }}
                    onMouseLeave={(e) => {
                      if (!isSelected) {
                        e.currentTarget.style.backgroundColor = '#ecf0f1'
                      }
                    }}
                  >
                    {isSelected ? '✓' : '+'} {m.name}
                  </button>
                  <div
                    className="material-tooltip"
                    style={{
                      display: 'none',
                      position: 'absolute',
                      top: '100%',
                      left: '50%',
                      transform: 'translateX(-50%)',
                      marginTop: '2px',
                      backgroundColor: 'white',
                      border: '1px solid #ddd',
                      borderRadius: '6px',
                      boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
                      padding: '4px',
                      zIndex: 1000,
                      gap: '4px',
                      alignItems: 'center',
                    }}
                    onMouseEnter={(e) => {
                      // Clear any pending hide timeout
                      if (materialTooltipTimeouts.current[m.id]) {
                        clearTimeout(materialTooltipTimeouts.current[m.id])
                        delete materialTooltipTimeouts.current[m.id]
                      }
                      e.currentTarget.style.display = 'flex'
                    }}
                    onMouseLeave={(e) => {
                      // Add delay before hiding
                      materialTooltipTimeouts.current[m.id] = setTimeout(() => {
                        e.currentTarget.style.display = 'none'
                        delete materialTooltipTimeouts.current[m.id]
                      }, 200)
                    }}
                  >
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleEditMaterial(m)
                      }}
                      disabled={editingMaterialId === m.id}
                      style={{
                        padding: '6px 10px',
                        fontSize: '12px',
                        backgroundColor: editingMaterialId === m.id ? '#f0f0f0' : '#3498db',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: editingMaterialId === m.id ? 'not-allowed' : 'pointer',
                        whiteSpace: 'nowrap',
                      }}
                      title="Edit"
                    >
                      ✎ Edit
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleDeleteMaterial(m.id, m.name)
                      }}
                      disabled={!!editingMaterialId}
                      style={{
                        padding: '6px 10px',
                        fontSize: '12px',
                        backgroundColor: editingMaterialId ? '#f0f0f0' : '#e74c3c',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: editingMaterialId ? 'not-allowed' : 'pointer',
                        whiteSpace: 'nowrap',
                      }}
                      title="Delete"
                    >
                      × Delete
                    </button>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
          <h3>Attributes</h3>
          <button
            className="btn btn-primary"
            onClick={() => setShowAttributeForm(!showAttributeForm)}
            style={{ padding: '6px 12px', fontSize: '13px' }}
          >
            {showAttributeForm ? '✕ Cancel' : '+ Add Attribute'}
          </button>
        </div>

        {showAttributeForm && (
          <div style={{ marginBottom: '20px', padding: '15px', backgroundColor: '#f8f9fa', borderRadius: '6px', border: '1px solid #e0e0e0' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'flex-end' }}>
              <div style={{ flex: 1 }}>
                <label style={{ display: 'block', marginBottom: '5px', fontSize: '13px', fontWeight: 500 }}>Attribute Name</label>
                <input
                  type="text"
                  value={newAttributeName}
                  onChange={(e) => setNewAttributeName(e.target.value)}
                  placeholder="e.g., Waterproof, Stretch, Breathable"
                  onKeyPress={(e) => e.key === 'Enter' && handleCreateAttribute()}
                  style={{ width: '100%', padding: '8px', borderRadius: '4px', border: '1px solid #ddd' }}
                />
              </div>
              <button className="btn btn-primary" onClick={handleCreateAttribute} style={{ padding: '8px 16px' }}>
                Add
              </button>
            </div>
          </div>
        )}

        {editingAttributeId && (
          <div style={{ marginBottom: '20px', padding: '15px', backgroundColor: '#fff9e6', borderRadius: '6px', border: '1px solid #ffc107' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'flex-end' }}>
              <div style={{ flex: 1 }}>
                <label style={{ display: 'block', marginBottom: '5px', fontSize: '13px', fontWeight: 500 }}>Edit Attribute</label>
                <input
                  type="text"
                  value={editingAttributeName}
                  onChange={(e) => setEditingAttributeName(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSaveAttribute()}
                  style={{ width: '100%', padding: '8px', borderRadius: '4px', border: '1px solid #ffc107' }}
                />
              </div>
              <button className="btn btn-primary" onClick={handleSaveAttribute} style={{ padding: '8px 16px', marginRight: '5px' }}>
                Save
              </button>
              <button
                className="btn btn-secondary"
                onClick={() => {
                  setEditingAttributeId(null)
                  setEditingAttributeName('')
                }}
                style={{ padding: '8px 16px' }}
              >
                Cancel
              </button>
            </div>
          </div>
        )}

        <div style={{ marginBottom: '15px' }}>
          <div style={{ fontSize: '13px', fontWeight: 500, marginBottom: '10px', color: '#555' }}>
            Selected Attributes:
          </div>
          {garment.attributes && garment.attributes.length > 0 ? (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '15px' }}>
              {garment.attributes.map((a) => (
                <span
                  key={a.id}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    padding: '6px 12px',
                    backgroundColor: '#9b59b6',
                    color: 'white',
                    borderRadius: '20px',
                    fontSize: '13px',
                    fontWeight: 500,
                  }}
                >
                  {a.name}
                </span>
              ))}
            </div>
          ) : (
            <p style={{ fontSize: '13px', color: '#999', fontStyle: 'italic', marginBottom: '15px' }}>No attributes selected</p>
          )}
        </div>

        <div>
          <div style={{ fontSize: '13px', fontWeight: 500, marginBottom: '10px', color: '#555' }}>
            Available Attributes:
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '15px' }}>
            {attributes.map((a) => {
              const isSelected = garment.attributes?.some((ga) => ga.id === a.id) || false
              return (
                <div
                  key={a.id}
                  style={{
                    position: 'relative',
                    display: 'inline-flex',
                  }}
                  onMouseEnter={(e) => {
                    // Clear any pending hide timeout
                    if (attributeTooltipTimeouts.current[a.id]) {
                      clearTimeout(attributeTooltipTimeouts.current[a.id])
                      delete attributeTooltipTimeouts.current[a.id]
                    }
                    const tooltip = e.currentTarget.querySelector('.attribute-tooltip') as HTMLElement
                    if (tooltip) tooltip.style.display = 'flex'
                  }}
                  onMouseLeave={(e) => {
                    const tooltip = e.currentTarget.querySelector('.attribute-tooltip') as HTMLElement
                    // Add delay before hiding
                    attributeTooltipTimeouts.current[a.id] = setTimeout(() => {
                      if (tooltip) tooltip.style.display = 'none'
                      delete attributeTooltipTimeouts.current[a.id]
                    }, 200)
                  }}
                >
                  <button
                    onClick={() => {
                      const currentIds = garment.attributes?.map((ga) => ga.id) || []
                      if (isSelected) {
                        handleUpdateAttributes(currentIds.filter((id) => id !== a.id))
                      } else {
                        handleUpdateAttributes([...currentIds, a.id])
                      }
                    }}
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                      padding: '8px 14px',
                      backgroundColor: isSelected ? '#27ae60' : '#ecf0f1',
                      color: isSelected ? 'white' : '#2c3e50',
                      border: isSelected ? 'none' : '1px solid #bdc3c7',
                      borderRadius: '20px',
                      fontSize: '13px',
                      fontWeight: 500,
                      cursor: 'pointer',
                      transition: 'all 0.2s',
                    }}
                    onMouseEnter={(e) => {
                      if (!isSelected) {
                        e.currentTarget.style.backgroundColor = '#d5dbdb'
                      }
                    }}
                    onMouseLeave={(e) => {
                      if (!isSelected) {
                        e.currentTarget.style.backgroundColor = '#ecf0f1'
                      }
                    }}
                  >
                    {isSelected ? '✓' : '+'} {a.name}
                  </button>
                  <div
                    className="attribute-tooltip"
                    style={{
                      display: 'none',
                      position: 'absolute',
                      top: '100%',
                      left: '50%',
                      transform: 'translateX(-50%)',
                      marginTop: '2px',
                      backgroundColor: 'white',
                      border: '1px solid #ddd',
                      borderRadius: '6px',
                      boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
                      padding: '4px',
                      zIndex: 1000,
                      gap: '4px',
                      alignItems: 'center',
                    }}
                    onMouseEnter={(e) => {
                      // Clear any pending hide timeout
                      if (attributeTooltipTimeouts.current[a.id]) {
                        clearTimeout(attributeTooltipTimeouts.current[a.id])
                        delete attributeTooltipTimeouts.current[a.id]
                      }
                      e.currentTarget.style.display = 'flex'
                    }}
                    onMouseLeave={(e) => {
                      // Add delay before hiding
                      attributeTooltipTimeouts.current[a.id] = setTimeout(() => {
                        e.currentTarget.style.display = 'none'
                        delete attributeTooltipTimeouts.current[a.id]
                      }, 200)
                    }}
                  >
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleEditAttribute(a)
                      }}
                      disabled={editingAttributeId === a.id}
                      style={{
                        padding: '6px 10px',
                        fontSize: '12px',
                        backgroundColor: editingAttributeId === a.id ? '#f0f0f0' : '#9b59b6',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: editingAttributeId === a.id ? 'not-allowed' : 'pointer',
                        whiteSpace: 'nowrap',
                      }}
                      title="Edit"
                    >
                      ✎ Edit
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleDeleteAttribute(a.id, a.name)
                      }}
                      disabled={!!editingAttributeId}
                      style={{
                        padding: '6px 10px',
                        fontSize: '12px',
                        backgroundColor: editingAttributeId ? '#f0f0f0' : '#e74c3c',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: editingAttributeId ? 'not-allowed' : 'pointer',
                        whiteSpace: 'nowrap',
                      }}
                      title="Delete"
                    >
                      × Delete
                    </button>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
          <h3>Variations</h3>
          <button
            className="btn btn-primary"
            onClick={() => setShowVariationForm(!showVariationForm)}
          >
            Create Variation
          </button>
        </div>
        {showVariationForm && (
          <div style={{ marginTop: '15px', padding: '15px', backgroundColor: '#f8f9fa', borderRadius: '4px' }}>
            <div className="form-group">
              <label>Variation Name</label>
              <input
                type="text"
                value={variationName}
                onChange={(e) => setVariationName(e.target.value)}
                placeholder="Enter variation name"
              />
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea
                value={variationDescription}
                onChange={(e) => setVariationDescription(e.target.value)}
                placeholder="Enter description (optional)"
              />
            </div>
            <button className="btn btn-primary" onClick={handleCreateVariation}>
              Create
            </button>
            <button
              className="btn btn-secondary"
              onClick={() => setShowVariationForm(false)}
              style={{ marginLeft: '10px' }}
            >
              Cancel
            </button>
          </div>
        )}
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
          <h3>Supplier Offers</h3>
          <button
            className="btn btn-primary"
            onClick={() => setShowOfferForm(!showOfferForm)}
          >
            Add Offer
          </button>
        </div>
        {showOfferForm && (
          <div style={{ marginTop: '15px', padding: '15px', backgroundColor: '#f8f9fa', borderRadius: '4px' }}>
            <div className="form-group">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '5px' }}>
                <label style={{ margin: 0 }}>Supplier</label>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowCreateSupplierForm(!showCreateSupplierForm)}
                  style={{ padding: '5px 10px', fontSize: '12px' }}
                >
                  {showCreateSupplierForm ? 'Cancel' : '+ New Supplier'}
                </button>
              </div>
              {showCreateSupplierForm ? (
                <div style={{ padding: '15px', backgroundColor: 'white', borderRadius: '4px', border: '1px solid #ddd', marginBottom: '15px' }}>
                  <h4 style={{ marginTop: 0, marginBottom: '15px', fontSize: '14px' }}>Create New Supplier</h4>
                  <div className="form-group">
                    <label>Name *</label>
                    <input
                      type="text"
                      value={newSupplier.name}
                      onChange={(e) => setNewSupplier({ ...newSupplier, name: e.target.value })}
                      placeholder="Supplier name"
                    />
                  </div>
                  <div className="form-group">
                    <label>Contact Email</label>
                    <input
                      type="email"
                      value={newSupplier.contact_email}
                      onChange={(e) => setNewSupplier({ ...newSupplier, contact_email: e.target.value })}
                      placeholder="email@example.com"
                    />
                  </div>
                  <div className="form-group">
                    <label>Contact Phone</label>
                    <input
                      type="text"
                      value={newSupplier.contact_phone}
                      onChange={(e) => setNewSupplier({ ...newSupplier, contact_phone: e.target.value })}
                      placeholder="+1 234 567 8900"
                    />
                  </div>
                  <button
                    className="btn btn-primary"
                    onClick={handleCreateSupplier}
                    style={{ padding: '8px 16px', fontSize: '14px' }}
                  >
                    Create Supplier
                  </button>
                </div>
              ) : (
                <select
                  value={newOffer.supplier_id}
                  onChange={(e) =>
                    setNewOffer({ ...newOffer, supplier_id: parseInt(e.target.value) })
                  }
                >
                  <option value={0}>Select supplier</option>
                  {suppliers.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              )}
            </div>
            <div className="form-group">
              <label>Price</label>
              <input
                type="number"
                step="0.01"
                value={newOffer.price}
                onChange={(e) =>
                  setNewOffer({ ...newOffer, price: parseFloat(e.target.value) })
                }
              />
            </div>
            <div className="form-group">
              <label>Currency</label>
              <input
                type="text"
                value={newOffer.currency}
                onChange={(e) =>
                  setNewOffer({ ...newOffer, currency: e.target.value })
                }
              />
            </div>
            <div className="form-group">
              <label>Lead Time (days)</label>
              <input
                type="number"
                value={newOffer.lead_time_days}
                onChange={(e) =>
                  setNewOffer({
                    ...newOffer,
                    lead_time_days: parseInt(e.target.value),
                  })
                }
              />
            </div>
            <div className="form-group">
              <label>MOQ (Minimum Order Quantity)</label>
              <input
                type="number"
                value={newOffer.moq}
                onChange={(e) =>
                  setNewOffer({ ...newOffer, moq: parseInt(e.target.value) })
                }
              />
            </div>
            <button className="btn btn-primary" onClick={handleCreateOffer}>
              Create Offer
            </button>
            <button
              className="btn btn-secondary"
              onClick={() => setShowOfferForm(false)}
              style={{ marginLeft: '10px' }}
            >
              Cancel
            </button>
          </div>
        )}
        {editingOfferId && (
          <div style={{ marginBottom: '20px', padding: '15px', backgroundColor: '#fff9e6', borderRadius: '6px', border: '1px solid #ffc107' }}>
            <h4 style={{ marginTop: 0, marginBottom: '15px' }}>Edit Offer</h4>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px' }}>
              <div className="form-group">
                <label>Supplier</label>
                <select
                  value={editingOffer.supplier_id}
                  onChange={(e) =>
                    setEditingOffer({ ...editingOffer, supplier_id: parseInt(e.target.value) })
                  }
                >
                  <option value={0}>Select supplier</option>
                  {suppliers.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Status</label>
                <select
                  value={editingOffer.status}
                  onChange={(e) =>
                    setEditingOffer({ ...editingOffer, status: e.target.value })
                  }
                >
                  <option value="DRAFT">DRAFT</option>
                  <option value="PENDING">PENDING</option>
                  <option value="SUBMITTED">SUBMITTED</option>
                  <option value="ACCEPTED">ACCEPTED</option>
                  <option value="REJECTED">REJECTED</option>
                </select>
              </div>
              <div className="form-group">
                <label>Price</label>
                <input
                  type="number"
                  step="0.01"
                  value={editingOffer.price}
                  onChange={(e) =>
                    setEditingOffer({ ...editingOffer, price: parseFloat(e.target.value) })
                  }
                />
              </div>
              <div className="form-group">
                <label>Currency</label>
                <input
                  type="text"
                  value={editingOffer.currency}
                  onChange={(e) =>
                    setEditingOffer({ ...editingOffer, currency: e.target.value })
                  }
                />
              </div>
              <div className="form-group">
                <label>Lead Time (days)</label>
                <input
                  type="number"
                  value={editingOffer.lead_time_days}
                  onChange={(e) =>
                    setEditingOffer({
                      ...editingOffer,
                      lead_time_days: parseInt(e.target.value),
                    })
                  }
                />
              </div>
              <div className="form-group">
                <label>MOQ (Minimum Order Quantity)</label>
                <input
                  type="number"
                  value={editingOffer.moq}
                  onChange={(e) =>
                    setEditingOffer({ ...editingOffer, moq: parseInt(e.target.value) })
                  }
                />
              </div>
            </div>
            <div style={{ marginTop: '15px', display: 'flex', gap: '10px' }}>
              <button className="btn btn-primary" onClick={handleUpdateOffer}>
                Save Changes
              </button>
              <button
                className="btn btn-secondary"
                onClick={() => {
                  setEditingOfferId(null)
                  setEditingOffer({
                    supplier_id: 0,
                    price: 0,
                    currency: 'USD',
                    lead_time_days: 0,
                    moq: 0,
                    status: 'PENDING',
                  })
                }}
              >
                Cancel
              </button>
            </div>
          </div>
        )}
        {offers.length > 0 ? (
          <table className="table" style={{ marginTop: '15px' }}>
            <thead>
              <tr>
                <th>Supplier</th>
                <th>Price</th>
                <th>Lead Time</th>
                <th>MOQ</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {offers.map((offer) => (
                <tr
                  key={offer.id}
                  style={{
                    position: 'relative',
                  }}
                  onMouseEnter={(e) => {
                    // Clear any pending hide timeout
                    if (offerTooltipTimeouts.current[offer.id]) {
                      clearTimeout(offerTooltipTimeouts.current[offer.id])
                      delete offerTooltipTimeouts.current[offer.id]
                    }
                    const tooltip = e.currentTarget.querySelector('.offer-tooltip') as HTMLElement
                    if (tooltip) tooltip.style.display = 'flex'
                  }}
                  onMouseLeave={(e) => {
                    const tooltip = e.currentTarget.querySelector('.offer-tooltip') as HTMLElement
                    // Add delay before hiding
                    offerTooltipTimeouts.current[offer.id] = setTimeout(() => {
                      if (tooltip) tooltip.style.display = 'none'
                      delete offerTooltipTimeouts.current[offer.id]
                    }, 200)
                  }}
                >
                  <td>{offer.supplier_name}</td>
                  <td>
                    {offer.currency} {offer.price.toFixed(2)}
                  </td>
                  <td>{offer.lead_time_days || '-'} days</td>
                  <td>{offer.moq || '-'}</td>
                  <td>{offer.status}</td>
                  <td style={{ position: 'relative' }}>
                    <div
                      className="offer-tooltip"
                      style={{
                        display: 'none',
                        position: 'absolute',
                        top: '100%',
                        right: 0,
                        marginTop: '2px',
                        backgroundColor: 'white',
                        border: '1px solid #ddd',
                        borderRadius: '6px',
                        boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
                        padding: '4px',
                        zIndex: 1000,
                        gap: '4px',
                        alignItems: 'center',
                      }}
                      onMouseEnter={(e) => {
                        // Clear any pending hide timeout
                        if (offerTooltipTimeouts.current[offer.id]) {
                          clearTimeout(offerTooltipTimeouts.current[offer.id])
                          delete offerTooltipTimeouts.current[offer.id]
                        }
                        e.currentTarget.style.display = 'flex'
                      }}
                      onMouseLeave={(e) => {
                        // Add delay before hiding
                        offerTooltipTimeouts.current[offer.id] = setTimeout(() => {
                          e.currentTarget.style.display = 'none'
                          delete offerTooltipTimeouts.current[offer.id]
                        }, 200)
                      }}
                    >
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          handleEditOffer(offer)
                        }}
                        disabled={editingOfferId === offer.id}
                        style={{
                          padding: '6px 10px',
                          fontSize: '12px',
                          backgroundColor: editingOfferId === offer.id ? '#f0f0f0' : '#3498db',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: editingOfferId === offer.id ? 'not-allowed' : 'pointer',
                          whiteSpace: 'nowrap',
                        }}
                        title="Edit"
                      >
                        ✎ Edit
                      </button>
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          handleDeleteOffer(offer.id, offer.supplier_name || 'Supplier')
                        }}
                        disabled={!!editingOfferId}
                        style={{
                          padding: '6px 10px',
                          fontSize: '12px',
                          backgroundColor: editingOfferId ? '#f0f0f0' : '#e74c3c',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: editingOfferId ? 'not-allowed' : 'pointer',
                          whiteSpace: 'nowrap',
                        }}
                        title="Delete"
                      >
                        × Delete
                      </button>
                    </div>
                    <span style={{ color: '#999', fontSize: '12px' }}>Hover for actions</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p>No offers yet</p>
        )}
      </div>

      <div className="card">
        <h3>Supplier Progress</h3>
        {progress.length > 0 ? (
          <div className="timeline">
            {progress.map((p) => (
              <div key={p.id} className="timeline-item">
                <h4>{p.supplier_name}</h4>
                <p>
                  <strong>State:</strong>{' '}
                  <span className={getStateBadgeClass(p.state)}>{p.state}</span>
                </p>
                {p.reason && (
                  <p>
                    <strong>Reason:</strong> {p.reason}
                  </p>
                )}
                <p style={{ fontSize: '12px', color: '#999' }}>
                  Updated: {new Date(p.updated_at).toLocaleString()}
                </p>
              </div>
            ))}
          </div>
        ) : (
          <p>No progress records yet</p>
        )}
      </div>

      {/* REBRANDING Confirmation Modal */}
      {showRebrandingModal && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.5)',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            zIndex: 1000,
          }}
          onClick={handleCancelRebranding}
        >
          <div
            style={{
              background: 'white',
              borderRadius: '8px',
              padding: '30px',
              maxWidth: '500px',
              width: '90%',
              boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <h3 style={{ margin: '0 0 15px 0', color: '#2c3e50' }}>
              Confirm REBRANDING Transition
            </h3>
            <p style={{ margin: '0 0 25px 0', color: '#666', lineHeight: '1.5' }}>
              Are you sure you want to move this garment to REBRANDING?
            </p>
            <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
              <button
                className="btn btn-secondary"
                onClick={handleCancelRebranding}
                style={{ padding: '10px 20px' }}
              >
                No
              </button>
              <button
                className="btn btn-primary"
                onClick={handleConfirmRebranding}
                style={{ padding: '10px 20px' }}
              >
                Yes, Move to REBRANDING
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default GarmentDetail

