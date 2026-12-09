# Panduan Setup API — Fase 4 Kantor Seed

**Untuk siapa:** Seed. Semua langkah di sini dikerjakan dari **HP** (Seed tidak
punya PC). Dorry yang menyiapkan perintah dan skripnya; **Seed yang klik**.

**Status (diperbarui 9 Des 2026 23:20 WIB):** YouTube **SELESAI** — OAuth jadi
9 Des 2026 21:26 WIB, token tersimpan, channel SeedTV ID terverifikasi
(37 subscriber, 8 video). Facebook **SELESAI** — App 'Kantor Seed' jadi dan
Page token Akun Receh didapat + terverifikasi 9 Des 2026 23:20 WIB (lihat
bagian B); token tersimpan di koneksi `custom.facebook`. Dua skrip di
folder `skrip/` (`upload_youtube.py` dan `post_facebook.py`) sudah diuji
dalam mode dry-run; `upload_youtube.py` siap dipakai, `post_facebook.py`
siap dipakai lewat wrapper (posting live pertama belum diuji — butuh
persetujuan fresh Seed).

**Aturan yang tetap berlaku:**
- Semua ini **gratis** — tidak ada pembayaran, deposit, atau fee di langkah
  mana pun. Kalau ada halaman yang minta kartu kredit, **berhenti dan tanya
  Dorry dulu**.
- Upload/posting ke akun publik tetap butuh **persetujuan fresh Seed tiap kali**
  — API ini tidak membuat Dorry bisa posting sendiri tanpa Seed.
- **Jangan pernah kirim token/secret/client id ke siapa pun** (termasuk ke
  orang di Facebook/grup). Token itu seperti kunci rumah. Kalau tidak sengaja
  tersebar, kabari Dorry supaya segera dicabut.

---

## A. YouTube — YouTube Data API v3 (untuk upload Shorts SeedTV ID)

**Status: SELESAI 9 Des 2026 21:26 WIB.** Proyek yang kepakai 'My First
Project' (pemilih proyek tidak menunjukkan proyek 'Kantor Seed' saat setup).
Client OAuth 'Kantor Seed Desktop' 279581140223-7536... (terbuat 2x — satunya
279581140223-osas..., jangan dihapus sembarangan). Token tersimpan di
`~/.config/kantor-seed/youtube_token.json`; scope upload + readonly +
yt-analytics.readonly; terverifikasi `channels.list mine=true` (SeedTV ID,
37 subscriber, 8 video).

Tujuan akhir: Dorry bisa upload video drama sebagai **private** lewat API,
lalu Dorry mengubahnya ke publik lewat browser setelah Seed setujui per video.

### A.1. Buat proyek Google Cloud (gratis)

1. Buka browser HP (Chrome), buka https://console.cloud.google.com/
2. Login dengan akun Google yang sama dengan channel **SeedTV ID**.
   (Kalau channel SeedTV ada di akun Google lain, pakai akun itu — jangan akun
   yang salah.)
3. Kalau ini pertama kali: setujui Terms of Service Google Cloud.
4. Ketuk menu proyek di atas (tulisannya biasanya "Select a project" / nama
   proyek lama) → **New Project**.
5. Nama proyek: `Kantor Seed` → **Create**. Tunggu sampai proyek jadi
   (biasanya < 1 menit), lalu pastikan proyek aktif yang terpilih adalah
   `Kantor Seed`.

### A.2. Aktifkan YouTube Data API v3

1. Di Cloud Console, buka menu → **APIs & Services → Library**.
2. Cari `YouTube Data API v3` → buka → ketuk **Enable**.
3. Tunggu sampai statusnya berubah jadi "API enabled".

### A.3. Buat OAuth client (supaya Dorry bisa upload atas nama channel Seed)

