from typing import Literal
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Item, Kategori

app = FastAPI(title="API Resep Masakan Nusantara")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ItemIn(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    judul: str = Field(min_length=3, max_length=120)
    kategori: str = Field(min_length=1, max_length=50)
    daerah_asal: str = Field(alias="daerahAsal", min_length=1, max_length=80)
    waktu_masak: str = Field(alias="waktuMasak", min_length=1, max_length=40)
    tingkat_kesulitan: Literal["mudah", "sedang", "sulit"] = Field(alias="tingkatKesulitan")

    @field_validator("judul", "kategori", "daerah_asal", "waktu_masak", mode="before")
    @classmethod
    def rapikan_spasi(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip()
        return v

    @field_validator("tingkat_kesulitan", mode="before")
    @classmethod
    def normalkan_kesulitan(cls, v: object) -> object:
        # Form React mengirim "Mudah"/"Sedang"/"Sulit"; normalkan ke huruf kecil
        if isinstance(v, str):
            return v.strip().lower()
        return v


class ItemOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    judul: str
    kategori: str
    daerah_asal: str = Field(serialization_alias="daerahAsal")
    waktu_masak: str = Field(serialization_alias="waktuMasak")
    tingkat_kesulitan: str = Field(serialization_alias="tingkatKesulitan")


def ke_item_out(item: Item) -> ItemOut:
    return ItemOut(
        id=item.id,
        judul=item.judul,
        kategori=item.kategori_rel.nama,
        daerah_asal=item.daerah_asal,
        waktu_masak=item.waktu_masak,
        tingkat_kesulitan=item.tingkat_kesulitan,
    )


def ambil_atau_buat_kategori(db: Session, nama_kategori: str) -> Kategori:
    nama_bersih = nama_kategori.strip()
    kat = db.scalar(select(Kategori).where(Kategori.nama.ilike(nama_bersih)))
    if kat:
        return kat
    kat = Kategori(nama=nama_bersih)
    db.add(kat)
    db.flush()
    return kat


@app.get("/kategori")
def daftar_kategori(db: Session = Depends(get_db)):
    rows = db.scalars(select(Kategori).order_by(Kategori.nama)).all()
    return [{"id": k.id, "nama": k.nama} for k in rows]


@app.get("/items", response_model=list[ItemOut])
def daftar_items(
    cari: str | None = None,
    kategori: str | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(Item).options(joinedload(Item.kategori_rel)).order_by(Item.id)
    if cari and cari.strip():
        stmt = stmt.where(Item.judul.ilike(f"%{cari.strip()}%"))
    if kategori and kategori.strip() and kategori.strip().lower() != "semua":
        stmt = stmt.join(Item.kategori_rel).where(Kategori.nama == kategori.strip())
    items = db.scalars(stmt).all()
    return [ke_item_out(i) for i in items]


@app.get("/items/{item_id}", response_model=ItemOut)
def detail_item(item_id: int, db: Session = Depends(get_db)):
    item = db.scalar(
        select(Item).options(joinedload(Item.kategori_rel)).where(Item.id == item_id)
    )
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    return ke_item_out(item)


@app.post("/items", status_code=201, response_model=ItemOut)
def tambah_item(payload: ItemIn, db: Session = Depends(get_db)):
    duplikat = db.scalar(select(Item).where(Item.judul == payload.judul))
    if duplikat:
        raise HTTPException(status_code=409, detail="Judul resep sudah ada")

    kat = ambil_atau_buat_kategori(db, payload.kategori)
    baru = Item(
        judul=payload.judul,
        kategori_id=kat.id,
        daerah_asal=payload.daerah_asal,
        waktu_masak=payload.waktu_masak,
        tingkat_kesulitan=payload.tingkat_kesulitan,
    )
    db.add(baru)
    db.commit()
    db.refresh(baru)
    baru.kategori_rel = kat
    return ke_item_out(baru)


@app.put("/items/{item_id}", response_model=ItemOut)
def perbarui_item(item_id: int, payload: ItemIn, db: Session = Depends(get_db)):
    item = db.scalar(
        select(Item).options(joinedload(Item.kategori_rel)).where(Item.id == item_id)
    )
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")

    duplikat = db.scalar(
        select(Item).where(Item.judul == payload.judul, Item.id != item_id)
    )
    if duplikat:
        raise HTTPException(status_code=409, detail="Judul resep sudah ada")

    kat = ambil_atau_buat_kategori(db, payload.kategori)
    item.judul = payload.judul
    item.kategori_id = kat.id
    item.daerah_asal = payload.daerah_asal
    item.waktu_masak = payload.waktu_masak
    item.tingkat_kesulitan = payload.tingkat_kesulitan
    db.commit()
    db.refresh(item)
    item.kategori_rel = kat
    return ke_item_out(item)


@app.delete("/items/{item_id}", status_code=204)
def hapus_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    db.delete(item)
    db.commit()
