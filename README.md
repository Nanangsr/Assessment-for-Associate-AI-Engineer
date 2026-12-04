# RAG Service (Refactored)

[![tests](https://github.com/Nanangsr/Assessment-for-Associate-AI-Engineer/actions/workflows/tests.yml/badge.svg)](https://github.com/Nanangsr/Assessment-for-Associate-AI-Engineer/actions/workflows/tests.yml)

Ini adalah versi refactored dari layanan RAG (Retrieval-Augmented Generation) sederhana. Proyek ini bertujuan mengubah skrip proof-of-concept menjadi aplikasi yang memenuhi standar production-grade, dengan fokus pada prinsip Clean Architecture, keamanan, dan skalabilitas.

# 🚀 Fitur Utama

Dibandingkan dengan versi legacy, versi ini memiliki peningkatan signifikan:
1. Arsitektur Modular: Kode dipisahkan berdasarkan tanggung jawab (Separation of Concerns) menjadi layer API, Core Logic, dan Infrastructure.
2. Keamanan Data: Menggunakan UUID untuk ID dokumen guna mencegah Race Condition dan tabrakan data.
3. Input Validation: Validasi ketat pada input teks untuk mencegah payload kosong atau serangan DOS.
4. Konsistensi Pencarian: Implementasi algoritma Cosine Similarity manual pada In-Memory Store agar logika pencariannya identik dengan Qdrant (Vector-based).
5. Dependency Injection: Menggunakan fitur Depends dari FastAPI untuk manajemen dependensi yang fleksibel dan mudah diuji.
6. Error Handling: Penanganan exception yang spesifik dan pesan error yang informatif namun aman.

# 📂 Struktur Proyek
```
.
├── app/
│   ├── core/           # Logika bisnis inti (bebas dari framework HTTP)
│   │   ├── embeddings.py
│   │   ├── exceptions.py
│   │   ├── storage.py
│   │   └── workflow.py
│   ├── config.py       # Konfigurasi terpusat (Pydantic)
│   ├── main.py         # Entry point aplikasi & Router
│   └── models.py       # Skema data (Pydantic Models)
├── test/               # Unit tests
│   └── test_core.py
├── notes.md            # Laporan teknis refactoring
├── requirements.txt    # Daftar dependensi
└── README.md           # Dokumentasi ini
```

# 🛠️ Cara Menjalankan

Prasyarat

Pastikan Python 3.10+ sudah terinstal. Versi dependensi di `requirements.txt` sudah diuji dengan Python 3.13.

1. Instalasi Dependensi

Disarankan menggunakan virtual environment:
```
python -m venv venv
source venv/bin/activate  # Untuk Linux/Mac
# atau
venv\Scripts\activate     # Untuk Windows

pip install -r requirements.txt
```

2. Menjalankan Server

Jalankan server menggunakan Uvicorn:
```
uvicorn app.main:app --reload
```

Server akan berjalan di http://localhost:8000.

3. Dokumentasi API (Swagger UI)

Buka browser dan kunjungi:
👉 http://localhost:8000/docs

Anda bisa mencoba endpoint /add (menambah dokumen), /ask (bertanya), dan /status langsung dari sana.

🧪 Menjalankan Test

Proyek ini dilengkapi dengan Unit Tests untuk memastikan logika embedding, matematika vektor, dan alur workflow berjalan benar.

Jalankan perintah:
```
pytest -v
```

Hasil terakhir: 5 tes lulus. Tes juga dijalankan otomatis oleh GitHub Actions di setiap push dan pull request.

⚙️ Konfigurasi (Opsional)

Aplikasi menggunakan pydantic-settings. Anda bisa membuat file .env di root folder untuk mengubah konfigurasi default (misalnya ingin konek ke Qdrant asli):
```
USE_QDRANT=true
QDRANT_URL=http://localhost:6333
VECTOR_SIZE=128
```

Jika tidak ada file .env, aplikasi akan otomatis berjalan dalam mode In-Memory yang aman.
