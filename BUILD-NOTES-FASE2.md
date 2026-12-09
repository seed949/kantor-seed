# BUILD-NOTES — Fase 2: Dashboard live (9 Des 2026)

## Yang dibangun

- `index.html` (14.317 byte, satu file statis, tanpa build step / backend / dependensi berbayar)
  di root repo `seed949/kantor-seed`.
- GitHub Pages diaktifkan via API: branch `main`, path root, HTTPS enforced.
  URL live: https://seed949.github.io/kantor-seed/
- `README.md` diperbarui: bagian "Dashboard live" + cara revisi.

## Isi dashboard (semua dari `konten-bank.json`, fetch path relatif)

1. Ringkasan: hitungan per status (6 kartu) + tabel per channel (9 channel).
2. Antrean: item status `antre` + `naskah` dengan jadwal, catatan, dan draf teks
   yang bisa dibuka (`<details>`) — termasuk balasan @afleoni (retry 10 Des 10:00)
   dan komentar link Yescool.
3. Sedang produksi: Ep 9 "Sesudah Curhat" + DramaDesk (dengan tenggat 11 Jan 2027).
4. Baru terposting: diurutkan jadwal terbaru dulu, tautan bisa diklik.
5. Ide berikutnya: daftar ringkas 8 ide (Pinterest fase 10–14 Des + tema Adobe).
6. Panel status akun: tabel kredit Flow per akun Google + jam refresh, dan
   limit tulis Threads teramati (@bujeel01 ~4/24 jam, @masbud.94 ~5–8/24 jam).
7. "Terakhir diperbarui" dari `meta.last_updated` + tombol "Muat ulang data".
8. Kalau fetch gagal: pesan error jelas, bukan halaman kosong.

## Verifikasi (9 Des 2026, semua lolos)

- `konten-bank.json` lokal cocok dengan remote (blob SHA identik:
  `abdccf39478b1905a0d2c442000d724b64ccc386`).
- GitHub Pages: build pertama status `building` lalu `built`, tanpa error.
- Halaman live termuat (judul "Kantor Seed — Dashboard").
- `konten-bank.json` tersaji dari origin Pages yang sama
  (https://seed949.github.io/kantor-seed/konten-bank.json) — jadi fetch
  halaman berhasil di browser nyata (satu origin, tanpa masalah CORS).
- Render diuji dengan harness Node (script `index.html` dijalankan dengan data
  `konten-bank.json` asli): grid status [8, 1, 2, 2, 7, 0] untuk
  [ide, naskah, produksi, antre, terposting, gagal]; total 20; per-channel
  [1, 0, 3, 1, 1, 8, 5, 0, 1]; semua item kunci muncul (@afleoni, Yescool,
  @tigapuluhlimabelas, Ep 9, DramaDesk, DRIFY, V6 TikTok, kredit Flow).
- Sintaks JS lolos `node --check`.

Catatan: text-fetch/crawler hanya menampilkan shell statis ("Memuat data…")
karena tidak menjalankan JavaScript — itu normal. Di browser HP Seed,
data tampil setelah fetch selesai.

## Cara merevisi nanti

- **Revisi data:** ubah `konten-bank.json` saja, push ke `main`. Dashboard
  otomatis menampilkan data baru. Tidak perlu sentuh `index.html`.
- **Revisi tampilan:** ubah `index.html`, push ke `main`. GitHub Pages rebuild
  otomatis ±1 menit. Cek status build lewat API
  `GET /repos/seed949/kantor-seed/pages/builds/latest` (status harus `built`).
- **Tambah channel baru:** tambah label di `CHANNEL_LABEL` + `CHANNEL_ORDER`
  di `index.html`, dan entri di tabel channel `README.md`.
- **Tambah status baru:** tambah entri di `STATUS_ORDER` + `STATUS_LABEL` +
  warna CSS (`.stat.st-<nama>` dan `.badge.st-<nama>`) di `index.html`, dan
  baris di tabel status `README.md`.

## Yang TIDAK dilakukan

- Tidak membeli apa pun; tidak menghubungi siapa pun; Gmail tidak dibuka.
- Tidak ada cron yang diubah; aplikasi Muse Multi HP dan Ruang Diskusi tidak disentuh.
- Belum: cron VPS Altare untuk push update otomatis (sisa rencana Fase 2),
  Fase 3–5 (peran agen formal, posting API, analitik).
