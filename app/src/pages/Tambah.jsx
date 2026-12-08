import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useApi from '../hooks/useApi.js'
import useKoleksi from '../hooks/useKoleksi.js'
import './Tambah.css'

const AWAL = {
  judul: '',
  kategori: '',
  daerahAsal: '',
  waktuMasak: '',
  tingkatKesulitan: '',
}

function hurufAwalBesar(teks) {
  if (!teks) return ''
  return teks.charAt(0).toUpperCase() + teks.slice(1).toLowerCase()
}

export default function Tambah() {
  const { tambah } = useKoleksi()
  const { request } = useApi()
  const navigate = useNavigate()
  const [form, setForm] = useState(AWAL)
  const [galat, setGalat] = useState('')
  const [menyimpan, setMenyimpan] = useState(false)

  // State fitur Saran AI
  const [memuatAi, setMemuatAi] = useState(false)
  const [galatAi, setGalatAi] = useState('')
  const [catatanAi, setCatatanAi] = useState('')
  const [dibuatAi, setDibuatAi] = useState(false)
  const pengontrolAiRef = useRef(null)

  const ubah = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const mintaSaranAi = async () => {
    if (form.judul.trim().length < 3) {
      setGalatAi('Isi judul minimal 3 karakter sebelum meminta saran AI.')
      return
    }
    setGalatAi('')
    setCatatanAi('')
    setMemuatAi(true)

    const controller = new AbortController()
    pengontrolAiRef.current = controller

    try {
      const saran = await request('/ai/saran-resep', {
        method: 'POST',
        body: JSON.stringify({
          judul: form.judul.trim(),
          daerahAsal: form.daerahAsal.trim(),
          waktuMasak: form.waktuMasak.trim(),
        }),
        signal: controller.signal,
      })

      setForm((lama) => ({
        ...lama,
        kategori: saran.kategori || lama.kategori,
        tingkatKesulitan: hurufAwalBesar(saran.tingkatKesulitan) || lama.tingkatKesulitan,
      }))
      setCatatanAi(saran.catatan || '')
      setDibuatAi(true)
    } catch (err) {
      if (err.name === 'AbortError') {
        setGalatAi('Permintaan saran AI dibatalkan.')
      } else {
        setGalatAi(err.message || 'Gagal meminta saran AI.')
      }
    } finally {
      setMemuatAi(false)
      pengontrolAiRef.current = null
    }
  }

  const batalSaranAi = () => {
    if (pengontrolAiRef.current) {
      pengontrolAiRef.current.abort()
    }
  }

  const simpan = async (e) => {
    e.preventDefault()
    if (form.judul.trim().length < 3) {
      setGalat('Judul wajib diisi, minimal 3 karakter.')
      return
    }
    try {
      setMenyimpan(true)
      setGalat('')
      await tambah({ ...form, judul: form.judul.trim() })
      navigate('/koleksi')
    } catch (err) {
      setGalat(err.message || 'Gagal menyimpan data ke server.')
    } finally {
      setMenyimpan(false)
    }
  }

  return (
    <form className="formulir" onSubmit={simpan} noValidate>
      <h1>Tambah Resep</h1>

      <label htmlFor="judul">Judul</label>
      <input id="judul" name="judul" value={form.judul} onChange={ubah} />
      {galat && <p role="alert">{galat}</p>}

      <div style={{ display: 'flex', gap: 8, alignItems: 'center', margin: '8px 0' }}>
        <button type="button" onClick={mintaSaranAi} disabled={memuatAi}>
          {memuatAi ? 'Meminta Saran AI...' : 'Beri Saran AI'}
        </button>
        {memuatAi && (
          <button type="button" onClick={batalSaranAi}>
            Batalkan
          </button>
        )}
        {dibuatAi && (
          <span
            style={{
              background: '#dbeafe',
              color: '#1e3a8a',
              padding: '2px 8px',
              borderRadius: 999,
              fontSize: '0.8rem',
              fontWeight: 600,
            }}
          >
            Dibuat AI
          </span>
        )}
      </div>

      {memuatAi && (
        <p role="status">Meminta saran AI (perkiraan 5–20 detik)...</p>
      )}
      {galatAi && <p role="alert">{galatAi}</p>}
      {catatanAi && (
        <p style={{ fontSize: '0.9rem', color: '#1e3a8a' }}>
          Saran AI (dapat diedit di kolom bawah): {catatanAi}
        </p>
      )}

      <label htmlFor="kategori">Kategori</label>
      <input id="kategori" name="kategori" value={form.kategori} onChange={ubah} />

      <label htmlFor="daerahAsal">Daerah Asal</label>
      <input id="daerahAsal" name="daerahAsal" value={form.daerahAsal} onChange={ubah} />

      <label htmlFor="waktuMasak">Waktu Masak</label>
      <input
        id="waktuMasak"
        name="waktuMasak"
        placeholder="Contoh: 45 menit"
        value={form.waktuMasak}
        onChange={ubah}
      />

      <label htmlFor="tingkatKesulitan">Tingkat Kesulitan</label>
      <select
        id="tingkatKesulitan"
        name="tingkatKesulitan"
        value={form.tingkatKesulitan}
        onChange={ubah}
      >
        <option value="">Pilih tingkat kesulitan</option>
        <option value="Mudah">Mudah</option>
        <option value="Sedang">Sedang</option>
        <option value="Sulit">Sulit</option>
      </select>

      <button type="submit" disabled={menyimpan}>
        {menyimpan ? 'Menyimpan...' : 'Simpan'}
      </button>
    </form>
  )
}
