# Build Notes — Fase 3, 4, 5 Kantor Seed

**Tanggal:** 9 Desember 2026
**Perintah Seed:** "bangun semua dulu ga usah ijin" (9 Des 2026 20:07 WIB)
**Koordinator:** Dorry (3 subagent paralel: Fase 3, Fase 4, Fase 5)
**Repo:** https://github.com/seed949/kantor-seed (branch `main`, publik, gratis)

## Yang dibangun

### Fase 3 — Tiga peran agen formal (Dorry = kepala produksi/leader)
- `agen/agen-riset-naskah.md` — brief Riset & Naskah (ide/tren, naskah drama,
  caption, prompt, verifikasi produk; tulis bank hanya `ide` → `naskah`).
- `agen/agen-produksi.md` — brief Produksi (generate Flow, rakit, QA per frame,
  cek audio; `naskah` → `produksi` → `antre`; kamera 100% diam, tanpa zoom).
- `agen/agen-posting-analitik.md` — brief Posting & Analitik (draf dulu, kirim
  hanya setelah persetujuan fresh Seed; `antre` → `terposting`; 429 = berhenti).
- `cara-kerja-tim.md` — pembagian tugas oleh Dorry, serah-terima lewat status
  di `konten-bank.json`, format log run seragam.
- `penugasan-awal.md` — penugasan NYATA (bukan eksekusi): draf
  @tigapuluhlimabelas + verifikasi ASIN 4 produk Pinterest 10–14 Des (Riset);
  daftar cek gabung Ep 9 + sisa DramaDesk (Produksi); retry @afleoni 10 Des
  10:00 + komentar link Yescool (Posting & Analitik).
- `agen/cron-worker.md` — spesifikasi cron worker tiap peran SAJA (nama job
  `riset-*` / `produksi-*` / `posting-*`, jadwal mengikuti ritme yang sudah
  ada). Tidak ada cron baru yang dibuat/diaktifkan.

### Fase 4 — Posting via API resmi (persiapan, tanpa kredensial)
- `skrip/upload_youtube.py` — YouTube Data API v3 `videos.insert` (resumable,
  chunk 8 MB), Python 3 standard library saja. `privacyStatus` DIKUNCI
  `"private"` (proyek belum terverifikasi Google). Dry-run default; live hanya
  `--live` + `--approval-file`. Token dari env `KANTOR_YT_TOKEN_FILE`
  (default `~/.config/kantor-seed/youtube_token.json`, di luar repo).
- `skrip/post_facebook.py` — Graph API v21.0 ke Page Akun Receh
  (teks `/feed`, foto `/photos`, video `/videos`). Dry-run default; live hanya
  `--live` + `--approval-file`. Token dari env `KANTOR_FB_PAGE_TOKEN`.
  Ada pengaman channel (menolak item yang bukan `facebook-akun-receh`).
- `panduan-setup-api.md` — panduan Bahasa Indonesia untuk Seed dari HP:
  (A) proyek Google Cloud gratis → YouTube Data API v3 → OAuth client →
  otorisasi di HP; (B) Facebook App → Page access token; (C) Blogger
  DILEWATI (Seed belum punya blog); (D) spesifikasi analitik YouTube Fase 5;
  (E) penutup — langkah ini bagian Seed yang tidak bisa diwakilkan.
- `skrip/TEST-DRY-RUN.md` — catatan 8 uji dry-run (semua sesuai harapan,
  tanpa panggilan API nyata).

### Fase 5 — Analitik otomatis (persiapan)
- `skrip/threads_insights.py` — baca insights Threads via threads-cli
  (read-only, 1x per akun), tulis `statistik.json`.
- `statistik.json` — snapshot NYATA periode 3–9 Des 2026: @bujeel01
  (followers 1, 8 postingan, views 1.220, likes 3, replies 6, reposts 0),
  @masbud.94 (followers 0, 6 postingan, views 365, likes 2, replies 13,
  reposts 0). YouTube/Pinterest/TikTok/Adobe hanya catatan (belum ada sumber
  otomatis — YouTube butuh OAuth Fase 4, sisanya manual).
