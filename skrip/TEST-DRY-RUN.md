# Hasil Uji Dry-Run — Skrip Fase 4 Kantor Seed

Tanggal uji: 9 Desember 2026 (WIB)
Penguji: subagent Fase 4
Lingkungan: Python 3.12.3, tanpa kredensial apa pun, tanpa token, tanpa
environment variable kredensial. Semua perintah dijalankan dari
`~/workspace/kantor-seed/`.

## Kesimpulan

**Dry-run JALAN. Tidak ada panggilan API nyata, tidak ada upload/posting nyata.**
Kedua skrip memvalidasi dengan benar, menolak mode live tanpa persetujuan,
dan melaporkan file yang tidak ditemukan dengan pesan yang jelas (bukan crash
tanpa pesan).

## Perintah yang dijalankan + output ringkas

### Uji 0 — Kompilasi sintaks
```
python3 -m py_compile skrip/upload_youtube.py skrip/post_facebook.py
```
Hasil: `COMPILE OK` (exit 0).

### Uji 1 — YouTube dry-run, item Ep 9, tanpa file video
```
python3 skrip/upload_youtube.py --item-id drama-ep9-sesudah-curhat
```
Hasil: exit 1, pesan jelas —
`ERROR: File video TIDAK DITEMUKAN: tidak ada --video dan item di
konten-bank.json tidak punya field file video (detail.file_lokal /
file_video). Tentukan file videonya dulu, misal: --video
~/workspace/.../ep9-final.mp4`
→ Sesuai harapan: file video Ep 9 memang belum ada (episode belum diunduh /
digabung), dan skrip melaporkannya, bukan crash tanpa pesan.

### Uji 2 — YouTube dry-run penuh (file dummy MP4)
```
printf 'FAKE-MP4-DATA-UNTUK-UJI-DRY-RUN' > /tmp/contoh-ep9-dummy.mp4
python3 skrip/upload_youtube.py --item-id drama-ep9-sesudah-curhat \
    --video /tmp/contoh-ep9-dummy.mp4 --playlist-id PLETZ1NB67X6A
```
Hasil: exit 0. Ringkasan request tercetak lengkap: judul 71 karakter
(maks 100), deskripsi 721 karakter, tags drama, category 24, bahasa id,
`privacyStatus: private (DIKUNCI)`, file 31 byte, playlist PLETZ1NB67X6A,
biaya kuota 1600 unit upload + 50 unit playlist dari 10000/hari, endpoint
`POST .../upload/youtube/v3/videos?uploadType=resumable&part=snippet,status`.
Ditutup: `DRY-RUN: validasi lolos. TIDAK ada panggilan API, TIDAK ada upload.`

### Uji 3 — YouTube `--live` tanpa `--approval-file` → DITOLAK
```
python3 skrip/upload_youtube.py --item-id drama-ep9-sesudah-curhat \
    --video /tmp/contoh-ep9-dummy.mp4 --live
```
Hasil: exit 1 — `ERROR: Mode --live WAJIB disertai --approval-file
(JSON persetujuan Seed...). Upload DITOLAK.`

### Uji 4 — Facebook dry-run teks bebas
```
python3 skrip/post_facebook.py --text "Halo, ini contoh draf posting Page Akun Receh untuk uji dry-run Fase 4."
```
Hasil: exit 0. Ringkasan tercetak: Page Akun Receh (id 1497552973439451),
jenis teks, teks 71 karakter, endpoint
`POST https://graph.facebook.com/v21.0/1497552973439451/feed`, field
`['message']`. Ditutup: `DRY-RUN: validasi lolos. TIDAK ada panggilan API,
TIDAK ada posting.`

### Uji 5 — Facebook `--live` tanpa `--approval-file` → DITOLAK
```
python3 skrip/post_facebook.py --text "teks uji" --live
```
Hasil: exit 1 — `ERROR: Mode --live WAJIB disertai --approval-file
(JSON persetujuan Seed...). Posting DITOLAK.`

### Uji 6 — Facebook `--item-id` channel Threads → DITOLAK (pengaman channel)
```
python3 skrip/post_facebook.py --item-id threads-bujeel01-drify-20261209 --text "teks uji"
```
Hasil: exit 1 — `ERROR: Item 'threads-bujeel01-drify-20261209' channel-nya
'threads-bujeel01', bukan 'facebook-akun-receh'. Skrip ini HANYA posting ke
Page Akun Receh — jangan pernah posting drama ke profil pribadi.`

### Uji 7 — YouTube `--video` menunjuk file yang tidak ada
```
python3 skrip/upload_youtube.py --item-id drama-ep9-sesudah-curhat --video /tmp/tidak-ada-ep9.mp4
```
Hasil: exit 1 — `ERROR: File video TIDAK DITEMUKAN: /tmp/tidak-ada-ep9.mp4
(File belum ada — mungkin episode belum diunduh/digabung. Dry-run berhenti
di sini, bukan crash tanpa pesan.)`

### Uji 8 — YouTube item id tidak ada di konten-bank.json
```
python3 skrip/upload_youtube.py --item-id tidak-ada --video /tmp/contoh-ep9-dummy.mp4
```
Hasil: exit 1 — `ERROR: Item 'tidak-ada' tidak ditemukan di
.../konten-bank.json.`

## Yang TIDAK bisa diuji (dan kenapa)

1. **Upload/posting NYATA (`--live`)** — sengaja tidak diuji: butuh (a) token
   OAuth YouTube / Page access token Facebook yang hanya bisa dibuat Seed
   dari HP-nya (lihat `panduan-setup-api.md`), dan (b) file persetujuan Seed.
   Keduanya belum ada. Menguji live tanpa itu akan melanggar aturan tugas.
2. **Alur refresh token OAuth YouTube** — butuh `refresh_token` asli; tidak
   ada token untuk diuji. Kode refresh mengikuti pola standar Google OAuth2
   (POST ke `https://oauth2.googleapis.com/token`).
3. **Upload video Facebook (multipart) dan upload resumable YouTube
   (chunk 8 MB)** — jalur live-nya hanya berjalan dengan token asli; logika
   chunk/multipart ditulis mengikuti dokumentasi resmi kedua API, tapi belum
   terbukti terhadap server sungguhan. Uji live pertama harus diawasi (file
   kecil, video private) begitu token Seed jadi.
4. **App review Meta** — apakah permission `pages_manage_posts` butuh review
   untuk Page Akun Receh hanya ketahuan saat Seed setup (panduan bagian B.5).
5. **Item Facebook di konten-bank.json** — saat ini belum ada satu pun item
   ber-channel `facebook-akun-receh` di bank, jadi uji `--item-id` Facebook
   baru teruji lewat penolakan channel (Uji 6), belum lewat item Facebook
   sungguhan. Begitu ada item Facebook pertama, ulangi Uji 4 dengan
   `--item-id` itu.

## Catatan kebersihan

- File dummy `/tmp/contoh-ep9-dummy.mp4` sudah dihapus sesudah uji.
- Folder `skrip/__pycache__/` hasil `py_compile` sudah dihapus.
- `index.html`, `README.md`, dan `konten-bank.json` tidak disentuh (mtime
  lebih tua dari file Fase 4). Tidak ada push ke GitHub.
- Tidak ada token/secret/kredensial di file mana pun (dicek manual +
  grep; yang ada hanya nama variable/env dan teks panduan).
