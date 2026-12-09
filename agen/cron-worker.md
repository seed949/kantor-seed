# Cron Worker — Kantor Seed (Fase 3)

**Tanggal:** 9 Desember 2026
**Status:** SPESIFIKASI SAJA — jangan membuat atau mengaktifkan cron baru dari
dokumen ini. Cron baru hanya dibuat/diaktifkan atas perintah Dorry/Seed.

Dokumen ini menetapkan cron worker tiap peran: nama job yang disarankan,
jadwal yang mengikuti ritme yang sudah ada, dan apa yang dibaca/ditulis di
`konten-bank.json` tiap run. Semua jadwal di bawah ini WIB.

---

## 1. Prinsip umum

- **Satu run = satu peran + satu tujuan.** Jangan mencampur kerja Riset,
  Produksi, dan Posting dalam satu job.
- **Setiap run membaca `konten-bank.json` dulu** (status item, saldo Flow,
  limit Threads) dan **menulis kembali** hasilnya (status baru, catatan,
  post_id/link) + **satu file log run** (lihat `cara-kerja-tim.md` bagian 5).
- **Tidak ada run yang mengirim/posting tanpa persetujuan fresh Seed.**
  Run yang butuh persetujuan berhenti di tahap "draf diajukan" dan menunggu
  Seed — run berikutnya (atau Dorry) yang melanjutkan setelah persetujuan ada.
- **Kena HTTP 429 = run berhenti.** Job tidak mencoba ulang sendiri di hari
  yang sama; retry dijadwalkan besok lewat `jadwal` item.
- **Nama job baru memakai awalan peran** supaya jelas pemiliknya di daftar
  cron: `riset-*`, `produksi-*`, `posting-*`. Job lama yang sudah ada
  (mis. `threads-affiliate-*`, `threads-reply-selling-*`) tetap dipakai
  dengan namanya sampai Dorry memutuskan menggantinya.

---

## 2. Cron worker Agen Riset & Naskah

### 2.1 `riset-utas-pagi` (disarankan)
- **Jadwal:** setiap hari ~09:00 WIB, sebelum run posting pagi 09:31.
- **Tugas:** tulis utas pagi @bujeel01 (masalah kehidupan, format KESALAHAN →
  AKIBAT → TIPS) atau, sesekali, utas panduan pilih produk.
- **Baca:** `konten-bank.json` (item `threads-bujeel01`, status `ide`/
  `terposting` — topik apa yang sudah dipakai), `rotation-state.md`
  (topik/hook yang sudah dipakai, pembuka tips yang sudah dipakai).
- **Tulis:** draf utas lengkap ke item terkait (status `naskah`) + log
  `log/riset-naskah-YYYY-MM-DD-HHMM.md`. Serah terima ke Posting & Analitik
  untuk diajukan ke Seed.

### 2.2 `riset-reply-selling` (disarankan — pendamping run reply-selling)
- **Jadwal:** setiap hari ~12:40 dan ~19:00 WIB, sebelum run reply-selling
  13:07 dan 19:23.
- **Tugas:** cari 2–3 utas target yang nyambung (rekomendasi skincare/
  flatshoes/ide konten), tulis draf balasan (rumus 1 masalah → 1 produk →
  1 alasan), catat kandidat yang ditolak + alasannya.
- **Baca:** `konten-bank.json` (item balasan `naskah`/`antre` — jangan
  meneliti ulang target yang sudah ditolak/dikirim), `rotation-state.md`
  (produk + id balasan yang sudah dikirim).
- **Tulis:** draf balasan lengkap ke item baru/existing (status `naskah`) +
  log run. Serah terima ke Posting & Analitik.

### 2.3 `riset-pinterest-verifikasi` (disarankan)
- **Jadwal:** setiap hari ~08:00 WIB, sebelum run pin Pinterest ~08:37.
- **Tugas:** verifikasi ASIN + stok produk pin hari itu (web search, jangan
  tebak ASIN); siapkan judul pin + angle.
- **Baca:** `konten-bank.json` (item `pinterest` status `ide` — terutama
  yang `detail.asin: null`).
