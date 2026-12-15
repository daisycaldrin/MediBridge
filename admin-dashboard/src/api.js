const API_URL = import.meta.env.VITE_API_URL

export async function apiRequest(path, options = {}) {
  const token = sessionStorage.getItem('adminToken')

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Token ${token}` } : {}),
      ...options.headers,
    },
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(data.detail || data.error || data.non_field_errors?.[0] || 'Request failed')
  }

  return data
}
