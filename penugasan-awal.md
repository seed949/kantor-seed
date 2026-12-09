# Penugasan Awal — Kantor Seed (Fase 3)

**Tanggal:** 9 Desember 2026
**Dibuat oleh:** Dorry (kepala produksi / leader)
**Status:** penugasan saja — BUKAN eksekusi posting/pengiriman

Dokumen ini menugaskan tiga peran ke pekerjaan **nyata yang sedang berjalan**
per 9 Des 2026 malam. Setiap peran mengerjakan tugasnya sesuai brief di
`agen/`, menulis log run di `log/`, dan mengembalikan hasil ke Dorry.
**Tidak ada satu pun tugas di sini yang berarti "langsung kirim/posting"** —
semua pengiriman tetap menunggu persetujuan fresh Seed.

---

## 1. Agen Riset & Naskah

### Tugas 1A — Draf balasan @tigapuluhlimabelas (siapkan untuk persetujuan fresh)
- **Item:** `threads-bujeel01-tigapuluhlimabelas-reply` (status `naskah`)
- **Target:** @tigapuluhlimabelas, post `17917518315503126` — minta rekomendasi
  foundation & bedak untuk pori besar, gampang komedoan, kulit sensitif.
  Sudah coba Maybelline Fit Me, Makeover BB cushion, Wardah, OMG — semua zonk.
- **Produk:** Azarine Primer Sunscreen Invisipore SPF50 2-in-1 30g (id 10),
  https://s.shopee.co.id/7KyyaGaDyT
- **Yang harus dilakukan:**
  1. Buka lagi utas target dan **cek duplikat/keramaian**: apakah penanya
     sudah mendapat rekomendasi primer (Azarine atau merek lain)? Apakah
     komentator lain sudah merekomendasikan primer lain dengan link Shopee?
     (Per 9 Des 13:15: komentator lain sudah merekomendasikan primer lain —
     cek apakah situasinya masih sama.)
  2. Periksa draf yang sudah ada (disetujui Seed 9 Des 14:59, gagal 429):
     "udah coba 4 malah semuanya zonk ya 😅 kayaknya masalahnya bukan
     foundation-nya, tapi porinya nggak dihalusin dulu — foundation langsung
     nempel di pori gede, makanya gampang komedoan. coba primer dulu sebelum
     foundation, yang 2-in-1 primer + sunscreen SPF50, porinya kesamarin
     jadi foundation nempel lebih rata, ada centella + niacinamide jadi aman
     buat kulit sensitif. cek di sini 👇 https://s.shopee.co.id/7KyyaGaDyT"
  3. Sesuaikan draf bila perlu (mis. bila utas sudah ramai primer lain,
     tulis alasan kenapa balasan ini tetap beda — atau laporkan ke Dorry
     bahwa balasan sebaiknya dibatalkan).
  4. **Jangan klaim PA++++** — judul bilang PA+++, deskripsi/gambar PA++++;
     sebut SPF50 saja.
  5. Simpan draf final lengkap di `detail.draf` item dan di log run.
- **Hasil yang diharapkan:** draf final + hasil cek duplikat/keramaian,
  siap diajukan Dorry ke Seed untuk **persetujuan fresh**. Item tetap status
  `naskah` sampai Seed menyetujui dan Posting & Analitik mengirim.
- **Jangan:** mengirim balasan sendiri; mengajukan draf lama tanpa cek ulang.

### Tugas 1B — Verifikasi ASIN + stok 4 produk Pinterest fase 10–14 Des
- **Item:** `pinterest-fase-1014-hatch-restore-3`, `pinterest-fase-1014-laneige-lip-mask`,
  `pinterest-fase-1014-kitsch-pillowcase`, `pinterest-fase-1014-ugg-tasman-ii`
  (semua status `ide`, `detail.asin: null`)
- **Produk:**
  1. Hatch Restore 3 — sunrise alarm + sound machine + lampu baca; hadiah
     tidur premium. Harga sumber $169,99 (referensi internal saja).
  2. LANEIGE Lip Sleeping Mask — masker bibir tidur, trending di daftar
     hadiah kecantikan Des 2026.
  3. Kitsch Satin Pillowcase 2-Pack — top-20 produk beauty Amazon; harga
     sumber $35,99 (referensi internal saja).
  4. UGG Tasman II Slipper — sandal cozy trending di gift guide Des 2026.
- **Yang harus dilakukan, per produk:**
  1. Cari ASIN lewat **web search** — jangan pernah menebak ASIN.
  2. Verifikasi stok/ketersediaan dan catat tanggal verifikasi.
  3. Tulis hasil ke `detail.asin`, `detail.link_produk`, dan `catatan` item.
  4. Kalau ASIN tidak ketemu atau produk tidak tersedia, catat itu juga —
     item tetap `ide`, jangan dipaksakan ke `naskah`.
