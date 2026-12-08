import { useEffect, useState } from 'react'
import { KoleksiContext } from './koleksiContext.js'
import useApi from '../hooks/useApi.js'

export function KoleksiProvider({ children }) {
  const { request } = useApi()
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let aktif = true
    async function muat() {
      try {
        setLoading(true)
        setError(null)
        const data = await request('/items')
        if (aktif) {
          setItems(Array.isArray(data) ? data : [])
        }
      } catch (err) {
        if (aktif) {
          setError(err.message)
        }
      } finally {
        if (aktif) {
          setLoading(false)
        }
      }
    }
    muat()
    return () => {
      aktif = false
    }
  }, [request])

  const tambah = async (item) => {
    const baru = await request('/items', {
      method: 'POST',
      body: JSON.stringify(item),
    })
    setItems((lama) => [...lama, baru])
    return baru
  }

  const hapus = async (id) => {
    await request(`/items/${id}`, { method: 'DELETE' })
    setItems((lama) => lama.filter((item) => String(item.id) !== String(id)))
  }

  return (
    <KoleksiContext.Provider value={{ items, loading, error, tambah, hapus }}>
      {children}
    </KoleksiContext.Provider>
  )
}
