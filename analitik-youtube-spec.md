# Spesifikasi Analitik YouTube — Kantor Seed (Fase 5)

> **SPESIFIKASI SAJA — bukan implementasi, bukan kredensial.**
> Dokumen ini menjelaskan endpoint dan metrik apa yang akan ditarik untuk
> analitik YouTube SeedTV ID, supaya koordinator bisa menggabungkannya ke
> `panduan-setup-api.md` (Fase 4). Tidak ada token, key, atau kredensial
> apa pun di dokumen ini, dan tidak boleh ditambahkan.

## Prasyarat (sama dengan Fase 4)

Analitik YouTube memakai **OAuth yang SAMA dengan Fase 4** — satu proyek
Google Cloud, satu kali proses persetujuan oleh Seed:

- Seed membuat proyek Google Cloud (gratis) dan mengaktifkan
  **YouTube Data API v3** dan **YouTube Analytics API**.
- Seed menjalankan OAuth dan mengklik persetujuan di HP-nya sendiri
  (Dorry tidak bisa mewakilkan klik ini).
- Token hasil OAuth dipakai untuk upload (Fase 4) **dan** untuk analitik
  (Fase 5) — tidak perlu OAuth kedua.

Status saat ini (9 Des 2026): **OAuth belum tersedia.** Sampai Seed
menyelesaikannya, channel `youtube-seedtv` di `statistik.json` hanya berisi
catatan "butuh OAuth Fase 4 — belum tersedia".

## Endpoint yang dipakai

### 1. `channels.list` — info dasar channel

- **Tujuan:** jumlah subscriber SeedTV ID saat ini + id channel yang benar.
- **Parameter:** `part=snippet,statistics`, `mine=true` (channel milik akun
  yang OAuth).
- **Yang dibaca:** `statistics.subscriberCount`, `statistics.videoCount`,
  `statistics.viewCount`, `snippet.title`.
- **Biaya kuota:** 1 unit per panggilan (murah).

### 2. `videos.list` — statistik per video

- **Tujuan:** views/likes/komentar per episode drama (Ep 1–9 dst.) supaya
  bisa dibandingkan mana episode yang paling ditonton.
- **Parameter:** `part=snippet,statistics`, `id=<daftar video id, maks. 50
  per panggilan>`, video id diambil dari `konten-bank.json` (link playlist /
  link episode) atau dari `search.list` bila belum tercatat.
- **Yang dibaca per video:** `statistics.viewCount`,
  `statistics.likeCount`, `statistics.commentCount`,
  `snippet.publishedAt`, `snippet.title`.
- **Biaya kuota:** 1 unit per panggilan.

### 3. YouTube Analytics API `reports.query` — views per periode

- **Tujuan:** angka agregat per periode (mingguan) — total views, watch
  time, dan subscriber baru — yang tidak bisa didapat akurat dari
  `videos.list` saja.
- **Parameter:** `ids=channel==MINE`, `startDate` / `endDate` (periode
  laporan, mis. 7 hari terakhir), `metrics=views,estimatedMinutesWatched,
  subscribersGained,subscribersLost`, `dimensions=day` (untuk tren harian).
- **Laporan tambahan (Shorts):** `dimensions=video` +
  `filters=video==<id>` untuk watch time per Shorts, karena metrik Shorts
  (views dari feed Shorts) tercatat terpisah di Analytics.
- **Biaya kuota:** tidak memakan kuota harian YouTube Data API v3
  (Analytics API punya batas pemakaian sendiri yang jauh lebih longgar
  untuk kebutuhan mingguan ini).

## Metrik yang ditarik

| Metrik | Endpoint | Frekuensi | Dipakai untuk |
|---|---|---|---|
| Subscriber (total + gained/lost) | `channels.list` + Analytics `reports.query` | Mingguan | "Yang naik / yang mandek" di laporan mingguan |
| Views total channel per periode | Analytics `reports.query` (`views`, `dimensions=day`) | Mingguan | Tren harian, bandingkan minggu ke minggu |
| Watch time (estimatedMinutesWatched) | Analytics `reports.query` | Mingguan | Menilai apakah penonton betah (Shorts: durasi tonton pendek itu normal — jangan dibandingkan dengan video panjang) |
| Views per video / episode | `videos.list` | Mingguan | Episode mana yang paling laku, bahan putusan lanjut serial |
| Likes & komentar per video | `videos.list` | Mingguan | Sinyal interaksi per episode |

**Yang TIDAK ditarik:** data penonton per individu, demografi detail di
bawah ambang privasi YouTube, dan estimasi penghasilan (channel belum
monetisasi — tidak relevan).

## Frekuensi

- **Mingguan** (bersamaan dengan penulisan laporan mingguan). Analitik
  YouTube tidak perlu harian: angka Shorts stabil setelah 48–72 jam, dan
  kuota Data API (10.000 unit/hari, 1.600 unit per upload) harus dihemat
  untuk upload Fase 4.
- Periode laporan: Senin–Minggu (WIB), sama dengan template laporan
  mingguan. `channels.list` boleh dipanggil tiap run mingguan untuk
  subscriber saat ini.

## Ke mana hasilnya ditulis

- Hasil agregat mingguan masuk ke `statistik.json`, channel
  `youtube-seedtv`, dengan field yang sama polanya dengan channel Threads
  (angka + `catatan` berisi sumber dan tanggal tarik). Skema lengkapnya
  ditambahkan ke `statistik-schema.md` saat implementasi dimulai —
  **jangan ubah nama channel `youtube-seedtv`** supaya dashboard Fase 2
  tidak rusak.
- Rincian per video (views/likes per episode) disimpan di
  `konten-bank.json` pada item episode yang bersangkutan (field baru,
  mis. `detail.statistik_youtube`), bukan di `statistik.json`.

## Catatan penting

- **Proyek API yang belum terverifikasi Google hanya bisa upload sebagai
  private** — video harus diubah ke publik manual di YouTube Studio.
  Ini batasan Fase 4, bukan Fase 5, tapi memakai proyek yang sama.
- **Kuota Data API v3 default 10.000 unit/hari** — analitik mingguan di
  atas hanya memakai puluhan unit, jadi tidak mengganggu jatah upload
  (~6 upload/hari @ 1.600 unit).
- **SeedTV ID adalah channel Shorts drama.** Metrik yang paling berarti:
  views per episode + subscriber gained. Watch time Shorts selalu kecil
  (video 2 menit) — jangan jadikan patokan utama.
- Semua panggilan memakai token OAuth Seed yang disimpan di alur aman
  Fase 4 — **tidak ada kredensial di repo ini** (repo publik).