1. Menu → **APIs & Services → Credentials**.
2. Ketuk **+ Create Credentials → OAuth client ID**.
3. Kalau diminta "Configure consent screen" dulu:
   - User Type: **External** → Create.
   - App name: `Kantor Seed`, User support email: email Seed, Developer
     contact: email Seed → Save and Continue.
   - Scopes: lewati dulu (nanti ditambah saat otorisasi) → Save and Continue.
   - Test users: **tambahkan email Google channel SeedTV ID** → Save and Continue.
   - **Catatan penting:** selama aplikasi berstatus "Testing" (belum
     terverifikasi Google), hanya email yang terdaftar sebagai Test users yang
     bisa login. Pastikan email channel Seed terdaftar di sini.
4. Kembali ke **Create OAuth client ID**:
   - Application type: pilih **Desktop app** (paling mudah untuk alur ini).
   - Name: `Kantor Seed Desktop` → Create.
5. Akan muncul **Client ID** dan **Client secret**. Ketuk **Download JSON** —
   file ini namanya seperti `client_secret_....json`. **Simpan baik-baik,
   jangan dibagikan ke siapa pun.** Dorry akan minta Seed meletakkannya di
   lokasi yang dipakai skrip (langkah A.5).

### A.4. Jalankan otorisasi (Seed yang klik di HP sendiri)

Langkah ini menghasilkan **token** — bukti bahwa Seed mengizinkan aplikasi
`Kantor Seed` mengupload ke channel-nya. Dorry menyiapkan perintahnya; Seed
yang menjalankan dan mengklik persetujuan.

1. Dorry akan memberikan satu perintah untuk dijalankan (di HP Seed, lewat
   alat yang Dorry pandu — atau Seed jalankan di Termux/tempat yang Dorry
   tunjukkan).
2. Perintah itu membuka satu **link Google** di browser HP Seed.
3. Di halaman Google: pilih akun channel SeedTV ID → akan muncul peringatan
   "Google hasn't verified this app" — ini **normal** untuk proyek yang belum
   terverifikasi. Ketuk **Advanced → Go to Kantor Seed (unsafe)**.
