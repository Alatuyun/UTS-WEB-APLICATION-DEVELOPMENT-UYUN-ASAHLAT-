import json
from pathlib import Path
from contextlib import asynccontextmanager
from typing import List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, StrictInt

# --- Skema Pydantic ---
class BookBase(BaseModel):
    judul: str = Field(..., min_length=1, description="Judul lengkap buku")
    penulis: str = Field(..., min_length=1, description="Nama penulis buku")
    kategori: str = Field(..., min_length=1, description="Kategori atau genre buku")
    stok: StrictInt = Field(..., ge=0, description="Jumlah stok eksemplar (bilangan bulat >= 0)")

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    judul: str = Field(..., min_length=1)
    penulis: str = Field(..., min_length=1)
    kategori: str = Field(..., min_length=1)
    stok: StrictInt = Field(..., ge=0)

class BookResponse(BookBase):
    id: int

# --- Penyimpanan In-Memory ---
books_db: List[dict] = []

def load_seed_data():
    seed_file = Path(__file__).parent / "books_seed.json"
    if seed_file.exists():
        with open(seed_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            books_db.clear()
            books_db.extend(data)

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_seed_data()
    yield

app = FastAPI(
    title="API Dashboard Perpustakaan - UTS",
    description="REST API manajemen koleksi buku perpustakaan (NIM 25120400017).",
    version="1.0.0",
    lifespan=lifespan
)

# --- Konfigurasi CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Endpoints ---
@app.get("/api/books", response_model=List[BookResponse], tags=["Books"], summary="Ambil semua daftar buku")
async def get_books():
    return books_db

@app.post("/api/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED, tags=["Books"], summary="Tambah buku baru")
async def create_book(book: BookCreate):
    new_id = max([b["id"] for b in books_db], default=0) + 1
    new_book = {"id": new_id, **book.model_dump()}
    books_db.append(new_book)
    return new_book

@app.put("/api/books/{book_id}", response_model=BookResponse, tags=["Books"], summary="Perbarui data atau stok buku (Bonus)")
async def update_book(book_id: int, book: BookUpdate):
    for idx, item in enumerate(books_db):
        if item["id"] == book_id:
            updated = {"id": book_id, **book.model_dump()}
            books_db[idx] = updated
            return updated
    raise HTTPException(status_code=404, detail=f"Buku dengan ID {book_id} tidak ditemukan")

@app.delete("/api/books/{book_id}", status_code=status.HTTP_200_OK, tags=["Books"], summary="Hapus buku berdasarkan ID")
async def delete_book(book_id: int):
    for idx, item in enumerate(books_db):
        if item["id"] == book_id:
            deleted = books_db.pop(idx)
            return {"message": "Buku berhasil dihapus", "data": deleted}
    raise HTTPException(status_code=404, detail=f"Buku dengan ID {book_id} tidak ditemukan")