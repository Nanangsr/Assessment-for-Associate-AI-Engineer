# Refactoring Report: RAG Service Modernization

## 📋 Executive Summary

Repositori ini berisi hasil refactoring dari aplikasi RAG proof-of-concept menjadi layanan production-grade. Fokus utama perbaikan adalah Keamanan (Security), Stabilitas (Reliability), dan Modularitas (Clean Architecture).

Tujuannya adalah memastikan kode tidak hanya "berjalan", tetapi juga mudah dipelihara (maintainable) dan aman saat menangani request secara konkruen.

## 🏗️ Key Architectural Decisions

1. Layered Architecture (Separation of Concerns)

Aplikasi dipecah menjadi lapisan tanggung jawab yang jelas untuk menghindari Spaghetti Code:
- Core Layer (app/core/): Berisi logika bisnis murni yang tidak bergantung pada framework HTTP.
- embeddings.py: Service AI dengan validasi input ketat.
- storage.py: Abstraksi penyimpanan data.
- workflow.py: Orkestrator RAG (LangGraph).
- Interface Layer (app/main.py): Hanya bertugas sebagai Router HTTP dan Composition Root.
- Config Layer (app/config.py): Sentralisasi konfigurasi menggunakan Pydantic.

2. Dependency Injection (DI)

Seluruh dependensi (Database Client, Embedding Service) disuntikkan (injected) melalui parameter konstruktor menggunakan fitur Depends FastAPI.
- Benefit: Memungkinkan pengujian unit (tests/test_core.py) berjalan tanpa koneksi database nyata, dengan menyuntikkan Mock Objects atau implementasi In-Memory yang terisolasi.

3. Robust "Strategy Pattern" for Storage

Saya mengimplementasikan BaseDocumentStore sebagai interface (kontrak baku).
- In-Memory Store (Enhanced): Tidak sekadar list biasa, kini dilengkapi algoritma Cosine Similarity manual. Ini memastikan logika pencarian vektor tetap konsisten antara mode Development (Memory) dan Production (Qdrant).
- Qdrant Store: Diisolasi dalam class terpisah untuk menangani koneksi eksternal.

## 🛡️ Security & Reliability Improvements

Selain struktur kode, saya menambahkan fitur defensive programming:

1. Race Condition Fix (Critical): Mengganti penggunaan len(list) untuk ID menjadi uuid4(). Ini mencegah tabrakan data (data collision) fatal saat endpoint diakses banyak user secara bersamaan.

2. Input Validation & Security: Menambahkan pengecekan di EmbeddingService untuk menolak input kosong atau input yang terlalu panjang (>50k karakter), mencegah potensi serangan DOS (Denial of Service).

3. Encapsulation & Privacy: Endpoint /status kini tidak lagi mengakses properti privat (_docs) secara langsung, melainkan melalui metode publik get_stats(), menjaga prinsip enkapsulasi OOP agar internal class terlindungi.

4. Custom Exception Handling: Membuat hirarki Error (StorageError, EmbeddingError) untuk menangkap kegagalan spesifik, sehingga API memberikan respons status code yang tepat (400 vs 503) alih-alih sekadar "Internal Server Error".

## ✅ Trade-off Analysis

Q: Mengapa implementasi Cosine Similarity manual di Memory Store?
Trade-off: Menambah kompleksitas kode komputasi di storage.py.
Justifikasi: Sangat penting agar behavior aplikasi saat testing (local) sama persis dengan production (Qdrant). Pencarian keyword sederhana (kode lama) sering memberikan hasil palsu (false negatives) pada aplikasi berbasis vektor.

Q: Mengapa Sync bukan Async penuh?
Keputusan: Mempertahankan sinkronus untuk operasi CPU-bound (seperti kalkulasi embedding/math).
Justifikasi: Refactoring ke fully async memerlukan perubahan driver database yang signifikan. Struktur saat ini sudah disiapkan agar mudah dimigrasi ke async def di masa depan jika diperlukan tanpa merombak logika bisnis.

Author: Nanang Safiu Ridho -- Associate AI Engineer Candidate
