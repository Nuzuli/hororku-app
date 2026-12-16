# HororKu

Generator film horor pendek untuk Android (Python + Kivy).

Pilih tema (sumur tua, rumah tua, kosan, hutan, jembatan), tokoh utama,
dan akhir cerita (jumpscare, twist, selamat) — HororKu menyusun judul,
logline, dan naskah 4 adegan lengkap dengan narasi dan prompt video
bahasa Inggris siap salin ke Kling/Dreamina. Ada tab Film (film contoh "BISIKAN DARI DASAR SUMUR" yang bisa
ditonton langsung di aplikasi), tab Contoh (naskah "SUMUR TERAKHIR"),
dan Checklist produksi dari naskah sampai upload.

- 100% lokal/offline, **tanpa izin INTERNET**, tanpa akun.
- Konten original dari template variasi di dalam aplikasi.
- Rating remaja/dewasa: tema horor.

## Unduh

APK ada di halaman Releases repo ini. Install, lalu bila Play Protect
bertanya pilih "Detail selengkapnya" → "Tetap install".

## Pengembangan

```bash
python -m venv venv && venv/bin/pip install kivy
xvfb-run -a venv/bin/python tests/smoke_ui.py   # wajib lulus sebelum rilis
```

Build APK lewat GitHub Actions (`.github/workflows/build-apk.yml`),
pola yang sama dengan aplikasi Nuzuli lainnya.

Lisensi: MIT. Dibuat oleh Zainal Nuzuli (Bogor, Indonesia).