4. Centang izin **"Manage your YouTube videos"** (atau "See, edit, and
   permanently delete your YouTube videos...") → **Allow**.
5. Browser menampilkan **kode** (atau kembali ke aplikasi). Salin kode itu
   dan berikan ke Dorry **lewat chat pribadi ini saja** — kode ini hanya
   berlaku sekali dan langsung ditukar jadi token, lalu Dorry simpan tokennya
   di luar repo.
6. Selesai: token tersimpan di `~/.config/kantor-seed/youtube_token.json`
   (di luar repo — repo ini publik, token tidak boleh masuk repo).

> Kalau di langkah 3 tidak ada tombol "Advanced", berarti email channel Seed
> belum terdaftar sebagai Test users (langkah A.3 poin 3). Daftarkan dulu,
> lalu ulangi.

### A.5. Di mana token disimpan (untuk Dorry, bukan Seed)

- Token OAuth: `~/.config/kantor-seed/youtube_token.json`
  (env `KANTOR_YT_TOKEN_FILE` kalau mau pindah lokasi)
- Client secret: `~/.config/kantor-seed/client_secret.json`
  (env `KANTOR_YT_CLIENT_SECRET_FILE`)
- Skrip membaca keduanya dari lokasi itu. **Tidak ada token/secret yang
  ditulis di dalam repo.**

### A.6. Kuota — yang perlu Seed tahu

- Kuota default proyek gratis: **10.000 unit/hari**.
- 1x upload video (`videos.insert`) = **1.600 unit** → maks **~6 upload/hari**.
- Kebutuhan Seed hanya 1–2 upload/hari, jadi kuota **lebih dari cukup**.
- Kalau kuota habis, skrip berhenti sendiri dengan pesan `quotaExceeded` —
  video tidak ter-upload, coba lagi besok. Tidak ada denda, tidak ada tagihan.

### A.7. Private-only — yang paling penting

- **Proyek yang belum terverifikasi Google HANYA bisa upload sebagai
  private.** Ini aturan Google, bukan aturan Dorry.
- Karena itu skrip **dikunci** ke `privacyStatus: "private"` — tidak bisa
  diubah jadi publik lewat API.
- **Cara video diubah ke publik:** **Dorry yang mengubah lewat browser**
  (YouTube Studio, login akun SeedTV ID) **setelah Seed setujui per video**.
  Seed TIDAK perlu buka Studio sendiri. Dorry tidak perlu mengabari tiap
  kali — Seed dapat notifikasi YouTube sendiri; kabari hanya kalau gagal.
- Momen inilah persetujuan publiknya: video tidak akan pernah tayang publik
  tanpa persetujuan Seed per video — yang berubah hanya siapa yang mengklik,
  bukan siapa yang memutuskan.
- (Opsional, nanti saja) Kalau suatu hari Seed mau proyeknya terverifikasi
  Google supaya bisa upload langsung publik, itu proses pengajuan terpisah di
  Google Cloud Console — tidak wajib untuk Fase 4 jalan.

---

## B. Facebook — Graph API (untuk posting ke Page Akun Receh)

Tujuan akhir: Dorry bisa posting teks/foto/video ke **Page Akun Receh**
(page id `1497552973439451`) lewat API resmi. Drama Reels hanya ke Page ini —
**tidak pernah ke profil pribadi**.

**Status 9 Des 2026 23:20 WIB: SELESAI** — Page access token Akun Receh
sudah didapat dan terverifikasi (GET Page mengembalikan id
`1497552973439451`, nama "Akun Receh"). Token tersimpan di koneksi terdaftar
`custom.facebook` (Secure Vault), bukan di file. App 'Kantor Seed' dibuat
malam 9 Des setelah verifikasi nomor HP Meta akhirnya lolos; kasus
penggunaan "Kelola segala sesuatu di Halaman Anda" (Pages API); email kontak
aplikasi seed.gamer001@gmail.com. Login developer harus pakai akun Facebook
utama/pribadi Seed (Budi Abu Maryam), bukan akun Page. Opsi verifikasi kartu
kredit **TIDAK dipakai**. App masih mode pengembangan ("Belum diterbitkan")
— cukup untuk posting ke Page milik Seed sendiri; postingan pertama harus
dicek visibilitasnya dari akun lain sebelum dianggap publik.

### B.1. Buat Facebook App

1. Buka browser HP, buka https://developers.facebook.com/
2. Login dengan akun Facebook Seed (yang menjadi admin Page Akun Receh).
3. Menu **My Apps → Create App**.
4. Pilih kasus penggunaan **"Kelola segala sesuatu di Halaman Anda"**
   (Pages API) → Next. (Tidak ada pilihan tipe "Other" di alur baru Meta —
   tipe aplikasi mengikuti kasus penggunaan.)
5. App name: `Kantor Seed`, App contact email: email Seed → **Create App**.
   (Mungkin diminta verifikasi kata sandi / kode — itu normal.)

### B.2. Tambah produk Graph API

1. Di dashboard App, cari **Add Product** / **Use cases**.
2. Tambahkan **Facebook Login** (untuk alur otorisasi) — Graph API sendiri
   sudah tersedia di semua App.
3. Buka menu **Tools → Graph API Explorer** (untuk langkah B.3).

### B.3. Ambil Page access token untuk Page Akun Receh

1. Di Graph API Explorer, pilih aplikasi **Kantor Seed** di kanan atas.
2. Ketuk **Generate Access Token** → pilih izin (permissions) ini:
   - `pages_show_list`
   - `pages_read_engagement`
   - `pages_manage_posts`
   - `pages_manage_engagement` (untuk balas komentar nanti)
   - `pages_read_user_content` — **wajib ikut**: `pages_manage_engagement`
     diam-diam butuh izin ini sebagai dependensi; kalau tidak ditambahkan,
     dialog OAuth gagal dengan `Invalid Scopes: pages_read_user_content`
     padahal izin itu tidak pernah diminta. (Jebakan ini sempat membuat
     Dorry salah arah menyuruh menghapusnya — yang benar menambahkannya.)
   Izin-izin di atas harus ditambahkan dulu di halaman **Kustomisasikan**
   kasus penggunaan (tabel "Izin dan fitur", tombol "+ Tambah" per baris)
   sampai statusnya "Siap untuk pengujian", kalau tidak, Explorer tidak
   bisa menambahkannya (awalnya cuma 2 izin yang bisa dipilih).
   Lalu **Generate**.
3. Login Facebook (kalau diminta) dan izinkan aplikasi mengakses Page Akun Receh.
4. Token yang muncul adalah **User access token (pendek)** — berlaku sekitar
   1–2 jam. Jangan pakai yang ini untuk skrip.
5. Untuk mendapatkan **Page access token**:
   - Di Graph API Explorer, jalankan query: `GET /me/accounts`
   - Di hasilnya, cari Page **Akun Receh** — di situ ada `access_token`
     khusus Page itu. Salin token itu.
   - Token Page dari langkah ini masih **pendek** (berlaku ~1 jam) kalau user
     token-nya pendek.
6. Untuk **token panjang** (yang dipakai skrip):
   - Buka https://developers.facebook.com/tools/debug/accesstoken/ (Access
     Token Debugger) → tempel **user token** → ketuk **Extend Access Token**.
     Token user panjang yang dihasilkan berlaku **~60 hari**.
   - Kembali ke Graph API Explorer, ganti isi kolom Token Akses dengan
     token user panjang itu, jalankan lagi `GET /me/accounts` — token Page
     Akun Receh yang muncul dari situ **tidak kedaluwarsa** (Page token dari
     user token panjang memang tidak punya masa berlaku; cek di Debugger —
     harus tertulis Expires: Never).
   - Token user panjang perlu diperpanjang tiap ~60 hari dengan cara yang
     sama, lalu ulangi `GET /me/accounts` untuk token Page yang baru
     (Dorry akan ingatkan; perpanjangan tidak butuh app review ulang).

