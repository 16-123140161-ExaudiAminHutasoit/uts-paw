"""Skrip seed idempoten untuk memuat 10 resep awal dari koleksi.json ke PostgreSQL."""
import json
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Item, Kategori

DATA_PATH = Path(__file__).resolve().parent.parent / "app" / "public" / "data" / "koleksi.json"


def normalkan_kategori(nama: str) -> str:
    teks = nama.strip()
    if teks.lower() == "sayuran":
        return "Sayuran"
    return teks[:1].upper() + teks[1:] if teks else "Lainnya"


def normalkan_daerah(daerah: str) -> str:
    teks = daerah.strip()
    if teks.lower() == "sumatera selatan":
        return "Sumatera Selatan"
    return teks


def main() -> None:
    resep_list = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ditambah = 0
    dilewati = 0

    with Session(engine) as db:
        for r in resep_list:
            judul = r["judul"].strip()
            nama_kat = normalkan_kategori(r["kategori"])
            daerah = normalkan_daerah(r["daerahAsal"])
            waktu = r["waktuMasak"].strip()
            kesulitan = r["tingkatKesulitan"].strip().lower()

            kat = db.scalar(select(Kategori).where(Kategori.nama == nama_kat))
            if not kat:
                kat = Kategori(nama=nama_kat)
                db.add(kat)
                db.flush()

            sudah_ada = db.scalar(select(Item).where(Item.judul == judul))
            if sudah_ada:
                dilewati += 1
                continue

            db.add(
                Item(
                    judul=judul,
                    kategori_id=kat.id,
                    daerah_asal=daerah,
                    waktu_masak=waktu,
                    tingkat_kesulitan=kesulitan,
                )
            )
            ditambah += 1

        db.commit()

        total_kat = db.query(Kategori).count()
        total_item = db.query(Item).count()
        print(f"Seed selesai: ditambah={ditambah}, dilewati={dilewati}, total kategori={total_kat}, total item={total_item}")


if __name__ == "__main__":
    main()