- `statistik-schema.md` — dokumentasi skema + cara update.
- `laporan-mingguan-template.md` — template laporan mingguan (Yang naik /
  Yang mandek / Yang butuh keputusan Seed / Rencana minggu depan) + contoh
  terisi dari data nyata 9 Des 2026 (ditandai jelas sebagai contoh).
- `analitik-youtube-spec.md` — spesifikasi YouTube Analytics API saja
  (`channels.list`, `videos.list`, Analytics `reports.query`; mingguan;
  butuh OAuth yang sama dengan Fase 4). Isinya juga digabung ke
  `panduan-setup-api.md` bagian D.

## Yang diuji (oleh koordinator, independen dari subagent)
- `python3 -m py_compile` ketiga skrip: OK.
- `konten-bank.json` + `statistik.json`: JSON valid.
- Dry-run ulang `upload_youtube.py` (item Ep 9 + file dummy): exit 0,
  ringkasan benar (privacyStatus private DIKUNCI, kuota 1.600 unit).
- Dry-run ulang `post_facebook.py` (teks): exit 0, endpoint
  `graph.facebook.com/v21.0/1497552973439451/feed` benar.
- Dry-run `threads_insights.py` TIDAK diulang koordinator (sudah 2x jalan
  oleh subagent Fase 5 — manual + production; baca Threads tidak diulang
  tanpa perlu, sesuai aturan rate limit).
- Scan rahasia di semua file baru (pola token/key/OAuth): tidak ada yang
  ditemukan. Repo publik — tidak ada kata sandi, token, OTP, atau kode klaim
  di file mana pun.

## Yang TIDAK dilakukan
- Tidak ada posting/upload nyata ke akun publik mana pun.
- Tidak ada pembelian, tidak ada pesan ke siapa pun, Gmail Seed tidak dibuka.
- Tidak ada cron baru yang dibuat/diaktifkan.
- `index.html` (Fase 2) tidak disentuh; push memakai HEAD terbaru
  (3e7532a8) sebagai basis — tidak ada file Fase 2 yang tertimpa.
- Aplikasi Muse Multi HP tidak disentuh; Ruang Diskusi tidak dihidupkan lagi.

## Yang masih butuh Seed (klik OAuth — tidak bisa diwakilkan)
1. **YouTube:** buat proyek Google Cloud gratis → aktifkan YouTube Data API
   v3 (+ YouTube Analytics API untuk Fase 5) → buat OAuth client → klik
   persetujuan di HP sendiri. Perkiraan 20–30 menit. (Lihat
   `panduan-setup-api.md` bagian A.)
2. **Facebook:** buat Facebook App → ambil Page access token untuk Page
   Akun Receh. Perkiraan 20–30 menit (di luar app review Meta kalau
   ternyata dibutuhkan untuk `pages_manage_posts`). (Bagian B.)
3. Setelah token jadi: Dorry tes dry-run dulu, lalu upload/posting pertama
   tetap dengan persetujuan fresh Seed seperti biasa. Upload YouTube via API
   awalnya **private** — Seed ubah ke publik manual di YouTube Studio.
4. **Belum bisa diuji sampai token ada:** upload/posting live, refresh token
   OAuth, upload resumable chunk / multipart video Facebook terhadap server
   sungguhan, app review Meta. Uji live pertama harus diawasi (file kecil,
   video private).

## File yang ditambah/diubah di push ini
Baru: `agen/` (4 file), `cara-kerja-tim.md`, `penugasan-awal.md`,
`skrip/upload_youtube.py`, `skrip/post_facebook.py`,
`skrip/threads_insights.py`, `skrip/TEST-DRY-RUN.md`,
`panduan-setup-api.md`, `statistik.json`, `statistik-schema.md`,
`laporan-mingguan-template.md`, `analitik-youtube-spec.md`,
`BUILD-NOTES-FASE3-5.md` (file ini).
Diubah: `README.md` (intro + status Fase 3–5).
Tidak diubah: `index.html`, `konten-bank.json`, `BUILD-NOTES.md`,
`BUILD-NOTES-FASE2.md`.
