# BUILD-NOTES — Kantor Seed Fase 1

Dibangun: 9 Des 2026 (malam WIB).
Repo: https://github.com/seed949/kantor-seed (publik, gratis).
Working copy lokal: ~/workspace/kantor-seed/

## Yang dibuat

1. Repo GitHub publik `seed949/kantor-seed` (id 1489889881) via
   `~/workspace/custom-connectors/custom.github/bin/gh_api.py`
   (POST /user/repos; akses terverifikasi dulu lewat GET /user → login seed949).
2. `konten-bank.json` — 20 item, skema meta + items[] (lihat README.md).
3. `README.md` — apa itu Kantor Seed, skema JSON, arti status, aturan
   baca/tulis cron, rencana Fase 2–5.
4. `BUILD-NOTES.md` — file ini.

Upload ke GitHub: README.md dulu lewat contents API (file pertama repo
kosong), lalu konten-bank.json + BUILD-NOTES.md lewat Git Data API
(blobs → tree → commit → ref) — pola yang sama seperti repo Seed lain
(dramadesk, bridge-amazon).

## Sumber tiap item (dibaca langsung, bukan karangan)

- **drama-ep9-sesudah-curhat** — `ep9-prompts-padat-9-12.md` (header: hasil
  run 9 Des 17:31–17:36, 7/7 selesai; Klip 2 regen; Klip 5 insert hilang;
  Klip 6/7 audio dobel) + link klip dari laporan browser run Lite
  9 Des 2026. Adegan 1–8 v4 Omni dari MEMORY.md.
- **threads-bujeel01-afleoni-reply** — `~/workspace/affiliate-posting/rotation-state.md`
  baris 58: draf, persetujuan Seed 19:47 WIB, gagal 429, utas 0 balasan
  19:48 WIB. Jadwal retry 10 Des 10:00 WIB: cron `retry-afleoni-reply-1000`
  **terverifikasi ada** di `cron.list` (runonce@2026-12-10T10:00:00).
- **threads-bujeel01-tigapuluhlimabelas-reply** — rotation-state.md baris 57:
  draf ditulis ulang 13:15 WIB, disetujui 14:59 WIB, kena 429, komentator
  lain sudah rekomendasikan primer lain.
- **threads-bujeel01-drify-20261209** — rotation-state.md baris 86:
  post https://www.threads.com/@bujeel01/post/DgunDHcEylV,
  komen link https://www.threads.net/t/DgunGskkwiV, 19:45–19:46 WIB.
- **threads-masbud94-yescool-link** — MEMORY.md (komentar link Yescool
  8 Des masih pending; thread post 18393966214238414, komen utama
  17979675375076640, teks disetujui + link B092LZLLGF).
- **pinterest-20261209-*** (4 pin) — `~/workspace/pinterest-harian/pinned-log.md`
  bagian 2026-12-09: judul, ASIN, URL pin, link produk.
- **pinterest-fase-1014-*** (4 ide) — `~/workspace/pinterest-harian/produk-gacor-desember.md`
  fase 10–14 Des (Hatch Restore 3, LANEIGE, Kitsch, UGG Tasman II).
  ASIN belum ada di sumber — ditulis null + catatan verifikasi ulang.
- **adobe-batch-20261209** — `hidden_files/upload-2026-12-09.md` (14 file
  pagi + ID Adobe) dan `upload-2026-12-09-siang.md` (4 file siang + ID,
  In review 23 setelah submit, diskrepansi 8 file). Judul Inggris dari
  `adobe-stock-harian/2026-12-09/metadata.md` (item 1–8),
  `metadata-vektor.md` (batik, ikon), `metadata-png.md` (melati isolasi),
  `metadata-set-jasmine.md` + `review-2026-12-09.md` (6 judul pendek set
  jasmine yang dipakai saat upload).
- **adobe-ide-*** (4 tema) — MEMORY.md (tema antre berikutnya: jamu, kopi
  tubruk, penari Legong, wayang golek).
- **tiktok-seed10270-v6-oksigen** — URL + jam tayang dari catatan pengiriman
  Dorry 9 Des 2026 (V6 live ~09:19–09:22 WIB). Catatan: URL ini TIDAK
  ditemukan lagi di file .md mana pun saat grep workspace (paket V6 ditulis
  sebelum posting); sumbernya catatan pengiriman Dorry — minta parent
  verifikasi ulang bila perlu.
- **hackathon-dramadesk** — MEMORY.md + laporan riset (tenggat 11 Jan 2027
  23:00 WIB, Fase 1 live, tes 29/29 & 18/18, URL GitHub Pages).
- **meta.flow_kredit** — MEMORY.md + header ep9-prompts-padat-9-12.md
  (semua akun 0 setelah run Lite 17:36 WIB; refresh multy 10 Des 06:04,
  otherxxx.003 10 Des 10:32, zeed 13:54, otherxx.001 14:02,
  otherxxx.002 14:21; seed.gamer001 tidak diketahui).
- **meta.threads_limit** — rotation-state.md + MEMORY.md (bujeel01 ~4 write
  berhasil/24 jam bergulir, ke-5 kena 429; masbud94 ~5–8 write).

## Yang sengaja TIDAK dimasukkan (dan kenapa)

- **V7 TikTok** — tidak ada faktanya (belum diputuskan) — sesuai perintah.
- **Channel facebook-akun-receh** — belum ada item nyata (drama Reels
  diparkir; bio + rencana 7 one-shot belum diproduksi). Channel tetap
  terdaftar di README agar Fase 2 bisa menampilkan hitungan 0.
- **4 gambar objects-on-white 7 Des (Adobe, belum di-upload)** — tercatat di
  MEMORY.md tapi judul/file pastinya tidak diverifikasi saat build ini;
  tambahkan nanti setelah dicek dari metadata 2026-12-07.
- **URL postingan @afleoni / @tigapuluhlimabelas** — hanya post_id numerik
  yang tercatat di rotation-state.md; URL threads.com memakai kode pendek
  yang tidak bisa ditebak dari post_id, jadi `link` ditulis null dan
  post_id disimpan di `detail`.
- **Token Launch Radar / make.fun / survei / ZoyaLink** — di luar 9 channel
  Fase 1 yang diperintahkan; bisa ditambah sebagai channel baru nanti.

## Status awal (validasi JSON)

- 20 item: ide 8, terposting 7, produksi 2, antre 2, naskah 1, gagal 0.
- Semua `id` unik; JSON lolos `json.load`.
- Channel: pinterest 8, adobe-stock 5, threads-bujeel01 3, youtube-seedtv 1,
  threads-masbud94 1, tiktok-seed10270 1, hackathon 1.