- **Tulis:** `detail.asin`, `detail.link_produk`, `catatan` (tanggal
  verifikasi + bukti stok); status `ide` → `naskah` bila terverifikasi.

### 2.4 `riset-tren-mingguan` (disarankan)
- **Jadwal:** Senin ~07:00 WIB (mingguan).
- **Tugas:** riset tren minggu ini (drama, TikTok "gimana kalau", tema Adobe
  lokal, produk tidur Natal) dan tambah ide baru ke bank.
- **Baca/tulis:** item baru status `ide` + log run mingguan.

---

## 3. Cron worker Agen Produksi

### 3.1 `produksi-drama-harian` (disarankan)
- **Jadwal:** setiap hari setelah naskah drama final, mengikuti jam refresh
  kredit Flow (cek `meta.flow_kredit` tiap run — mis. multy.user01@gmail.com
  refresh 10 Des 06:04 WIB; otherxxx.003@gmail.com 10 Des 10:32 WIB;
  otherxx.001@gmail.com harian 14:02 WIB; otherxxx.002@gmail.com harian
  14:21 WIB; zeed.gamer01@gmail.com harian 13:54 WIB).
- **Tugas:** generate klip dari prompt final (Veo 3.1 - Lite 10 kredit/klip
  atau Omni 1.2 Flash 30 kredit/klip), QA per frame, catat regen yang perlu.
- **Baca:** item `youtube-seedtv` status `naskah`/`produksi`,
  `meta.flow_kredit` (saldo + jam refresh).
- **Tulis:** status `naskah` → `produksi` → `antre`; `detail` (link project
  Flow, akun/model, kredit terpakai); `catatan` (temuan QA, daftar regen);
  perbarui saldo di `meta.flow_kredit`; log
  `log/produksi-YYYY-MM-DD-HHMM.md`.
- **Berhenti bila:** saldo akun 0 — catat sisa kerja, lanjut setelah refresh.

### 3.2 `produksi-adobe-generate` (ritme yang sudah ada)
- **Jadwal:** setiap hari **09:00 dan 13:00 WIB** (generate).
- **Tugas:** generate file Adobe Stock tema antre (rotasi niche lokal:
  jamu, kopi tubruk, penari Legong, wayang golek — item `adobe-ide-*`
  status `ide`).
- **Baca:** item `adobe-stock` status `ide`.
- **Tulis:** file jadi + status `ide` → `produksi` → `antre`; log run.
- **Batas:** mulai 10 Des maks **8 file/hari** (4 file per sesi generate,
  09:00 + 13:00) — upload 19:00 mengupload SEMUA file antre hari itu
  (keputusan Seed 9 Des 22:42 WIB, menggantikan batas maks 4/hari).
  Kategori "Nature" jangan dipakai.

### 3.3 `produksi-tiktok-rakit` (disarankan)
- **Jadwal:** sesuai jadwal video TikTok berikutnya (V7 belum diputuskan —
  job ini aktif bila ada naskah V7).
- **Tugas:** rakit video "gimana kalau" (1080x1920, 30fps, H.264+AAC) dari
  scene + narasi Sulafat.
- **Baca:** item `tiktok-seed10270` status `naskah`/`produksi`.
- **Tulis:** file MP4 lokal + status → `antre` (upload tetap manual oleh
  Seed dari HP); log run.

### 3.4 `produksi-dramadesk` (disarankan, sampai tenggat)
- **Jadwal:** harian sampai tenggat **11 Jan 2027 23:00 WIB** (atau sesuai
  arahan Dorry per fase).
- **Tugas:** sisa kerja DramaDesk (tes visual, consent-card, chat live,
  komponen komunitas, listing NANDA Index, PR `agentic_websites.md`).
- **Baca/tulis:** item `hackathon-dramadesk` (status `produksi`); log run.
- **Jangan pernah embed LLM key.**

---

## 4. Cron worker Agen Posting & Analitik

### 4.1 Threads @bujeel01 (ritme yang sudah ada — gabungan postingan + reply-selling)

