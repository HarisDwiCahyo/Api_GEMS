# Panduan Pasang WebGIS GEMS (semua di GitHub)

Robot (GitHub Actions) ambil citra Sentinel-2 tiap 2 jam → tulis `map_id.json`.
Peta (`index.html`) di GitHub Pages baca `map_id.json`. **Tanpa server berbayar.**

```
app_gems/
├── index.html                      ← peta WebGIS
├── refresh_gee.py                  ← robot ambil citra
├── requirements.txt                ← library python
├── map_id.json                     ← dibuat otomatis robot (belum ada)
└── .github/workflows/
    └── sentinel-refresh.yml        ← jadwal robot tiap 2 jam
```

---

## ✅ Sudah beres
- [x] Punya akun Google Earth Engine yang aktif
- [x] Punya project di Google Cloud

## 🧑 Yang perlu KAMU lakukan (urut)

### TAHAP 2 — Bikin "kunci robot" (Service Account)
Robot tak bisa klik tombol login, jadi ia butuh kunci.

1. Buka https://console.cloud.google.com → pilih project-mu (pojok kiri atas).
2. Di kolom cari, ketik **"Service Accounts"** → buka.
3. Klik **+ CREATE SERVICE ACCOUNT**.
   - Nama: `robot-gems` (bebas) → **CREATE AND CONTINUE** → **DONE**.
4. Klik service account yang baru tadi → tab **KEYS** → **ADD KEY** → **Create new key** → pilih **JSON** → **CREATE**.
   - Sebuah berkas `.json` otomatis terunduh. **Ini kunci robotnya. Simpan, jangan dibagikan.**
5. Pastikan **Earth Engine API aktif**: di kolom cari ketik **"Earth Engine API"** → kalau ada tombol **ENABLE**, klik.
6. Daftarkan robot ke Earth Engine: buka
   https://code.earthengine.google.com/register (atau menu *Register a project*),
   lalu di halaman service account Earth Engine, tambahkan **email robot** tadi
   (bentuknya `robot-gems@<project>.iam.gserviceaccount.com`) sebagai pengguna.

> Hasil Tahap 2: satu berkas **JSON kunci** terunduh di komputermu.

### TAHAP 3 — Repo GitHub + simpan kunci di Secrets
1. Buat repo baru di GitHub (misal `app_gems`), lalu unggah isi folder ini.
2. Di repo: **Settings → Secrets and variables → Actions → New repository secret**.
   - **Name:** `GEE_SERVICE_ACCOUNT_KEY`
   - **Secret:** buka berkas JSON kunci tadi dengan Notepad, **salin SELURUH isinya**, tempel ke sini.
   - **Add secret.**

> Kunci sekarang tersimpan aman di GitHub. Tidak pernah ada di kode.

### TAHAP 5 — Nyalakan & tes *(Tahap 4 = kode, sudah dibuat)*
1. **Settings → Pages →** Source: *Deploy from a branch* → Branch: `main` / `(root)` → **Save**.
2. **Tab Actions →** pilih *Sentinel-2 Auto Refresh* → **Run workflow** (jalankan manual sekali).
3. Tunggu ±1–2 menit sampai centang hijau. Cek `map_id.json` sudah muncul di repo.
4. Buka alamat Pages-mu (`https://<username>.github.io/app_gems/`). Peta tampil. 🎉

---

## ⚠️ Yang masih harus diisi
- **Kotak konsesi BIB** di `refresh_gee.py` (baris `AOI_BBOX`) & pusat peta di
  `index.html` masih angka CONTOH. Minta Claude isi dari peta lapangan yang sudah ada.
