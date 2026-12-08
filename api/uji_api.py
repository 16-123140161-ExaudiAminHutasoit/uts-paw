"""Skrip uji endpoint API Resep Masakan Nusantara (Bagian 4 Soal 2)."""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def cetak(ep: str, inp: str, status: int, cat: str) -> None:
    print(f"| {ep} | {inp} | {status} | {cat} |")


def main() -> None:
    print("| Endpoint | Input | Status | Catatan |")
    print("| --- | --- | --- | --- |")

    r = client.get("/kategori")
    assert r.status_code == 200
    cetak("GET /kategori", "-", r.status_code, f"{len(r.json())} kategori")

    r = client.get("/items")
    assert r.status_code == 200
    cetak("GET /items", "-", r.status_code, f"{len(r.json())} item")

    r = client.get("/items?cari=Rendang&kategori=Daging")
    assert r.status_code == 200
    cetak("GET /items?cari=Rendang", "cari & kategori", r.status_code, f"{len(r.json())} cocok")

    r = client.get("/items/1")
    assert r.status_code == 200
    cetak("GET /items/1", "-", r.status_code, r.json()["judul"])

    r = client.get("/items/9999")
    assert r.status_code == 404
    cetak("GET /items/9999", "-", r.status_code, r.json()["detail"])

    r = client.post(
        "/items",
        json={
            "judul": "Sate Lilit",
            "kategori": "Ikan",
            "daerahAsal": "Bali",
            "waktuMasak": "45 menit",
            "tingkatKesulitan": "Sedang",
        },
    )
    assert r.status_code == 201
    baru_id = r.json()["id"]
    assert r.json()["tingkatKesulitan"] == "sedang"
    cetak("POST /items", "Sate Lilit (Sedang)", r.status_code, f"id={baru_id}, kesulitan=sedang")

    r = client.post(
        "/items",
        json={
            "judul": "Sate Lilit",
            "kategori": "Ikan",
            "daerahAsal": "Bali",
            "waktuMasak": "45 menit",
            "tingkatKesulitan": "Sedang",
        },
    )
    assert r.status_code == 409
    cetak("POST /items", "judul duplikat", r.status_code, r.json()["detail"])

    r = client.post(
        "/items",
        json={
            "judul": "Ab",
            "kategori": "Ikan",
            "daerahAsal": "Bali",
            "waktuMasak": "10 menit",
            "tingkatKesulitan": "Mudah",
        },
    )
    assert r.status_code == 422
    cetak("POST /items", "judul=Ab", r.status_code, r.json()["detail"][0]["msg"])

    r = client.put(
        f"/items/{baru_id}",
        json={
            "judul": "Sate Lilit Bali",
            "kategori": "Ikan",
            "daerahAsal": "Bali",
            "waktuMasak": "40 menit",
            "tingkatKesulitan": "Mudah",
        },
    )
    assert r.status_code == 200
    cetak(f"PUT /items/{baru_id}", "judul & kesulitan baru", r.status_code, r.json()["judul"])

    r = client.put(
        "/items/9999",
        json={
            "judul": "Tidak Ada",
            "kategori": "Ikan",
            "daerahAsal": "Bali",
            "waktuMasak": "10 menit",
            "tingkatKesulitan": "Mudah",
        },
    )
    assert r.status_code == 404
    cetak("PUT /items/9999", "id tidak ada", r.status_code, r.json()["detail"])

    r = client.delete(f"/items/{baru_id}")
    assert r.status_code == 204
    cetak(f"DELETE /items/{baru_id}", "-", r.status_code, "Terhapus")

    r = client.delete(f"/items/{baru_id}")
    assert r.status_code == 404
    cetak(f"DELETE /items/{baru_id}", "sudah terhapus", r.status_code, r.json()["detail"])


if __name__ == "__main__":
    main()
