# Kantor Seed

Bank konten + antrean sebagai **data bersama** untuk semua channel Seed.
Satu file state (`konten-bank.json`) yang dibaca dan ditulis oleh semua cron
Dorry — bukan lagi catatan tersebar di memory dan file-file terpisah.

Fase 1–5 dari sistem "Kantor" (riset: `~/workspace/riset-kantor-yogi/laporan.md`).
Terinspirasi dashboard "Kantor" Yogi Hermawan, dibangun sendiri versi Seed,
gratis, tanpa beli apa pun. Status: Fase 1 bank konten, Fase 2 dashboard live,
Fase 3 tiga peran agen, Fase 4 skrip + panduan API, Fase 5 analitik — semuanya
selesai dibangun 9 Des 2026. Yang masih butuh Seed: Page token Facebook Akun Receh (Fase 4) — lihat `panduan-setup-api.md`. OAuth YouTube SELESAI 9 Des 2026 21:26 WIB (token tersimpan, SeedTV ID 37 subscriber, 8 video).

Repo: https://github.com/seed949/kantor-seed

## Channel yang dilacak

| Channel | Keterangan |
|---|---|
| `youtube-seedtv` | YouTube SeedTV ID — serial drama "Suamiku Selingkuh dengan Sepupuku Sendiri" |
| `facebook-akun-receh` | Facebook Page Akun Receh (belum ada item — drama Reels diparkir) |
| `threads-bujeel01` | Threads @bujeel01 — affiliate Shopee (Indonesia) |
| `threads-masbud94` | Threads @masbud.94 — affiliate Amazon (English/US) |
| `tiktok-seed10270` | TikTok @seed10270 — seri "Gimana kalau" |
| `pinterest` | Pinterest @multy0 — board "Sleep Essentials", link Amazon |
| `adobe-stock` | Adobe Stock contributor "Multy 01" |
| `lynk` | Toko Lynk.id https://lynk.id/tyaid |
| `hackathon` | Hackathon Open Agentic Web — DramaDesk |
| `makefun` | Make.fun — bounty gratis (lomba menulis) |

## Skema `konten-bank.json`

```json
{
  "meta": {
    "nama": "Kantor Seed — bank konten + antrean",
    "version": 1,
    "last_updated": "2026-12-09",
    "deskripsi": "...",
    "flow_kredit": {
      "akun": [
        {"email": "multy.user01@gmail.com", "saldo": 0,
         "refresh": "2026-12-10T06:04:00+07:00"}
      ],
      "catatan": "..."
    },
    "threads_limit": {
      "bujeel01": "...",
      "masbud94": "..."
    }
  },
  "items": [
    {
      "id": "drama-ep9-sesudah-curhat",
      "judul": "Drama Ep 9 — Sesudah Curhat ...",
      "channel": "youtube-seedtv",
      "jenis": "drama-episode",
      "status": "produksi",
      "jadwal": "Menunggu Seed unduh klip + gabung ...",
      "link": "https://www.youtube.com/playlist?...",
      "detail": { "...": "..." },
      "catatan": "..."
    }
  ]
}
```

- `id`: unik, kebab-case, diawali channel atau topik (`drama-`, `threads-`,
  `pinterest-`, `adobe-`, `tiktok-`, `hackathon-`).
- `judul`: nama yang dibaca manusia.
- `channel`: salah satu dari tabel di atas.
- `jenis`: bebas per channel, mis. `drama-episode`, `balasan-jualan`,
  `postingan-jualan`, `komentar-link`, `pin`, `upload-batch`, `gambar`,
  `video`, `aplikasi-web`.
- `status`: lihat tabel status di bawah.
- `jadwal`: string tanggal/waktu WIB atau `null` kalau belum terjadwal.
- `link`: URL hasil publikasi, atau `null` kalau belum terbit.
- `detail`: objek bebas — id eksternal (post_id, ASIN, Adobe ID), draf teks,
  produk, file lokal, dsb. Jangan taruh kata sandi, token, atau OTP di sini.
- `catatan`: konteks penting — blokir, peringatan, sumber, hal yang belum
  terverifikasi.

## Arti tiap status

| Status | Arti | Contoh |
|---|---|---|
| `ide` | Ide tercatat, belum digarap | Tema foto Adobe berikutnya; produk Pinterest fase 10–14 Des |
| `naskah` | Draf sudah ditulis, menunggu persetujuan Seed | Balasan @tigapuluhlimabelas (Azarine Primer) |
| `produksi` | Sedang dibuat (generate/rakit/kode) | Ep 9 (klip selesai, menunggu unduh + gabung); DramaDesk |
| `antre` | Siap/sudah disetujui, menunggu giliran kirim | Balasan @afleoni (retry 10 Des 10:00); komentar link Yescool |
| `terposting` | Sudah terbit / sudah di-submit | Postingan DRIFY 9 Des; 4 pin 9 Des; batch Adobe 18 file; V6 TikTok |
| `gagal` | Gagal dan butuh keputusan (bukan sekadar antre) | Dipakai kalau retry sudah habis atau dibatalkan Seed |

Alur normal: `ide` → `naskah` → `produksi` → `antre` → `terposting`.
`gagal` keluar dari alur — jangan timpa status gagal dengan `antre` tanpa
keputusan Seed.

## Cara cron Dorry membaca/menulis file ini

Aturan untuk semua cron (Threads, Pinterest, Adobe, drama, TikTok, hackathon):

1. **Baca dulu sebelum kerja.** Ambil item yang relevan dengan channel itu
   dari `konten-bank.json` (versi terbaru di `main` repo ini).
