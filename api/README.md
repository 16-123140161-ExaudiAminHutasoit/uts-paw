# API Koleksi Resep Masakan Nusantara (`uts-paw`)

Backend FastAPI + SQLAlchemy + Alembic + PostgreSQL untuk aplikasi UTS **Resep Masakan Nusantara** (NIM `123140161`).

## Rancangan Tabel Basis Data (`uts_123140161`)

### Diagram ERD
```mermaid
erDiagram
    KATEGORI ||--o{ ITEM : "memiliki"
    KATEGORI {
        int id PK
        varchar(50) nama UK
    }
    ITEM {
        int id PK
        varchar(120) judul UK
        int kategori_id FK
        varchar(80) daerah_asal
        varchar(40) waktu_masak
        varchar(10) tingkat_kesulitan
        timestamptz dibuat_pada
    }
```

### Penjelasan Tipe Data, Constraint, Relasi, dan Indeks
1. **Tabel `kategori`**:
   - `id SERIAL PRIMARY KEY`: pengenal unik auto-increment.
   - `nama VARCHAR(50) NOT NULL UNIQUE`: menyimpan nama kategori (mis. `Ikan`, `Sayuran`) dan mencegah duplikasi kategori yang sama. Saat seeding, penulisan yang tidak konsisten seperti `"sayuran"` dinormalkan menjadi `"Sayuran"`.
2. **Tabel `item`**:
   - `id SERIAL PRIMARY KEY`: pengenal unik resep.
   - `judul VARCHAR(120) NOT NULL UNIQUE` + `CHECK (char_length(btrim(judul)) >= 3)`: menyamakan aturan validasi form React (minimal 3 karakter non-spasi) langsung di level basis data dan mencegah resep ganda dengan judul sama.
   - `kategori_id INT NOT NULL REFERENCES kategori(id) ON DELETE RESTRICT`: relasi **satu kategori ke banyak item**. Pilihan `ON DELETE RESTRICT` mencegah penghapusan kategori yang masih dipakai oleh item agar tidak terjadi data yatim atau penghapusan resep secara tidak sengaja.
   - `daerah_asal VARCHAR(80) NOT NULL`: menyimpan asal daerah resep (mis. `Sumatera Selatan`).
   - `waktu_masak VARCHAR(40) NOT NULL`: bertipe teks karena data awal UTS berupa rentang dan satuan campuran (`"3 - 6 jam"`, `"30 - 60 menit"`, `"1 jam"`). *Trade-off*: fleksibel menampung rentang teks tanpa konversi unit, tetapi tidak bisa diurutkan atau dijumlahkan secara numerik seperti kolom menit bertipe `INT`.
   - `tingkat_kesulitan VARCHAR(10) NOT NULL CHECK (tingkat_kesulitan IN ('mudah', 'sedang', 'sulit'))`: membatasi nilai hanya ke tiga tingkat kesulitan baku huruf kecil; input `"Mudah"/"Sedang"/"Sulit"` dari form dinormalkan oleh API.
   - `dibuat_pada TIMESTAMPTZ NOT NULL DEFAULT now()`: mencatat waktu pembuatan baris dengan zona waktu.
3. **Indeks**:
   - Indeks pada `item(kategori_id)` (`ix_item_kategori_id`) mempercepat query filter `GET /items?kategori=...` dan `JOIN` dengan tabel `kategori`.

## Cara Menjalankan
1. Salin `.env.example` menjadi `.env` dan isi `DATABASE_URL` ke basis data `uts_123140161`.
2. Instal dependensi di `.venv`:
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Jalankan migrasi dan seed:
   ```powershell
   .\.venv\Scripts\python.exe -m alembic upgrade head
   .\.venv\Scripts\python.exe seed.py
   ```
4. Jalankan server API:
   ```powershell
   .\.venv\Scripts\python.exe -m fastapi dev app/main.py
   ```