- **Hasil yang diharapkan:** keempat item terverifikasi (atau tercatat jelas
  kenapa belum bisa diverifikasi), siap dipin oleh cron Pinterest harian.
- **Sumber info awal:** `~/workspace/pinterest-harian/produk-gacor-desember.md`

---

## 2. Agen Produksi

### Tugas 2A — Persiapan gabung Drama Ep 9 "Sesudah Curhat"
- **Item:** `drama-ep9-sesudah-curhat` (status `produksi`)
- **Kondisi per 9 Des 2026:** semua klip selesai digenerate; menunggu Seed
  mengunduh klip + menggabung jadi episode penuh. Project Flow:
  `1ff79362-e847-47d5-a52f-2c41352eb3c3`, `c7ef5d03-988d-49b8-ad56-1b9f8f0e3771`,
  `5ba83201-945c-4f38-a812-355a517dda87`, `e17ad6d3-3416-4abf-b4a4-00fc79bd3853`.
- **Daftar cek klip (kerjakan dan catat hasilnya):**
  1. **Klip 2 — regen setelah refresh kredit 10 Des.** Masalah: Fajar di
     latar belakang masih kemeja putih berdasi (prompt tidak menyebut Fajar).
     Prompt regen harus menambahkan kalimat: "In the background, Fajar stands
     in his dark polo shirt and dark trousers, watching Nadia quietly."
     Cek dulu saldo Flow di `meta.flow_kredit` sebelum regen — semua akun 0
     per 9 Des malam; refresh multy.user01@gmail.com 10 Des 06:04 WIB,
     otherxxx.003@gmail.com 10 Des 10:32 WIB.
  2. **Audio Klip 1 dan Klip 5 — "Nad" vs "Nat" belum pasti.** Cek dari
     transkripsi/audio yang bisa diakses. Kalau tidak bisa dipastikan,
     tulis di `catatan`: "Seed harus dengarkan sendiri saat unduh" — jangan
     menebak.
  3. **Klip 6/7 — audio dobel/berulang** (dari transkripsi browser). Cek
     apakah benar dobel, dan apakah perlu regen atau cukup dicatat untuk
     Seed saat menggabung.
  4. **Klip 5 — insert close-up tangan tidak muncul** (klip 8 detik satu
     bidikan lebar). Catat sebagai temuan QA; putuskan bersama Dorry apakah
     perlu regen atau diterima.
  5. **Klip 1 regen: Fajar kini polo gelap (benar)** — verifikasi dan catat
     sebagai OK.
  6. **Preview 7 detik** pakai ulang Adegan 13 Ep 8 + label "SEBELUMNYA..." —
     pastikan catatan gabung menyebut ini.
- **Hasil yang diharapkan:** daftar cek lengkap per klip (OK/cacat + aksi),
  prompt regen Klip 2 siap, dan **daftar unduh untuk Seed**: link project
  Flow per klip + nama file yang diminta ("adegan N episode 9") + catatan
  apa yang harus Seed perhatikan saat menggabung.
- **Jangan:** mengunduh file video sendiri (browser tidak bisa mengambilnya);
  menjanjikan file video jadi; menghabiskan kredit tanpa cek saldo dulu.

### Tugas 2B — Sisa kerja DramaDesk (hackathon)
- **Item:** `hackathon-dramadesk` (status `produksi`)
- **Kondisi:** Fase 1 SELESAI & LIVE 9 Des 2026 —
  https://seed949.github.io/dramadesk/ dan
  https://seed949.github.io/character-sheet-desk/
  (tes 29/29 DramaDesk & 18/18 Character Sheet Desk; Continuity Checker
  deterministik tanpa key). Tenggat submit **11 Jan 2027 23:00 WIB**.
- **Sisa kerja (kerjakan sesuai urutan):**
  1. Tes visual di browser nyata.
  2. Tes consent-card.
  3. Tes chat live dengan key Otari Seed.
  4. Komponen komunitas.
  5. Listing NANDA Index.
  6. PR ke `agentic_websites.md`.
  7. Fase 4 (video/teks/screenshot, 30 Des 2026–5 Jan 2027) dan Fase 5
     (validator/submit, 6–9 Jan 2027) — siapkan, jangan submit dulu.
- **Yang masih butuh Seed (catat di log, jangan kerjakan sendiri):** daftar
  Devpost SECEPATNYA (kredit Otari 100 pendaftar pertama) + video demo
  (Seed tampil sendiri di kamera, Bahasa Indonesia + subtitle Inggris).
