import { useCallback } from 'react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Custom hook untuk komunikasi HTTP dengan backend FastAPI
export default function useApi() {
  const request = useCallback(async (path, options = {}) => {
    const res = await fetch(`${API_URL}${path}`, {
      headers: {
        'Content-Type': 'application/json',
        ...(options.headers || {}),
      },
      ...options,
    })

    if (res.status === 204) {
      return null
    }

    const data = await res.json().catch(() => null)
    if (!res.ok) {
      let pesan = `Permintaan gagal (status ${res.status})`
      if (res.status === 422 && Array.isArray(data?.detail) && data.detail.length > 0) {
        pesan = data.detail[0].msg || pesan
      } else if (typeof data?.detail === 'string') {
        pesan = data.detail
      }
      const error = new Error(pesan)
      error.status = res.status
      error.detail = data?.detail
      throw error
    }

    return data
  }, [])

  return { request }
}