### B.4. Simpan token (untuk Dorry, bukan Seed)

- Token Page tersimpan di koneksi terdaftar **`custom.facebook`** (Secure
  Vault), didaftarkan 9 Des 2026 23:20 WIB lewat `credentials.request_api_access`
  (provider `facebook`, host `graph.facebook.com`, skema `api_key`,
  penempatan `query_param:access_token`). Detail konektor:
  `~/workspace/custom-connectors/custom.facebook/CONNECTOR.md`.
- **Jangan pernah tulis token di file repo, di chat grup, atau di komentar
  Facebook.** Kalau token bocor, segera kabari Dorry — token bisa dicabut
  dari App Dashboard → Settings → (reset secret / hapus izin).
- Skrip `skrip/post_facebook.py` membaca token dari environment
  `KANTOR_FB_PAGE_TOKEN` — jalankan lewat wrapper
  `~/workspace/custom-connectors/custom.facebook/bin/run_post_facebook.py`
  yang mengisi variabel itu dari koneksi tersimpan. Helper baca API langsung:
  `~/workspace/custom-connectors/custom.facebook/bin/fb_graph.py`
  (`get <path> [--fields ...]`, `post <path> --data-json '{...}'`).
- Token terverifikasi 9 Des 2026 23:20 WIB: `GET /1497552973439451`
  mengembalikan id, nama "Akun Receh", kategori "Blog pribadi".
  Posting live pertama BELUM diuji — butuh persetujuan fresh Seed untuk
  isi postingannya, lalu cek visibilitas dari akun lain (App masih mode
  pengembangan).

### B.5. App review — kemungkinan yang harus Seed tahu

