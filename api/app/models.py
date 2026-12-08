from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    items: Mapped[list["Item"]] = relationship(back_populates="kategori_rel")


class Item(Base):
    __tablename__ = "item"
    __table_args__ = (
        CheckConstraint("char_length(btrim(judul)) >= 3", name="ck_item_judul_min_3"),
        CheckConstraint(
            "tingkat_kesulitan IN ('mudah', 'sedang', 'sulit')",
            name="ck_item_tingkat_kesulitan",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    judul: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    kategori_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("kategori.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    daerah_asal: Mapped[str] = mapped_column(String(80), nullable=False)
    waktu_masak: Mapped[str] = mapped_column(String(40), nullable=False)
    tingkat_kesulitan: Mapped[str] = mapped_column(String(10), nullable=False)
    dibuat_pada: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    kategori_rel: Mapped[Kategori] = relationship(back_populates="items")
