# Mini Dashboard Perpustakaan (Vue 3 + FastAPI)

Proyek Ujian Tengah Semester (UTS) Web Application Development — Soal A (NIM Ganjil: `25120400017`).

## Cara Menjalankan Aplikasi
nyalakan npm run dev nya di folder frontend
BUKA http://localhost:5173/ 

### 1. Menjalankan Backend (FastAPI)
Untuk cek file json http://127.0.0.1:8000/openapi.json
Untuk cek http://127.0.0.1:8000/docs#/Books/get_books_api_books_get

dengan catatan  venv nya di aktivkan 

cd backend
python -m venv venv
# Aktivasi virtual environment (Windows PowerShell):
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn pydantic
uvicorn main:app --reload