- Dalam mode pengembangan, izin-izin di atas **bisa dipakai tanpa app
  review** untuk Page milik Seed sendiri (Seed admin App sekaligus admin
  Page) — terbukti 9 Des 2026: token didapat dan `GET /me/accounts`
  mengembalikan Akun Receh dengan `CREATE_CONTENT`.
- App review (Advanced Access) baru dibutuhkan kalau aplikasi dipakai untuk
  Page orang lain atau App dialihkan ke mode Live. Kalau sampai dibutuhkan,
  Dorry yang menyiapkan bahan app review-nya (penjelasan + demo); Seed yang
  klik submit-nya.

---

## C. Blogger API — DILEWATI

- **Seed belum punya blog**, jadi Blogger API tidak disiapkan di Fase 4.
- Kalau suatu hari Seed membuat blog (misal di teknopedia-style / blogspot),
  bagian ini ditambahkan belakangan — skrip dan panduannya tinggal mengikuti
  pola yang sama (buat proyek Google Cloud yang sama, aktifkan Blogger API,
  OAuth yang sama).

---

## D. Analitik YouTube (Fase 5) — spesifikasi

> **SPESIFIKASI SAJA — bukan implementasi, bukan kredensial.**
> Dokumen ini menjelaskan endpoint dan metrik apa yang akan ditarik untuk
> analitik YouTube SeedTV ID, supaya koordinator bisa menggabungkannya ke
> `panduan-setup-api.md` (Fase 4). Tidak ada token, key, atau kredensial
> apa pun di dokumen ini, dan tidak boleh ditambahkan.

### Prasyarat (sama dengan Fase 4)

Analitik YouTube memakai **OAuth yang SAMA dengan Fase 4** — satu proyek
Google Cloud, satu kali proses persetujuan oleh Seed:

- Seed membuat proyek Google Cloud (gratis) dan mengaktifkan
  **YouTube Data API v3** dan **YouTube Analytics API**.
- Seed menjalankan OAuth dan mengklik persetujuan di HP-nya sendiri
  (Dorry tidak bisa mewakilkan klik ini).
- Token hasil OAuth dipakai untuk upload (Fase 4) **dan** untuk analitik
  (Fase 5) — tidak perlu OAuth kedua.

Status saat ini (9 Des 2026 21:26 WIB): **OAuth TERSEDIA.** Token sudah jadi
dan terverifikasi (`channels.list mine=true` OK — SeedTV ID, 37 subscriber,
8 video). Channel `youtube-seedtv` di `statistik.json` sudah bisa diisi
angka nyata.

### Endpoint yang dipakai

#### 1. `channels.list` — info dasar channel

- **Tujuan:** jumlah subscriber SeedTV ID saat ini + id channel yang benar.
- **Parameter:** `part=snippet,statistics`, `mine=true` (channel milik akun
  yang OAuth).
- **Yang dibaca:** `statistics.subscriberCount`, `statistics.videoCount`,
  `statistics.viewCount`, `snippet.title`.
- **Biaya kuota:** 1 unit per panggilan (murah).

#### 2. `videos.list` — statistik per video

- **Tujuan:** views/likes/komentar per episode drama (Ep 1–9 dst.) supaya
  bisa dibandingkan mana episode yang paling ditonton.
- **Parameter:** `part=snippet,statistics`, `id=<daftar video id, maks. 50
  per panggilan>`, video id diambil dari `konten-bank.json` (link playlist /
  link episode) atau dari `search.list` bila belum tercatat.
- **Yang dibaca per video:** `statistics.viewCount`,
  `statistics.likeCount`, `statistics.commentCount`,
  `snippet.publishedAt`, `snippet.title`.
- **Biaya kuota:** 1 unit per panggilan.

#### 3. YouTube Analytics API `reports.query` — views per periode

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

### Metrik yang ditarik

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

### Frekuensi