| Job (nama yang sudah ada) | Jadwal | Tugas |
|---|---|---|
| `threads-affiliate-0931` / utas pagi | **09:31** | Utas pagi non-jualan + komen lanjutan. Baca draf dari Riset & Naskah; ajukan ke Seed; kirim setelah setuju. |
| `threads-reply-selling-1307` | **13:07** | Cari utas + ajukan draf balasan (Riset menyiapkan draf; job ini mengeksekusi pengiriman setelah Seed setuju). |
| `threads-affiliate-1300` | **13:00/13:23** | Selling post siang (cap 2/hari; hanya bila 0 selling post hari ini). |
| `threads-affiliate-1900` | **19:08** | Selling post malam (prime time; hanya bila <2 selling post hari ini). |
| `threads-reply-selling-1923` | **19:23** | Balasan jualan malam. |

- **Baca tiap run:** item `threads-bujeel01` status `naskah`/`antre`,
  `meta.threads_limit` (limit teramati @bujeel01 ~4 write/24 jam bergulir;
  siang ketat, sore/malam longgar), `rotation-state.md` (cap harian,
  produk/foto/hook terakhir).
- **Tulis tiap run:** status `antre` → `terposting` + `link` + `post_id`;
  atau tetap `antre` + `jadwal` retry bila 429; perbarui hitungan write di
  `meta.threads_limit`; cek komentar/balasan baru (fetch-post-comments +
  activity-feed); log `log/posting-analitik-YYYY-MM-DD-HHMM.md`.
- **Waktu balasan harus bervariasi** antar slot 13:00/19:00 (aturan Seed
  4 Des) — jangan pakai jam yang sama persis setiap hari.

### 4.2 Threads @masbud94 (ritme yang sudah ada)

| Job (nama yang sudah ada / disarankan) | Jadwal | Tugas |
|---|---|---|
| `posting-masbud94-pagi` (disarankan) | **~08:00** | Postingan Inggris relatable (tanpa jualan). |
| `posting-masbud94-0931` | **09:31** | Cek/utas lanjutan (mengikuti ritme yang tercatat). |
| `posting-masbud94-like` (disarankan) | **~12:05** | Like 6 akun tidur US (handover 7 Des). |
| `posting-masbud94-malam` | **~20:00** | Thread affiliate Amazon Bahasa Inggris + komentar link (disclosure + link). |
| `posting-masbud94-reply` | **~21:34** | Reply-selling: cari utas tidur Bahasa Inggris, balas dengan rumus 1-1-1. |

- **Baca tiap run:** item `threads-masbud94` status `naskah`/`antre`,
  `meta.threads_limit` (limit teramati ~5–8 write/24 jam bergulir).
- **Tulis tiap run:** status → `terposting` + `link` + `post_id`; atau
  tetap `antre` + retry bila 429; log run.
- **NIMBRUNG BOLEH:** reply-selling boleh nimbrung di utas yang sudah
  dibanjiri balasan affiliate — asal balasan Mas Bud beda (rumus 1-1-1).

### 4.3 `posting-pinterest-harian` (ritme yang sudah ada)
- **Jadwal:** setiap hari **~08:37 WIB**.
- **Tugas:** pin 1 produk ke board Sleep Essentials (@multy0) — judul pin +
  disclosure + link produk terverifikasi.
- **Baca:** item `pinterest` status `naskah`/`antre` (ASIN sudah terverifikasi
  oleh Riset & Naskah); pin yang sudah terposting (jangan pin produk yang
  sama dua hari berturut-turut).
- **Tulis:** status → `terposting` + `link` pin; log run.

### 4.4 `posting-adobe-upload` (ritme yang sudah ada)
- **Jadwal:** setiap hari **19:00 WIB** (upload + submit ke review).
- **Tugas:** upload file hasil Produksi (status `antre`) ke Adobe Stock,
  submit ke review (bukan draf), catat Adobe ID tiap file.