2. **Tulis balik setelah kerja.** Update status, `jadwal`, `link`, dan
   `catatan` item yang dikerjakan; tambahkan item baru untuk pekerjaan baru
   (ide/kandidat yang ditemukan run itu). `meta.last_updated` diisi tanggal
   run.
3. **Satu penulis dalam satu waktu.** Update lewat GitHub API (blob → tree →
   commit → ref, atau contents API untuk satu file). Kalau update gagal
   karena konflik (SHA kedaluwarsa), baca ulang file terbaru lalu coba lagi
   — jangan timpa buta.
4. **Jangan tulis rahasia.** Tidak ada kata sandi, token, OTP, atau kode
   klaim di file ini. Repo ini publik.
5. **Aturan Seed tetap berlaku.** Publish/balas Threads dan upload ke akun
   publik tetap butuh persetujuan fresh Seed — file ini hanya antrean dan
   draf, bukan izin otomatis.
6. **Jangan ubah skema tanpa update README ini.** Kalau ada field baru,
   dokumentasikan dulu di sini.

## Dashboard live (Fase 2 — selesai 9 Des 2026)

- URL: https://seed949.github.io/kantor-seed/ (GitHub Pages, branch `main`, root)
- Halaman statis `index.html` — satu file, tanpa build step, tanpa backend.
  Membaca `konten-bank.json` dari repo yang sama (path relatif) lalu menampilkan:
  ringkasan per status & per channel, antrean (antre + naskah, termasuk draf
  teks yang bisa dibuka), sedang produksi, baru terposting, ide berikutnya,
  serta panel status akun (kredit Flow + limit tulis Threads).
- Label Bahasa Indonesia, responsif untuk HP Android, ikut mode terang/gelap
  sistem. Kalau data gagal dimuat, tampil pesan error yang jelas (bukan halaman
  kosong). Ada tombol "Muat ulang data".
- Verifikasi live 9 Des 2026: halaman termuat, `konten-bank.json` tersaji dari
  origin yang sama, dan render menampilkan hitungan yang cocok — total 20 item
  (ide 8, naskah 1, produksi 2, antre 2, terposting 7, gagal 0).

### Cara merevisi dashboard

- **Revisi data** (tambah/ubah item, status, jadwal): ubah `konten-bank.json`
  saja — dashboard otomatis menampilkan data baru setelah push, tanpa ubah
  `index.html`.
- **Revisi tampilan** (tambah bagian, ubah warna/label): ubah `index.html`,
  lalu push ke `main` — GitHub Pages rebuild otomatis (±1 menit).
- **Jangan** taruh kata sandi, token, atau OTP di file mana pun di repo ini
  (repo publik).

Sisa rencana Fase 2 (belum): cron VPS Altare yang push update state ke GitHub
setiap selesai run (pola git push via GitHub API — sudah terbukti di
dramadesk/bridge-amazon). Space "Kantor" 3D yang ada tetap dipakai sebagai
tampilan; dashboard data ini pelengkapnya.

## Status Fase 3–5 — SELESAI 9 Des 2026

- **Fase 3 — tiga peran agen formal** (Dorry = kepala produksi/leader, bukan
  3 akun terpisah): brief peran di `agen/agen-riset-naskah.md`,
  `agen/agen-produksi.md`, `agen/agen-posting-analitik.md`; cara kerja tim di
  `cara-kerja-tim.md`; penugasan awal ke pekerjaan nyata di
  `penugasan-awal.md`; spesifikasi cron worker di `agen/cron-worker.md`
  (spesifikasi saja — tidak ada cron baru yang dibuat/diaktifkan).
- **Fase 4 — posting via API resmi (persiapan):** skrip `skrip/upload_youtube.py`
  (YouTube Data API v3, upload selalu `private`, dry-run default, live hanya
  dengan `--live` + file persetujuan) dan `skrip/post_facebook.py` (Graph API
  ke Page Akun Receh, aturan yang sama); hasil uji dry-run di
  `skrip/TEST-DRY-RUN.md`; panduan setup untuk Seed di
  `panduan-setup-api.md` (buat proyek Google Cloud + OAuth di HP sendiri — **SELESAI 9 Des 2026 21:26 WIB, token tersimpan + terverifikasi SeedTV ID 37 subscriber/8 video** — buat Facebook App + Page token; Blogger dilewati karena Seed belum punya
  blog). **Facebook masih butuh Page token Seed; upload YouTube via API sudah bisa jalan.**
- **Fase 5 — analitik otomatis (persiapan):** `skrip/threads_insights.py`
  (baca insights Threads via threads-cli, read-only) + `statistik.json`
  (snapshot nyata 3–9 Des 2026: @bujeel01 1.220 views / @masbud.94 365 views)
  + `statistik-schema.md` + `laporan-mingguan-template.md` + spesifikasi
  analitik YouTube di `analitik-youtube-spec.md` (juga digabung ke
  `panduan-setup-api.md` bagian D; butuh OAuth yang sama dengan Fase 4).

Catatan build Fase 3–5: `BUILD-NOTES-FASE3-5.md`.

## Yang TIDAK dilakukan di repo ini

- Menghidupkan lagi Ruang Diskusi di aplikasi Muse Multi HP (Seed sudah
  perintahkan hapus).
- Membeli apa pun (token, akun, proxy, tools berbayar).
- Menghubungi Yogi atau siapa pun.
- Otomasi login medsos yang dilarang platform; posting lewat API resmi atau
  jalur yang sudah terbukti (threads-cli, browser).