- **Jangan pernah embed LLM key** di kode atau file repo mana pun.
- **Hasil yang diharapkan:** tiap sisa kerja dicatat selesai/belum + temuan
  tes di log run; item tetap `produksi` sampai semua siap.

---

## 3. Agen Posting & Analitik

### Tugas 3A — Retry balasan @afleoni, 10 Des 10:00 WIB
- **Item:** `threads-bujeel01-afleoni-reply` (status `antre`)
- **Target:** @afleoni, post `18435304270151910` — mama kreator kehabisan ide
  konten, anaknya dijadikan bintang iklan dadakan. 0 balasan saat ditemukan
  9 Des 19:05 WIB.
- **Produk:** Kalender Konten 30 Hari (Lynk.id, produk Seed sendiri),
  https://lynk.id/tyaid
- **Draf (disetujui Seed 9 Des 19:47, gagal 429):** "hahaha relatable banget
  ini 😂 anak dijadiin bintang iklan dadakan gegara mamanya buntu ide. kalau
  tiap hari mentok mikirin mau posting apa, aku ada kalender konten 30 hari,
  isinya 1 hari 1 ide jadi tinggal contek aja nggak usah mikir dari nol.
  cek di sini 👇 https://lynk.id/tyaid"
- **Yang harus dilakukan (cron `retry-afleoni-reply-1000`, 10 Des 10:00 WIB):**
  1. Buka utas target dan **cek duplikat/keramaian**: apakah balasan Seed
     sudah terkirim? Berapa balasan sekarang (masih 0 atau sudah ramai)?
  2. Ajukan ke Seed untuk **persetujuan fresh** — persetujuan 9 Des 19:47
     tidak berlaku otomatis hari ini.
  3. **Hanya kirim setelah Seed menyetujui.** Kirim persis seperti draf
     yang disetujui, baca balik, catat `post_id` + link, ubah status item
     `antre` → `terposting`.
  4. Kalau kena 429 lagi: berhenti, catat jam + hitungan write, jadwalkan
     retry besok. Jangan coba ulang hari itu.
- **Jangan:** mengirim tanpa persetujuan fresh; mengirim bila utas sudah
  ramai/balasan sudah ada tanpa lapor Dorry dulu.

### Tugas 3B — Komentar link Yescool @masbud94 (cek duplikat + persetujuan fresh dulu)
- **Item:** `threads-masbud94-yescool-link` (status `antre`)
- **Target:** thread `18393966214238414`, balasan ke @jillmesser_4butterfliestravel,
  komentar utama id `17979675375076640`.
- **Produk:** Yescool Weighted Blanket — ASIN B092LZLLGF —
  https://www.amazon.com/dp/B092LZLLGF?tag=seedtv20-20
- **Teks yang disetujui (belum terkirim):** "As an Amazon Associate I earn
  from qualifying purchases. Check it here 👇
  https://www.amazon.com/dp/B092LZLLGF?tag=seedtv20-20"
- **Yang harus dilakukan:**
  1. **Cek duplikat dulu:** buka utas — per 9 Des ada 15 komentar, hanya 1
     dari @masbud.94, tidak ada link Yescool dari Mas Bud. Pastikan masih
     begitu sebelum retry (jangan kirim ganda).
  2. Ajukan ke Seed untuk **persetujuan fresh**.
  3. Hanya kirim setelah Seed menyetujui; baca balik; catat `post_id` +
     link; ubah status `antre` → `terposting`.
  4. Kalau kena 429: berhenti, catat, retry besok.
- **Catatan:** log 8 Des sempat menulis "TERKIRIM LENGKAP" padahal komentar
  link belum terkirim — pelajaran: **verifikasi kiriman dengan membaca balik,
  jangan percaya catatan lama.**

---

## 4. Urutan kerja (prioritas)

1. **Pagi 10 Des:** Tugas 3A (retry @afleoni 10:00) + Tugas 2A (cek saldo
   Flow setelah refresh 06:04, siapkan regen Klip 2).
2. **Siang 10 Des:** Tugas 1A (cek ulang @tigapuluhlimabelas) + Tugas 1B
   (verifikasi ASIN 4 produk Pinterest).
3. **Sore/malam 10 Des:** Tugas 3B (komentar link Yescool, setelah cek
   duplikat + persetujuan fresh) + Tugas 2B (sisa kerja DramaDesk).
4. Semua hasil dikembalikan ke Dorry dalam log run masing-masing — Dorry
   yang memutuskan langkah berikutnya dan mengajukan ke Seed.