- **Batas (diperbarui Seed 9 Des 22:42 WIB):** upload SEMUA file berstatus
  `antre` yang digenerate hari itu (maks 8 file/hari, 2 sesi × 4 file) —
  tidak ada lagi pemilihan 4 terbaik; batas maks 4/hari DIBATALKAN.
- **Baca:** item `adobe-stock` status `antre`; jumlah In review sebelum
  upload.
- **Tulis:** status → `terposting` + `detail.files` (Adobe ID, judul,
  kategori, tipe) + `in_review_setelah_submit`; cek tab Accepted / Not
  accepted pada run berikutnya (diskrepansi 9 Des: 8 file keluar antrean
  review pagi→sore, belum diverifikasi); log run.

### 4.5 `posting-survei-pagi` (ritme yang sudah ada — pengingat, bukan posting)
- **Jadwal:** setiap hari **08:30 WIB**.
- **Tugas:** cek Populix dan ingatkan Seed membuka Ipsos iSay, AttaPoll,
  NusaResearch, dan Jakpat. Dorry tidak bisa cek di dalam keempat aplikasi
  itu di HP Seed — hanya pengingat.
- **Baca/tulis:** tidak menyentuh `konten-bank.json` (bukan item konten);
  log run bila ada temuan.

### 4.6 `posting-retry-afleoni-1000` (sudah ada — contoh retry 429)
- **Jadwal:** **10 Des 2026 10:00 WIB** (satu kali, sudah terjadwal).
- **Tugas:** retry balasan @afleoni — lihat `penugasan-awal.md` Tugas 3A:
  cek duplikat/keramaian dulu, persetujuan fresh, baru kirim.
- **Pola ini berlaku untuk semua retry 429:** satu job retry per item,
  besok, setelah cek duplikat + persetujuan fresh.

### 4.7 `posting-analitik-mingguan` (disarankan — Fase 5)
- **Jadwal:** Minggu ~19:00 WIB (mingguan).
- **Tugas:** tarik statistik (YouTube, Threads insights, Pinterest) yang
  tersedia; tulis laporan mingguan singkat (apa yang naik, apa yang mandek).
- **Baca/tulis:** item `terposting` minggu berjalan; laporan ke Dorry.
  Angka yang tidak tersedia ditulis "belum tersedia" — jangan mengarang.

---

## 5. Ringkasan jadwal harian (WIB)

| Jam | Peran | Job |
|---|---|---|
| 07:00 | Riset (Senin saja) | `riset-tren-mingguan` |
| 08:00 | Riset | `riset-pinterest-verifikasi` |
| 08:00 | Posting | `posting-masbud94-pagi` |
| 08:30 | Posting | `posting-survei-pagi` (pengingat) |
| 08:37 | Posting | `posting-pinterest-harian` |
| 09:00 | Produksi | `produksi-adobe-generate` (sesi 1) |
| 09:00 | Riset | `riset-utas-pagi` |
| 09:31 | Posting | Utas pagi @bujeel01 + @masbud94 |
| 10:00 | Posting | Retry 429 (bila ada — mis. @afleoni 10 Des) |
| 12:05 | Posting | `posting-masbud94-like` (6 akun tidur US) |
| 12:40 | Riset | `riset-reply-selling` (sesi siang) |
| 13:00/13:07 | Posting | Selling post siang + reply-selling siang @bujeel01 |
| 13:00 | Produksi | `produksi-adobe-generate` (sesi 2) |
| 19:00 | Produksi | `produksi-adobe-generate` → `posting-adobe-upload` (19:00) |
| 19:00 | Riset | `riset-reply-selling` (sesi malam) |
| 19:08/19:23 | Posting | Selling post malam + reply-selling malam @bujeel01 |
| 20:00 | Posting | Thread affiliate @masbud94 |
| 21:34 | Posting | Reply-selling @masbud94 |
| Minggu 19:00 | Posting | `posting-analitik-mingguan` |

Catatan: jam-jam di atas mengikuti ritme yang sudah berjalan per 9 Des 2026.
Kalau Dorry mengubah ritme, dokumen ini yang diperbarui — bukan job yang
berjalan diam-diam.
