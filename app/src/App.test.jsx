import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, expect, test, vi } from 'vitest'
import App from './App.jsx'
import JudulHalaman from './components/JudulHalaman.jsx'
import KotakPencarian from './components/KotakPencarian.jsx'
import KartuItem from './components/KartuItem.jsx'
import PesanStatus from './components/PesanStatus.jsx'
import { KoleksiProvider } from './context/KoleksiProvider.jsx'
import useKoleksi from './hooks/useKoleksi.js'
import Tambah from './pages/Tambah.jsx'

afterEach(() => {
  vi.restoreAllMocks()
})

// Test 1: Rute tidak dikenal menampilkan 404
test('rute tidak dikenal menampilkan 404', () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => [],
  })

  render(
    <MemoryRouter initialEntries={['/tidak-ada']}>
      <App />
    </MemoryRouter>,
  )

  expect(screen.getByRole('heading', { name: '404' })).toBeInTheDocument()
})

// Test 2: Judul halaman ditampilkan
test('JudulHalaman menampilkan judul dan deskripsi', () => {
  render(
    <JudulHalaman
      judul="Koleksi Resep"
      deskripsi="Daftar resep masakan Nusantara"
    />,
  )

  expect(screen.getByRole('heading', { name: 'Koleksi Resep' })).toBeInTheDocument()
  expect(screen.getByText('Daftar resep masakan Nusantara')).toBeInTheDocument()
})

// Test 3: Kotak pencarian menerima input
test('KotakPencarian mengirimkan perubahan nilai', () => {
  const onUbah = vi.fn()

  render(<KotakPencarian nilai="" onUbah={onUbah} />)

  fireEvent.change(screen.getByRole('searchbox'), {
    target: { value: 'Rendang' },
  })

  expect(onUbah).toHaveBeenCalledWith('Rendang')
})

// Test 4: Kartu resep menampilkan informasi dan tautan detail
test('KartuItem menampilkan judul resep dan tautan detail', () => {
  const item = {
    id: '1',
    judul: 'Rendang',
    kategori: 'Daging',
    daerahAsal: 'Sumatera Barat',
  }

  render(
    <MemoryRouter>
      <KartuItem item={item} />
    </MemoryRouter>,
  )

  expect(screen.getByRole('heading', { name: 'Rendang' })).toBeInTheDocument()
  expect(screen.getByText(/Sumatera Barat/)).toBeInTheDocument()
  expect(screen.getByRole('link', { name: 'Rendang' })).toHaveAttribute(
    'href',
    '/koleksi/1',
  )
})

// Test 5: PesanStatus menampilkan pesan informasi
test('PesanStatus menampilkan pesan dengan role status', () => {
  render(<PesanStatus>Memuat data...</PesanStatus>)

  expect(screen.getByRole('status')).toHaveTextContent('Memuat data...')
})

// Test 6: PesanStatus error menggunakan role alert
test('PesanStatus error menampilkan role alert', () => {
  render(<PesanStatus jenis="error">Gagal memuat data</PesanStatus>)

  expect(screen.getByRole('alert')).toHaveTextContent('Gagal memuat data')
})

// Test 7: KoleksiProvider memuat data dari API menggunakan fetch
function PengujiProvider() {
  const { items, loading, error } = useKoleksi()
  if (loading) return <p>Memuat...</p>
  if (error) return <p role="alert">{error}</p>
  return (
    <ul>
      {items.map((i) => (
        <li key={i.id}>{i.judul}</li>
      ))}
    </ul>
  )
}

test('KoleksiProvider memuat daftar item dari API via fetch', async () => {
  const fetchPalsu = vi.spyOn(globalThis, 'fetch').mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => [
      {
        id: 1,
        judul: 'Naniura',
        kategori: 'Ikan',
        daerahAsal: 'Sumatera Utara',
        waktuMasak: '3 - 6 jam',
        tingkatKesulitan: 'sulit',
      },
    ],
  })

  render(
    <KoleksiProvider>
      <PengujiProvider />
    </KoleksiProvider>,
  )

  await waitFor(() => {
    expect(screen.getByText('Naniura')).toBeInTheDocument()
  })
  expect(fetchPalsu).toHaveBeenCalledTimes(1)
})

// Test 8: Tombol Beri Saran AI di Tambah mengisi saran dan menampilkan label Dibuat AI
test('Tambah menampilkan label Dibuat AI dan mengisi saran yang bisa diedit', async () => {
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url) => {
    if (String(url).includes('/ai/saran-resep')) {
      return {
        ok: true,
        status: 200,
        json: async () => ({
          kategori: 'Ayam',
          tingkatKesulitan: 'sedang',
          catatan: 'Masakan ayam khas Nusantara.',
        }),
      }
    }
    return {
      ok: true,
      status: 200,
      json: async () => [],
    }
  })

  render(
    <MemoryRouter>
      <KoleksiProvider>
        <Tambah />
      </KoleksiProvider>
    </MemoryRouter>,
  )

  fireEvent.change(screen.getByLabelText('Judul'), { target: { value: 'Opor Ayam' } })
  fireEvent.click(screen.getByRole('button', { name: 'Beri Saran AI' }))

  await waitFor(() => {
    expect(screen.getByText('Dibuat AI')).toBeInTheDocument()
  })
  expect(screen.getByLabelText('Kategori')).toHaveValue('Ayam')
  expect(screen.getByLabelText('Tingkat Kesulitan')).toHaveValue('Sedang')
})
