import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface APIResponse<T> {
  data: T | null
  error: {
    code: string
    message: string
    details: any
  } | null
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

export interface Garment {
  id: number
  name: string
  description?: string
  lifecycle_state: string
  base_garment_id?: number
  category?: string
  gender?: string
  size?: string
  color?: string
  fit?: string
  length?: string
  created_at: string
  updated_at: string
  materials?: Material[]
  attributes?: Attribute[]
  offer_status?: 'in_progress' | 'all_accepted' | null
}

export interface Material {
  id: number
  name: string
  created_at: string
}

export interface Attribute {
  id: number
  name: string
  created_at: string
}

export interface Supplier {
  id: number
  name: string
  contact_email?: string
  contact_phone?: string
  created_at: string
}

export interface SupplierOffer {
  id: number
  garment_id: number
  supplier_id: number
  supplier_name?: string
  price: number
  currency: string
  lead_time_days?: number
  moq?: number
  status: string
  created_at: string
  updated_at: string
}

export interface SupplierProgress {
  id: number
  garment_id: number
  supplier_id: number
  supplier_name?: string
  state: string
  reason?: string
  created_at: string
  updated_at: string
}

// Garment API
export const garmentAPI = {
  list: async (params?: {
    lifecycle_state?: string
    search?: string
    page?: number
    page_size?: number
  }): Promise<APIResponse<PaginatedResponse<Garment>>> => {
    const response = await apiClient.get('/garments', { params })
    return response.data
  },
  get: async (id: number): Promise<APIResponse<Garment>> => {
    const response = await apiClient.get(`/garments/${id}`)
    return response.data
  },
  create: async (data: {
    name: string
    description?: string
    lifecycle_state?: string
    base_garment_id?: number
    category?: string
    gender?: string
    size?: string
    color?: string
    fit?: string
    length?: string
  }): Promise<APIResponse<Garment>> => {
    const response = await apiClient.post('/garments', data)
    return response.data
  },
  update: async (
    id: number,
    data: {
      name?: string
      description?: string
      lifecycle_state?: string
      category?: string
      gender?: string
      size?: string
      color?: string
      fit?: string
      length?: string
    }
  ): Promise<APIResponse<Garment>> => {
    const response = await apiClient.put(`/garments/${id}`, data)
    return response.data
  },
  delete: async (id: number): Promise<APIResponse<null>> => {
    const response = await apiClient.delete(`/garments/${id}`)
    return response.data
  },
  transition: async (
    id: number,
    to_state: string
  ): Promise<APIResponse<Garment>> => {
    const response = await apiClient.post(`/garments/${id}/transition`, {
      to_state,
    })
    return response.data
  },
  createVariation: async (
    id: number,
    data: { name: string; description?: string }
  ): Promise<APIResponse<Garment>> => {
    const response = await apiClient.post(`/garments/${id}/variations`, data)
    return response.data
  },
  updateMaterials: async (
    id: number,
    material_ids: number[]
  ): Promise<APIResponse<Garment>> => {
    const response = await apiClient.put(`/garments/${id}/materials`, {
      material_ids,
    })
    return response.data
  },
  updateAttributes: async (
    id: number,
    attribute_ids: number[]
  ): Promise<APIResponse<Garment>> => {
    const response = await apiClient.put(`/garments/${id}/attributes`, {
      attribute_ids,
    })
    return response.data
  },
}

// Material API
export const materialAPI = {
  list: async (params?: {
    page?: number
    page_size?: number
  }): Promise<APIResponse<PaginatedResponse<Material>>> => {
    const response = await apiClient.get('/materials', { params })
    return response.data
  },
  create: async (name: string): Promise<APIResponse<Material>> => {
    const response = await apiClient.post('/materials', { name })
    return response.data
  },
  update: async (id: number, name: string): Promise<APIResponse<Material>> => {
    const response = await apiClient.put(`/materials/${id}`, { name })
    return response.data
  },
  delete: async (id: number): Promise<APIResponse<null>> => {
    const response = await apiClient.delete(`/materials/${id}`)
    return response.data
  },
}

// Attribute API
export const attributeAPI = {
  list: async (params?: {
    page?: number
    page_size?: number
  }): Promise<APIResponse<PaginatedResponse<Attribute>>> => {
    const response = await apiClient.get('/attributes', { params })
    return response.data
  },
  create: async (name: string): Promise<APIResponse<Attribute>> => {
    const response = await apiClient.post('/attributes', { name })
    return response.data
  },
  update: async (id: number, name: string): Promise<APIResponse<Attribute>> => {
    const response = await apiClient.put(`/attributes/${id}`, { name })
    return response.data
  },
  delete: async (id: number): Promise<APIResponse<null>> => {
    const response = await apiClient.delete(`/attributes/${id}`)
    return response.data
  },
}

// Supplier API
export const supplierAPI = {
  list: async (params?: {
    page?: number
    page_size?: number
  }): Promise<APIResponse<PaginatedResponse<Supplier>>> => {
    const response = await apiClient.get('/suppliers', { params })
    return response.data
  },
  create: async (data: {
    name: string
    contact_email?: string
    contact_phone?: string
  }): Promise<APIResponse<Supplier>> => {
    const response = await apiClient.post('/suppliers', data)
    return response.data
  },
}

// Offer API
export const offerAPI = {
  list: async (garment_id: number): Promise<APIResponse<SupplierOffer[]>> => {
    const response = await apiClient.get(`/garments/${garment_id}/offers`)
    return response.data
  },
  create: async (
    garment_id: number,
    data: {
      supplier_id: number
      price: number
      currency?: string
      lead_time_days?: number
      moq?: number
      status?: string
    }
  ): Promise<APIResponse<SupplierOffer>> => {
    const response = await apiClient.post(`/garments/${garment_id}/offers`, data)
    return response.data
  },
  update: async (
    offer_id: number,
    data: {
      supplier_id?: number
      price?: number
      currency?: string
      lead_time_days?: number
      moq?: number
      status?: string
    }
  ): Promise<APIResponse<SupplierOffer>> => {
    const response = await apiClient.put(`/offers/${offer_id}`, data)
    return response.data
  },
  delete: async (offer_id: number): Promise<APIResponse<null>> => {
    const response = await apiClient.delete(`/offers/${offer_id}`)
    return response.data
  },
}

// Progress API
export const progressAPI = {
  list: async (
    garment_id: number
  ): Promise<APIResponse<SupplierProgress[]>> => {
    const response = await apiClient.get(
      `/garments/${garment_id}/supplier-progress`
    )
    return response.data
  },
  create: async (
    garment_id: number,
    data: {
      supplier_id: number
      state: string
      reason?: string
    }
  ): Promise<APIResponse<SupplierProgress>> => {
    const response = await apiClient.post(
      `/garments/${garment_id}/supplier-progress`,
      data
    )
    return response.data
  },
  transition: async (
    progress_id: number,
    to_state: string,
    reason?: string
  ): Promise<APIResponse<SupplierProgress>> => {
    const response = await apiClient.post(
      `/supplier-progress/${progress_id}/transition`,
      { to_state, reason }
    )
    return response.data
  },
}

export default apiClient

