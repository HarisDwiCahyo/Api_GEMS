"""
refresh_gee.py
----------------
Robot kecil ini dijalankan oleh GitHub Actions setiap 2 jam.

Tugasnya:
  1. Login ke Google Earth Engine pakai "kunci robot" (service account).
  2. Baca batas konsesi BIB dari aoi.geojson (AOI).
  3. Susun citra Sentinel-2 terbaru (bebas awan) DI DALAM batas konsesi.
  4. Minta "tile URL" (alamat ubin peta) dari GEE, lalu tulis ke map_id.json.

Peta di index.html tinggal membaca map_id.json + aoi.geojson, jadi peta selalu
segar tanpa server yang menyala 24 jam.
"""

import ee
import json
import os
import datetime

# ======================================================================
# PENGATURAN (silakan ubah di sini)
# ======================================================================
TANGGAL_MULAI = "2026-01-01"                    # ambil citra mulai 1 Jan 2026
TANGGAL_SELESAI = str(datetime.date.today())    # sampai hari ini (otomatis)
MAKS_AWAN_PERSEN = 30     # buang scene yang awannya > 30%  (makin kecil = makin
                          # bersih TAPI makin sedikit citra; kalau kekecilan,
                          # bisa jadi tidak ada citra sama sekali)
AOI_FILE = "aoi.geojson"  # batas konsesi (hasil ekspor shapefile BIB)
KEY_FILE = os.environ.get("GEE_KEY_FILE", "key.json")

# ======================================================================
# 1. LOGIN KE EARTH ENGINE
# ======================================================================
with open(KEY_FILE, "r", encoding="utf-8") as f:
    key = json.load(f)
service_account = key["client_email"]
project_id = key["project_id"]
credentials = ee.ServiceAccountCredentials(service_account, KEY_FILE)
ee.Initialize(credentials, project=project_id)
print(f"[OK] Login GEE sebagai {service_account} (project {project_id})")

# ======================================================================
# 2. AOI = BATAS KONSESI BIB  (dari aoi.geojson)
# ======================================================================
with open(AOI_FILE, "r", encoding="utf-8") as f:
    aoi_fc = json.load(f)
geom0 = aoi_fc["features"][0]["geometry"]   # ambil poligon fitur pertama
aoi_poligon = ee.Geometry(geom0)            # batas konsesi (lekukannya)
aoi = aoi_poligon.bounds()                  # KOTAK PEMBATAS (bounding box) -> dipakai untuk clip
print(f"[OK] AOI terbaca dari {AOI_FILE} (clip ke bounding box konsesi)")

# ======================================================================
# 3. SUSUN CITRA SENTINEL-2 BEBAS AWAN DI DALAM AOI
# ======================================================================
# "Cloud Score+" = penyaring awan per-piksel (0 = awan tebal, 1 = cerah)
cloud = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")

s2 = (
    ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
    .filterDate(TANGGAL_MULAI, TANGGAL_SELESAI)
    .filterBounds(aoi)
    .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", MAKS_AWAN_PERSEN))  # <-- filter 30%
    .linkCollection(cloud, ["cs"])
    .map(lambda img: img.updateMask(img.select("cs").gte(0.6)))          # buang sisa awan
    .median()         # ambil nilai tengah tiap piksel dari semua citra
    .clip(aoi)        # potong persis ke batas konsesi
)

# berapa scene yang lolos filter? (buat info di log)
jumlah = (
    ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
    .filterDate(TANGGAL_MULAI, TANGGAL_SELESAI)
    .filterBounds(aoi)
    .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", MAKS_AWAN_PERSEN))
    .size().getInfo()
)
print(f"[OK] {jumlah} scene Sentinel-2 lolos filter awan <{MAKS_AWAN_PERSEN}%")

# Warna alami (merah-hijau-biru)
vis = {"bands": ["B4", "B3", "B2"], "min": 0, "max": 3000}

# ======================================================================
# 4. MINTA TILE URL & TULIS KE map_id.json
# ======================================================================
mapid = s2.getMapId(vis)
tile_url = mapid["tile_fetcher"].url_format
print(f"[OK] Dapat tile URL: {tile_url[:80]}...")

out = {
    "tile_url": tile_url,
    "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "periode": {"mulai": TANGGAL_MULAI, "selesai": TANGGAL_SELESAI},
    "maks_awan_persen": MAKS_AWAN_PERSEN,
    "jumlah_scene": jumlah,
    "catatan": "Dibuat otomatis oleh refresh_gee.py via GitHub Actions. AOI = batas konsesi BIB.",
}
with open("map_id.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("[OK] map_id.json tersimpan. Selesai.")
