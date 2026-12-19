const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options
  })
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`)
  return data
}

export const api = {
  list: (filters = {}) => {
    const params = new URLSearchParams()
    if (filters.status) params.set('status', filters.status)
    if (filters.category) params.set('category', filters.category)
    const suffix = params.toString() ? `?${params}` : ''
    return request(`/api/inquiries${suffix}`)
  },
  create: (payload) => request('/api/inquiries', { method: 'POST', body: JSON.stringify(payload) }),
  updateStatus: (id, status) => request(`/api/inquiries/${id}/status`, {
    method: 'PATCH', body: JSON.stringify({ status })
  })
}