- **Mingguan** (bersamaan dengan penulisan laporan mingguan). Analitik
  YouTube tidak perlu harian: angka Shorts stabil setelah 48–72 jam, dan
  kuota Data API (10.000 unit/hari, 1.600 unit per upload) harus dihemat
  untuk upload Fase 4.
- Periode laporan: Senin–Minggu (WIB), sama dengan template laporan
  mingguan. `channels.list` boleh dipanggil tiap run mingguan untuk
  subscriber saat ini.

### Ke mana hasilnya ditulis

- Hasil agregat mingguan masuk ke `statistik.json`, channel
  `youtube-seedtv`, dengan field yang sama polanya dengan channel Threads
  (angka + `catatan` berisi sumber dan tanggal tarik). Skema lengkapnya
  ditambahkan ke `statistik-schema.md` saat implementasi dimulai —
  **jangan ubah nama channel `youtube-seedtv`** supaya dashboard Fase 2
  tidak rusak.
- Rincian per video (views/likes per episode) disimpan di
  `konten-bank.json` pada item episode yang bersangkutan (field baru,
  mis. `detail.statistik_youtube`), bukan di `statistik.json`.

### Catatan penting

- **Proyek API yang belum terverifikasi Google hanya bisa upload sebagai
  private** — video diubah ke publik oleh Dorry lewat browser setelah Seed
  setujui per video. Ini batasan Fase 4, bukan Fase 5, tapi memakai proyek
  yang sama.
- **Kuota Data API v3 default 10.000 unit/hari** — analitik mingguan di
  atas hanya memakai puluhan unit, jadi tidak mengganggu jatah upload
  (~6 upload/hari @ 1.600 unit).
- **SeedTV ID adalah channel Shorts drama.** Metrik yang paling berarti:
  views per episode + subscriber gained. Watch time Shorts selalu kecil
  (video 2 menit) — jangan jadikan patokan utama.
- Semua panggilan memakai token OAuth Seed yang disimpan di alur aman
  Fase 4 — **tidak ada kredensial di repo ini** (repo publik).

---

## E. Penutup — bagian Seed yang tidak bisa diwakilkan

Langkah-langkah di atas (A.1–A.4 dan B.1–B.3) adalah **BAGIAN SEED** —
tidak bisa dikerjakan Dorry, karena semuanya butuh:
- login ke akun Google/Facebook **milik Seed sendiri**,
- klik persetujuan OAuth **di HP Seed sendiri**,
- keputusan Seed sendiri (nama proyek, izin yang dicentang).

**Langkah YouTube (A.1–A.4) SELESAI 9 Des 2026** — upload via API sudah
bisa jalan. **Langkah Facebook (B.1–B.4) SELESAI 9 Des 2026 23:20 WIB** —
token Page Akun Receh didapat, tersimpan di koneksi `custom.facebook`, dan
terverifikasi. Posting live pertama belum diuji — butuh persetujuan fresh
Seed untuk isi postingannya.

**Cara Dorry memandu saat Seed mengerjakan:**
1. Seed bilang "gas setup YouTube" (atau Facebook) — Dorry pandu langkah
   demi langkah, satu langkah sekali, dari chat ini.
2. Dorry menyiapkan semua perintah/teks yang perlu disalin; **Seed yang
   klik, Seed yang tempel, Seed yang setujui** di HP-nya.
3. Kalau ada halaman yang minta kartu kredit / pembayaran: **berhenti**,
   screenshot ke Dorry — itu bukan bagian dari rencana gratis ini.
4. Kalau ada error yang tidak dimengerti: screenshot + kirim ke Dorry, jangan
   menebak-nebak sendiri.
5. Sesudah token jadi, Dorry tes dengan **dry-run dulu**, lalu upload/posting
   pertama tetap **dengan persetujuan fresh Seed** seperti biasa.

Perkiraan waktu: setup YouTube ~20–30 menit, setup Facebook ~20–30 menit
(diluar waktu tunggu app review Meta kalau ternyata dibutuhkan).
